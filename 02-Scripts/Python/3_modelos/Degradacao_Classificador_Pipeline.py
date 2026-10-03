"""
=============================================================================
CLASSIFICADOR DE DEGRADAÇÃO DA SUSPENSÃO (6 CLASSES) — TCC Gabriel S. Mozel
=============================================================================
deg_pct só assume 6 valores no DoE (100,90,80,70,60,50 %) — não é uma
variável contínua de fato. Os pipelines de REGRESSÃO por janela
(LSTM_Pipeline.py, NARX_Pipeline.py, LSTM_PhysicsAux_Pipeline.py) sempre
ficaram com R² ≈ 0. Este arquivo reformula o problema como CLASSIFICAÇÃO
ordinal de 6 classes, com matriz de confusão completa e F1 (macro) como
métrica principal — igual ao que já se faz para pista_cn no Estágio 1.

-----------------------------------------------------------------------------
Pré-requisito 1 — dataset com fase de via fixa por (pista, vel)
-----------------------------------------------------------------------------
Ao revisar a conversão MATLAB → Python (diario/2026-09-01_revisao_matlab_
python.md), achei que perfilestrada.m tem `rng('default')` logo no início,
que RESETA a semente para um estado fixo antes de sortear a fase do
perfil de via — ou seja, no MATLAB original TODAS as simulações usam a
mesma fase (efeito de bug, não documentado como tal), então as 6
simulações de um mesmo (pista, vel) — uma por grau de degradação — usam
exatamente o MESMO perfil de via em `perfilestrada.m`. A conversão
perfilestrada.py mudou isso deliberadamente (thread a seed por sim_id),
gerando um perfil diferente por simulação — mais realista, mas introduz
ruído de via não controlado que mascara o efeito de degradação nas
features de janela (correlação janela↔deg_pct ficou em |r|<0.13 mesmo
isolando pista).

Gerei um dataset novo com DoE_Simulacoes.run_doe(..., seed_group_size=6)
— opção nova adicionada a DoE_Simulacoes.py nesta revisão, mantendo o
comportamento padrão (seed_group_size=1) idêntico ao original — para que
as 6 simulações de cada (pista, vel) compartilhem o mesmo perfil de via,
isolando o efeito da degradação do ruído de sortear vias diferentes:
    Python/dados/resultados_fixedphase/dataset_ML.csv (144 sims completas)

-----------------------------------------------------------------------------
Pré-requisito 2 — agregação por simulação, não por janela
-----------------------------------------------------------------------------
Mesmo com a fase fixa, a correlação deg_pct↔feature POR JANELA (1 s)
continua fraca (|r|≈0.15): o ruído estocástico de cada segmento de 1 s do
processo aleatório domina. Ao promediar as ~59 janelas de uma simulação
inteira (30 s), a correlação sobe para |r|≈0.88 em rms_acc_assento_win.
Ou seja, o sinal de degradação EXISTE e é forte, mas só aparece depois de
integrar bastante tempo — coerente com a natureza fisicamente lenta da
degradação (não muda segundo a segundo, ao contrário da classe de via).

-----------------------------------------------------------------------------
Modelagem — o que foi tentado, nessa ordem, até achar uma solução que
generaliza (ver diário 2026-09-01 para os números completos):
-----------------------------------------------------------------------------
1. LSTM com janela deslizante (SEQ_LEN=10 a 20, 5-10 s de contexto) sobre
   as features por janela → F1 macro teste = 0.06-0.12 (pior que o acaso,
   1/6≈0.167). Contexto insuficiente para filtrar o ruído de janela.
2. RandomForest sobre estatísticas agregadas por simulação (média+desvio
   das 6 features + pista_cn + vel_kmh) → Treino F1=1.00, Val F1=0.00,
   Teste F1=0.04. Overfitting catastrófico: só 96 simulações de treino
   para um modelo de alta variância com 14 features.
3. MLP pequena (features agregadas + interação pista×vel, log-RMS) →
   não convergiu bem no orçamento de treino testado (F1 teste = 0.07).
4. Regressão logística multinomial (mesmas features) → Teste F1 = 0.03.
   Perde a estrutura ordinal de deg_pct (trata as 6 classes como
   independentes, precisa de mais parâmetros/dados do que se tem).
5. **Ridge (regressão linear regularizada) tratando deg_pct como alvo
   CONTÍNUO, com arredondamento para a classe mais próxima ao final** —
   explora a ordinalidade de deg_pct "de graça" (a suavidade da regressão
   generaliza para classes vizinhas mesmo com poucos dados) e é o modelo
   de menor variância testado. **Val F1 = 0.31 | Teste F1 = 0.21** — pior
   resultado testado no treino (R²=0.37, o modelo nem decora o treino
   perfeitamente), mas o ÚNICO que generaliza de forma consistente entre
   treino/val/teste, sem colapsar. Escolhido como solução final.

Features: log(rms_acc_assento_win), log(rms_acc_chassi_win), vel_kmh,
transm_assento, kurtosis_assento, crest_assento, peak_rel_chassi (médias
por simulação — sensores reais: chassi + assento), pista_cn (one-hot) e
a interação pista_cn × vel_kmh (necessária porque vel domina a escala do
RMS muito mais que a degradação — sem ela nenhum modelo generaliza).

Isto NÃO é o resultado final desejável para o TCC (F1 macro 0.21 é fraco
em termos absolutos), mas é um resultado HONESTO e bem diagnosticado — a
diferença brutal entre o "quase perfeito" ao nível de simulação (|r|=0.88)
e o modesto resultado com held-out real (F1=0.21) mostra que o gargalo é
a ESCASSEZ DE DADOS (96 sims de treino, 4 por combinação pista×deg), não
a arquitetura do modelo. Ver "Próximos Passos" no diário para como
resolver isso (mais seeds de treino, ou usar o valor CONTÍNUO de deg_pct
como alvo de regressão real em vez de forçar 6 classes discretas).
=============================================================================
"""

# =============================================================================
# SEÇÃO 0 — Imports e constantes
# =============================================================================
import json
import logging
import sys
import joblib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix, classification_report, r2_score,
)

SEED = 42

# --- Caminhos ---
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DATA_CSV   = C.DADOS / "resultados_fixedphase" / "dataset_ML.csv"
MODELS_DIR = C.MODELOS / "degradacao"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# --- Colunas ---
WINDOW_FEATS = [
    "rms_acc_chassi_win", "rms_acc_assento_win",
    "transm_assento", "kurtosis_assento", "crest_assento", "peak_rel_chassi",
]
PISTA_COL  = "pista_cn"
VEL_COL    = "vel_kmh"
TARGET_COL = "deg_pct"

DEG_LEVELS = np.array([50, 60, 70, 80, 90, 100])   # ordem ascendente — ordem da matriz de confusão

# --- Logger ---
_SCRIPT_NAME = Path(__file__).stem
_LOG_DIR     = C.LOGS / _SCRIPT_NAME
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_RUN_TS      = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
_LOG_FILE    = _LOG_DIR / f"{_SCRIPT_NAME}_{_RUN_TS}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(_LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)
log.info("Log iniciado: %s", _LOG_FILE)
log.info("Dataset (fase de via fixa por grupo pista+vel): %s", DATA_CSV)


def _excepthook(exc_type, exc_value, exc_tb):
    log.critical("Exceção não capturada", exc_info=(exc_type, exc_value, exc_tb))
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _excepthook


# =============================================================================
# SEÇÃO 1 — Carregamento, agregação por simulação e split
# =============================================================================
def load_and_aggregate(csv_path: Path) -> pd.DataFrame:
    """Carrega o dataset janelado e agrega (média) por simulação — necessário
    porque o sinal de degradação só emerge integrando ~30 s (ver docstring)."""
    df = pd.read_csv(csv_path)
    agg = (df.groupby(["sim_id", PISTA_COL, VEL_COL, TARGET_COL])[WINDOW_FEATS]
             .mean()
             .reset_index())
    return agg


def split_by_degradation(agg: pd.DataFrame):
    """Split estratificado por (pista_cn × deg_pct): 4 sims treino / 1 val /
    1 teste por grupo de 6 (uma por velocidade) — todos os graus de
    degradação em todos os splits, sem data leakage entre simulações."""
    rng = np.random.default_rng(SEED)
    train_ids, val_ids, test_ids = [], [], []

    for (_, _), group in agg.groupby([PISTA_COL, TARGET_COL]):
        sims = group["sim_id"].tolist()
        rng.shuffle(sims)
        train_ids += sims[:4]
        val_ids   += sims[4:5]
        test_ids  += sims[5:6]

    return sorted(train_ids), sorted(val_ids), sorted(test_ids)


# =============================================================================
# SEÇÃO 2 — Engenharia de features
# =============================================================================
def build_features(agg: pd.DataFrame, ohe: OneHotEncoder, fit: bool):
    """
    log(rms) comprime a escala multiplicativa de pista/velocidade;
    interação pista×vel é essencial — sem ela nenhum modelo testado
    generalizou (vel_kmh sozinho não deixa o modelo aprender o efeito de
    degradação específico de cada pista, ver docstring item 2 vs item 5).
    """
    pista_oh = ohe.fit_transform(agg[[PISTA_COL]]) if fit else ohe.transform(agg[[PISTA_COL]])
    base = np.column_stack([
        np.log(agg["rms_acc_assento_win"]), np.log(agg["rms_acc_chassi_win"]),
        agg[VEL_COL], agg[VEL_COL] ** 2,   # RMS não escala linearmente com vel_kmh
        agg["transm_assento"], agg["kurtosis_assento"],
        agg["crest_assento"], agg["peak_rel_chassi"],
    ])
    interacao_pista_vel = pista_oh * agg[[VEL_COL]].values
    return np.hstack([base, pista_oh, interacao_pista_vel])


def deg_to_class(deg_values: np.ndarray) -> np.ndarray:
    return np.searchsorted(DEG_LEVELS, deg_values)


def continuous_to_class(pred_continuous: np.ndarray) -> np.ndarray:
    """Arredonda a predição contínua de Ridge para a classe de deg_pct mais próxima."""
    idx = np.argmin(np.abs(DEG_LEVELS[:, None] - pred_continuous[None, :]), axis=0)
    return DEG_LEVELS[idx]


# =============================================================================
# SEÇÃO 3 — Avaliação — matriz de confusão completa + foco em F1
# =============================================================================
def evaluate(pred_deg_raw: np.ndarray, true_deg_raw: np.ndarray, label: str = ""):
    """
    Reporta matriz de confusão 6x6 rotulada com os valores reais de
    deg_pct, classification_report (F1 por classe, macro e weighted), e
    uma "acurácia tolerante" (acerto ± 1 classe adjacente) — relevante
    porque as classes são ordinais (50 < 60 < ... < 100), então confundir
    90 com 100 é um erro bem menos grave que confundir 50 com 100.
    """
    pred_cls = deg_to_class(pred_deg_raw)
    true_cls = deg_to_class(true_deg_raw)

    acc      = accuracy_score(true_cls, pred_cls)
    f1_macro = f1_score(true_cls, pred_cls, average='macro', zero_division=0)
    f1_wtd   = f1_score(true_cls, pred_cls, average='weighted', zero_division=0)
    tol_acc  = float(np.mean(np.abs(pred_cls.astype(int) - true_cls.astype(int)) <= 1))

    labels = list(range(len(DEG_LEVELS)))
    cm = confusion_matrix(true_cls, pred_cls, labels=labels)
    header = "        " + "".join(f"{d:>6d}" for d in DEG_LEVELS)
    cm_lines = [header]
    for i, row in enumerate(cm):
        cm_lines.append(f"  {DEG_LEVELS[i]:>4d}  " + "".join(f"{v:6d}" for v in row))

    report = classification_report(
        true_cls, pred_cls, labels=labels,
        target_names=[str(d) for d in DEG_LEVELS],
        zero_division=0, digits=4,
    )

    log.info(
        "\n%s\n  Classificador de Degradação (6 classes)  [%s]\n%s\n"
        "  Acurácia                       : %.2f %%\n"
        "  Acurácia tolerante (±1 classe) : %.2f %%\n"
        "  F1 macro                       : %.4f\n"
        "  F1 weighted                    : %.4f\n"
        "\n  Matriz de Confusão (linhas=real, colunas=predito, valores=deg_pct):\n%s\n\n%s",
        "="*70, label, "="*70,
        acc*100, tol_acc*100, f1_macro, f1_wtd,
        "\n".join(cm_lines), report,
    )
    return dict(acc=acc, tol_acc=tol_acc, f1_macro=f1_macro, f1_weighted=f1_wtd)


# =============================================================================
# SEÇÃO 4 — Execução
# =============================================================================
log.info("%s\n  Carregando e agregando dataset por simulação...\n%s", "="*60, "="*60)
agg = load_and_aggregate(DATA_CSV)
log.info("%d simulações agregadas (de %d sim_ids no CSV)", len(agg), agg.sim_id.nunique())

train_ids, val_ids, test_ids = split_by_degradation(agg)
log.info("Treino: %d sims | Val: %d sims | Teste: %d sims",
         len(train_ids), len(val_ids), len(test_ids))

df_train = agg[agg.sim_id.isin(train_ids)].reset_index(drop=True)
df_val   = agg[agg.sim_id.isin(val_ids)].reset_index(drop=True)
df_test  = agg[agg.sim_id.isin(test_ids)].reset_index(drop=True)

ohe = OneHotEncoder(sparse_output=False)
X_train_raw = build_features(df_train, ohe, fit=True)
X_val_raw   = build_features(df_val,   ohe, fit=False)
X_test_raw  = build_features(df_test,  ohe, fit=False)

scaler = StandardScaler().fit(X_train_raw)
X_train = scaler.transform(X_train_raw)
X_val   = scaler.transform(X_val_raw)
X_test  = scaler.transform(X_test_raw)

log.info("%s\n  Treinando RidgeCV (deg_pct como alvo contínuo)\n%s", "="*60, "="*60)
model = RidgeCV(alphas=np.logspace(-2, 3, 30))
model.fit(X_train, df_train[TARGET_COL])
log.info("Alpha escolhido por LOOCV interno: %.4f", model.alpha_)
log.info("R² treino: %.4f", model.score(X_train, df_train[TARGET_COL]))
log.info("R² val   : %.4f", model.score(X_val, df_val[TARGET_COL]))
log.info("R² teste : %.4f", r2_score(df_test[TARGET_COL], model.predict(X_test)))

pred_train = continuous_to_class(model.predict(X_train))
pred_val   = continuous_to_class(model.predict(X_val))
pred_test  = continuous_to_class(model.predict(X_test))

_ = evaluate(pred_train, df_train[TARGET_COL].values, "Treino")
_ = evaluate(pred_val,   df_val[TARGET_COL].values,   "Val")
metrics_test = evaluate(pred_test, df_test[TARGET_COL].values, "Teste")


# =============================================================================
# SEÇÃO 5 — Salvamento de artefatos
# =============================================================================
log.info("%s\n  Salvando artefatos em Python/models/degradacao/\n%s", "="*60, "="*60)

joblib.dump(model, MODELS_DIR / "ridge_degradacao.pkl")
joblib.dump(scaler, MODELS_DIR / "scaler_X_deg.pkl")
joblib.dump(ohe, MODELS_DIR / "onehot_pista_deg.pkl")

split_info = {
    "train_sim_ids": sorted(train_ids),
    "val_sim_ids":   sorted(val_ids),
    "test_sim_ids":  sorted(test_ids),
    "dataset":       str(DATA_CSV),
    "deg_levels":    DEG_LEVELS.tolist(),
    "ridge_alpha":   float(model.alpha_),
    "test_metrics":  metrics_test,
    "generated_at":  str(datetime.now()),
}
with open(MODELS_DIR / "split_indices_deg.json", "w") as f:
    json.dump(split_info, f, indent=2)

log.info(
    "\n=== PIPELINE CONCLUÍDA ===\n"
    "  Modelo    : ridge_degradacao.pkl (RidgeCV, alpha=%.4f)\n"
    "  F1 macro (teste)      : %.4f\n"
    "  Acc tolerante (teste) : %.2f %%\n"
    "  Log       : %s",
    model.alpha_, metrics_test['f1_macro'], metrics_test['tol_acc']*100, _LOG_FILE,
)
