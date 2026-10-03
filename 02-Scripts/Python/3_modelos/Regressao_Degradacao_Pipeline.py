"""
=============================================================================
REGRESSÃO DE DEGRADAÇÃO SOBRE MFCC — TCC Gabriel S. Mozel
=============================================================================
Estima deg_pct como grandeza CONTÍNUA a partir dos MFCCs agregados por
simulação, usando regressão linear regularizada (Ridge). A classe discreta,
quando desejada, sai por arredondamento ao nível mais próximo da grade.

-----------------------------------------------------------------------------
Por que regressão e não classificação
-----------------------------------------------------------------------------
A relação entre os coeficientes cepstrais e o grau de degradação é suave e
quase monotônica (|r| até 0,999 em ensaio controlado — ver
04_metodologia_features.md). Tratar o alvo como N classes independentes
descarta essa estrutura: a rede precisa aprender N−1 fronteiras de decisão
do zero, enquanto a regressão aproveita diretamente a suavidade.

Medido, com FEATURES IDÊNTICAS e o MESMO split por rodada:

    grade 10 pp, quadro 5 s   PINN 6 classes : F1 0,650 | erro 3,60 pp
                              Ridge          : F1 0,904 | erro 0,96 pp
    grade  5 pp, quadro 10 s  PINN 11 classes: F1 0,401 | erro 4,14 pp
                              Ridge          : F1 0,652 | erro 1,84 pp

O erro CONTÍNUO (antes do arredondamento) fica em ≈2,3–2,6 pp em todas as
configurações, com ρ de Spearman ≈ 0,98. Ou seja: **a grandeza física
estimada tem erro de ~2,4 pontos percentuais**, e a acurácia de classificação
é apenas consequência de como esse valor contínuo é discretizado —
arredondar ±2,4 pp para uma grade de 10 pp quase sempre acerta (90 %); para
uma grade de 5 pp, acerta ~65 % (metade do passo é 2,5 pp, da ordem do erro).

-----------------------------------------------------------------------------
Entradas
-----------------------------------------------------------------------------
40 features MFCC agregadas (10 coeficientes × {média, desvio} × {chassi,
assento}) + velocidade (linear e quadrática) + classe da via (one-hot).

Uso:
    python Regressao_Degradacao_Pipeline.py [subdir_dados] [passo_pp]
    ex.: python Regressao_Degradacao_Pipeline.py mfcc_5pp_f10 5
=============================================================================
"""

import json
import logging
import sys
import joblib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix, classification_report, r2_score,
)
from scipy.stats import spearmanr

SEED = 42
FRAC_TRAIN, FRAC_VAL = 0.60, 0.20

_SUBDIR  = sys.argv[1] if len(sys.argv) > 1 else "mfcc"
PASSO_PP = int(sys.argv[2]) if len(sys.argv) > 2 else 10
DEG_LEVELS = np.arange(50, 101, PASSO_PP)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DATA_DIR   = C.DADOS / _SUBDIR
MODELS_DIR = C.MODELOS / f"regressao_{_SUBDIR}"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

_SCRIPT_NAME = Path(__file__).stem
_LOG_DIR = C.LOGS / _SCRIPT_NAME
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_LOG_FILE = _LOG_DIR / f"{_SCRIPT_NAME}_{_SUBDIR}_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.FileHandler(_LOG_FILE, encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)


# =============================================================================
# Dados
# =============================================================================
def carregar(data_dir: Path) -> pd.DataFrame:
    csvs = sorted(data_dir.glob("mfcc_seed*.csv"))
    if not csvs:
        raise FileNotFoundError(f"Nenhum CSV em {data_dir}")
    return pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)


def split_por_rodada(df: pd.DataFrame):
    """Val e teste usam perfis de via que o modelo nunca viu."""
    seeds = sorted(df.seed_base.unique()); n = len(seeds)
    n_tr, n_va = int(round(FRAC_TRAIN * n)), int(round(FRAC_VAL * n))
    return seeds[:n_tr], seeds[n_tr:n_tr + n_va], seeds[n_tr + n_va:]


def montar_features(df: pd.DataFrame, cols_mfcc: list, ohe: OneHotEncoder, fit: bool):
    oh = ohe.fit_transform(df[["pista_cn"]]) if fit else ohe.transform(df[["pista_cn"]])
    return np.hstack([df[cols_mfcc].values,
                      df[["vel_kmh"]].values,
                      df[["vel_kmh"]].values ** 2,
                      oh])


def para_classe(pred_continuo: np.ndarray) -> np.ndarray:
    """Arredonda a estimativa contínua ao nível mais próximo da grade."""
    idx = np.argmin(np.abs(DEG_LEVELS[:, None] - pred_continuo[None, :]), axis=0)
    return DEG_LEVELS[idx]


# =============================================================================
# Avaliação
# =============================================================================
def avaliar(pred_cont, y_true, rotulo):
    pred = para_classe(pred_cont)
    err_cls  = np.abs(pred - y_true)
    acc      = accuracy_score(y_true, pred)
    f1_macro = f1_score(y_true, pred, average="macro", zero_division=0)
    cm = confusion_matrix(y_true, pred, labels=DEG_LEVELS)

    cab = "          " + "".join(f"{d:>6d}" for d in DEG_LEVELS)
    linhas = [cab] + [f"   {DEG_LEVELS[i]:>4d}   " + "".join(f"{v:6d}" for v in row)
                      for i, row in enumerate(cm)]

    log.info(
        "\n%s\n  Regressão de Degradação  [%s]  — grade de %d pp\n%s\n"
        "  ---- estimativa CONTÍNUA (grandeza física) ----\n"
        "  Erro absoluto médio            : %.2f p.p.\n"
        "  Erro mediano                   : %.2f p.p.\n"
        "  Percentil 90 do erro           : %.2f p.p.\n"
        "  R²                             : %.4f\n"
        "  Spearman                       : %.4f\n"
        "  ---- após arredondar para a grade ----\n"
        "  Acurácia                       : %.2f %%\n"
        "  Dentro de ±1 classe            : %.2f %%\n"
        "  Erro médio                     : %.2f p.p.\n"
        "  F1 macro                       : %.4f\n"
        "\n  Matriz de Confusão (linhas=real, colunas=predito):\n%s\n\n%s",
        "=" * 74, rotulo, PASSO_PP, "=" * 74,
        np.abs(pred_cont - y_true).mean(), np.median(np.abs(pred_cont - y_true)),
        np.percentile(np.abs(pred_cont - y_true), 90),
        r2_score(y_true, pred_cont), spearmanr(y_true, pred_cont).statistic,
        acc * 100, (err_cls <= PASSO_PP).mean() * 100, err_cls.mean(), f1_macro,
        "\n".join(linhas),
        classification_report(y_true, pred, labels=DEG_LEVELS,
                              target_names=[f"{d}%" for d in DEG_LEVELS],
                              zero_division=0, digits=4))

    return dict(mae_continuo=float(np.abs(pred_cont - y_true).mean()),
                r2=float(r2_score(y_true, pred_cont)),
                spearman=float(spearmanr(y_true, pred_cont).statistic),
                acuracia=float(acc), f1_macro=float(f1_macro),
                erro_pp=float(err_cls.mean()),
                dentro_1_classe=float((err_cls <= PASSO_PP).mean()))


# =============================================================================
# Execução
# =============================================================================
log.info("Dados: %s | grade de %d pp: %s", DATA_DIR, PASSO_PP, DEG_LEVELS.tolist())
df = carregar(DATA_DIR)
cols_mfcc = [c for c in df.columns if c.startswith("mfcc_")]
log.info("%d simulações | %d rodadas | %d features MFCC",
         len(df), df.seed_base.nunique(), len(cols_mfcc))

s_tr, s_va, s_te = split_por_rodada(df)
d_tr, d_va, d_te = (df[df.seed_base.isin(s)] for s in (s_tr, s_va, s_te))
log.info("Split por rodada — treino %d | val %d | teste %d simulações",
         len(d_tr), len(d_va), len(d_te))

ohe = OneHotEncoder(sparse_output=False)
X_tr = montar_features(d_tr, cols_mfcc, ohe, fit=True)
scaler = StandardScaler().fit(X_tr)

modelo = RidgeCV(alphas=np.logspace(-2, 3, 20))
modelo.fit(scaler.transform(X_tr), d_tr.deg_pct)
log.info("Alpha escolhido (LOOCV interno ao treino): %.4f", modelo.alpha_)

metricas = {}
for nome, d in [("Treino", d_tr), ("Val", d_va), ("Teste", d_te)]:
    X = scaler.transform(montar_features(d, cols_mfcc, ohe, fit=False))
    metricas[nome] = avaliar(modelo.predict(X), d.deg_pct.values, nome)

joblib.dump(modelo, MODELS_DIR / "ridge_mfcc.pkl")
joblib.dump(scaler, MODELS_DIR / "scaler.pkl")
joblib.dump(ohe,    MODELS_DIR / "onehot_pista.pkl")
with open(MODELS_DIR / "resultados.json", "w") as f:
    json.dump(dict(dataset=_SUBDIR, passo_pp=PASSO_PP,
                   niveis=DEG_LEVELS.tolist(), alpha=float(modelo.alpha_),
                   seeds_treino=s_tr, seeds_val=s_va, seeds_teste=s_te,
                   metricas=metricas, gerado_em=str(datetime.now())),
              f, indent=2, default=float)

log.info("\n=== CONCLUÍDO ===\n  Erro contínuo (teste) : %.2f p.p.\n"
         "  F1 macro (teste)      : %.4f\n  Log: %s",
         metricas["Teste"]["mae_continuo"], metricas["Teste"]["f1_macro"], _LOG_FILE)
