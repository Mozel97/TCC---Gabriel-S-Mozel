"""
=============================================================================
PIPELINE SÓ-ASSENTO (SOMENTE CELULAR) — TCC Gabriel S. Mozel
=============================================================================
Variante do sistema de dois estágios que dispensa o acelerômetro do chassi:
usa apenas o sinal do assento (a8) — que pode ser o de um celular — mais a
velocidade, disponível no velocímetro de qualquer veículo.

Motivação: o modelo principal usa MFCC do chassi E do assento, e o chassi
carrega ~45 % do peso, servindo de referência para normalizar a excitação da
via (os coeficientes vêm em pares de sinal oposto, calculando na prática
log(energia_assento / energia_chassi) — uma transmissibilidade espectral).
A pergunta desta variante: a classe da via, vinda do Estágio 1, substitui
essa referência?

-----------------------------------------------------------------------------
ENTRADAS — especificação exata
-----------------------------------------------------------------------------
ESTÁGIO 1 — classe da via                                    22 features
    [0:20]   MFCC do assento: mfcc_assento_{j}_mean e _std, j = 0…9
    [20]     vel_kmh
    [21]     vel_kmh²
    → alvo: pista_cn ∈ {1,2,3,4}

ESTÁGIO 2 — degradação                                       26 features
    [0:20]   MFCC do assento (os mesmos 20)
    [20]     vel_kmh
    [21]     vel_kmh²
    [22:26]  pista_cn em one-hot  ← SAÍDA DO ESTÁGIO 1
    → alvo: deg_pct contínuo (50–100 %); a classe sai por arredondamento

NÃO entram, em nenhum estágio:
    a1 (chassi)            — o sensor que esta variante dispensa
    rms_acc_cerebro_win    — acelerômetro na cabeça, não existe em campo
    k1_Nm, c1_Nsm          — função determinística do alvo (vazamento)
    deg_pct                — alvo do Estágio 2
    pista_cn no Estágio 1  — alvo do Estágio 1

Teacher forcing: o Estágio 2 é TREINADO com a pista real, evitando que erro
do Estágio 1 contamine o gradiente. Na AVALIAÇÃO reportam-se os dois modos —
pista real (referência) e pista predita (cascata real).

-----------------------------------------------------------------------------
Por que a classe da via sai do assento sozinho
-----------------------------------------------------------------------------
A classe ISO 8608 é definida pela amplitude da PSD (Gn0 = 4^(cn+1)·10⁻⁶): cada
classe tem 4× a potência da anterior, ou seja 2× em amplitude RMS. O primeiro
coeficiente cepstral é proporcional ao log da energia de banda, então as
classes ficam separadas por ≈log(4) em MFCC[0] — separação limpa. Foi
justamente a perda dessa pista de amplitude que quebrou uma versão anterior do
Estágio 1, quando ele passou a usar só razões adimensionais (ver diário
2026-09-01). Com a velocidade também na entrada — ela afeta a amplitude na
mesma ordem de grandeza de um degrau de classe — a separação se completa.

Uso:
    python Pipeline_SoAssento.py [subdir_dados] [passo_pp]
    ex.: python Pipeline_SoAssento.py mfcc 10
=============================================================================
"""

import json
import logging
import sys
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import (accuracy_score, f1_score, confusion_matrix,
                             classification_report, r2_score)
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")

SEED = 42
FRAC_TRAIN, FRAC_VAL = 0.60, 0.20

_SUBDIR  = sys.argv[1] if len(sys.argv) > 1 else "mfcc"
PASSO_PP = int(sys.argv[2]) if len(sys.argv) > 2 else 10
DEG_LEVELS = np.arange(50, 101, PASSO_PP)
PISTAS = [1, 2, 3, 4]

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DATA_DIR   = C.DADOS / _SUBDIR
MODELS_DIR = C.MODELOS / f"so_assento_{_SUBDIR}"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

_LOG_DIR = C.LOGS / Path(__file__).stem
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_LOG_FILE = _LOG_DIR / f"{Path(__file__).stem}_{_SUBDIR}_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S",
                    handlers=[logging.FileHandler(_LOG_FILE, encoding="utf-8"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)


# =============================================================================
# SEÇÃO 1 — Dados e montagem das entradas
# =============================================================================
def carregar():
    csvs = sorted(DATA_DIR.glob("mfcc_seed*.csv"))
    if not csvs:
        raise FileNotFoundError(f"nenhum CSV em {DATA_DIR}")
    df = pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)
    seeds = sorted(df.seed_base.unique()); n = len(seeds)
    n_tr, n_va = int(round(FRAC_TRAIN * n)), int(round(FRAC_VAL * n))
    return df, seeds[:n_tr], seeds[n_tr:n_tr + n_va], seeds[n_tr + n_va:]


def colunas_assento(df):
    """As 20 colunas de MFCC do assento, na ordem original do CSV."""
    return [c for c in df.columns if c.startswith("mfcc_") and "assento" in c]


def X_estagio1(df, cols):
    """22 features: MFCC do assento + velocidade (linear e quadrática)."""
    return np.hstack([df[cols].values,
                      df[["vel_kmh"]].values,
                      df[["vel_kmh"]].values ** 2])


def X_estagio2(df, cols, pista, ohe):
    """26 features: as 22 do Estágio 1 + pista_cn em one-hot."""
    return np.hstack([X_estagio1(df, cols),
                      ohe.transform(np.asarray(pista).reshape(-1, 1))])


def para_classe(cont):
    return DEG_LEVELS[np.argmin(np.abs(DEG_LEVELS[:, None] - cont[None, :]), axis=0)]


# =============================================================================
# SEÇÃO 2 — Avaliação
# =============================================================================
def relatar_classificacao(y, p, rotulos, titulo):
    cm = confusion_matrix(y, p, labels=rotulos)
    linhas = ["        " + "".join(f"{r:>6}" for r in rotulos)]
    linhas += [f"  {rotulos[i]:>4}  " + "".join(f"{v:6d}" for v in row)
               for i, row in enumerate(cm)]
    acc = accuracy_score(y, p) * 100
    f1 = f1_score(y, p, average="macro", zero_division=0)
    log.info("\n%s\n  %s\n%s\n  Acurácia : %.2f %%\n  F1 macro : %.4f\n"
             "\n  Matriz de confusão (linhas=real, colunas=predito):\n%s\n\n%s",
             "=" * 70, titulo, "=" * 70, acc, f1, "\n".join(linhas),
             classification_report(y, p, labels=rotulos,
                                   target_names=[str(r) for r in rotulos],
                                   zero_division=0, digits=4))
    return dict(acuracia=acc, f1_macro=f1, cm=cm.tolist())


def relatar_regressao(cont, y, titulo):
    pred = para_classe(cont)
    err = np.abs(pred - y)
    m = dict(mae_continuo=float(np.abs(cont - y).mean()),
             r2=float(r2_score(y, cont)),
             spearman=float(spearmanr(y, cont).statistic),
             acuracia=float(accuracy_score(y, pred) * 100),
             f1_macro=float(f1_score(y, pred, average="macro", zero_division=0)),
             erro_pp=float(err.mean()),
             dentro_1_classe=float((err <= PASSO_PP).mean() * 100))
    cm = confusion_matrix(y, pred, labels=DEG_LEVELS)
    linhas = ["          " + "".join(f"{d:>6d}" for d in DEG_LEVELS)]
    linhas += [f"   {DEG_LEVELS[i]:>4d}   " + "".join(f"{v:6d}" for v in row)
               for i, row in enumerate(cm)]
    log.info("\n%s\n  %s\n%s\n"
             "  ---- estimativa CONTÍNUA ----\n"
             "  Erro absoluto médio : %.2f p.p.\n  R²                  : %.4f\n"
             "  Spearman            : %.4f\n"
             "  ---- após arredondar ----\n"
             "  Acurácia            : %.2f %%\n  Dentro de ±1 classe : %.2f %%\n"
             "  Erro médio          : %.2f p.p.\n  F1 macro            : %.4f\n"
             "\n  Matriz de confusão:\n%s",
             "=" * 70, titulo, "=" * 70, m["mae_continuo"], m["r2"], m["spearman"],
             m["acuracia"], m["dentro_1_classe"], m["erro_pp"], m["f1_macro"],
             "\n".join(linhas))
    m["cm"] = cm.tolist()
    return m


# =============================================================================
# SEÇÃO 3 — Execução
# =============================================================================
log.info("%s\n  PIPELINE SÓ-ASSENTO — sem o acelerômetro do chassi\n%s", "#" * 70, "#" * 70)
df, s_tr, s_va, s_te = carregar()
cols = colunas_assento(df)
d_tr, d_va, d_te = (df[df.seed_base.isin(s)] for s in (s_tr, s_va, s_te))
log.info("Dados  : %s — %d simulações, %d rodadas", DATA_DIR, len(df), df.seed_base.nunique())
log.info("Split  : treino %d | val %d | teste %d (por rodada)", len(d_tr), len(d_va), len(d_te))
log.info("Grade  : %d classes de %d p.p. — %s", len(DEG_LEVELS), PASSO_PP, DEG_LEVELS.tolist())
log.info("Entradas — Estágio 1: %d features (%d MFCC assento + vel + vel²)", len(cols) + 2, len(cols))
log.info("Entradas — Estágio 2: %d features (as 22 + pista one-hot)\n", len(cols) + 6)

# ---------------- ESTÁGIO 1 ----------------
log.info("%s\n  ESTÁGIO 1 — classe da via, só com o assento\n%s", "=" * 70, "=" * 70)
X1_tr = X_estagio1(d_tr, cols)
sc1 = StandardScaler().fit(X1_tr)
clf = LogisticRegression(C=1.0, max_iter=5000).fit(sc1.transform(X1_tr), d_tr.pista_cn)

pista_pred = {}
met1 = {}
for nome, d in [("Treino", d_tr), ("Val", d_va), ("Teste", d_te)]:
    p = clf.predict(sc1.transform(X_estagio1(d, cols)))
    pista_pred[nome] = p
    met1[nome] = relatar_classificacao(d.pista_cn.values, p, PISTAS,
                                       f"ESTÁGIO 1 — {nome}")

# ---------------- ESTÁGIO 2 ----------------
log.info("%s\n  ESTÁGIO 2 — degradação, só com o assento + pista\n%s", "=" * 70, "=" * 70)
ohe = OneHotEncoder(sparse_output=False).fit(d_tr[["pista_cn"]])
X2_tr = X_estagio2(d_tr, cols, d_tr.pista_cn.values, ohe)   # teacher forcing: pista REAL
sc2 = StandardScaler().fit(X2_tr)
reg = RidgeCV(alphas=np.logspace(-2, 3, 20)).fit(sc2.transform(X2_tr), d_tr.deg_pct)
log.info("Alpha escolhido (LOOCV interno ao treino): %.4f\n", reg.alpha_)

met2 = {}
for nome, d in [("Treino", d_tr), ("Val", d_va), ("Teste", d_te)]:
    for modo, pista in [("pista real", d.pista_cn.values),
                        ("pista predita (cascata)", pista_pred[nome])]:
        cont = reg.predict(sc2.transform(X_estagio2(d, cols, pista, ohe)))
        met2[f"{nome} — {modo}"] = relatar_regressao(cont, d.deg_pct.values,
                                                     f"ESTÁGIO 2 — {nome} — {modo}")

# ---------------- Salvamento ----------------
joblib.dump(clf, MODELS_DIR / "estagio1_pista.pkl")
joblib.dump(sc1, MODELS_DIR / "estagio1_scaler.pkl")
joblib.dump(reg, MODELS_DIR / "estagio2_degradacao.pkl")
joblib.dump(sc2, MODELS_DIR / "estagio2_scaler.pkl")
joblib.dump(ohe, MODELS_DIR / "onehot_pista.pkl")
with open(MODELS_DIR / "resultados.json", "w") as f:
    json.dump(dict(dataset=_SUBDIR, passo_pp=PASSO_PP, niveis=DEG_LEVELS.tolist(),
                   colunas_mfcc=cols, n_features_e1=len(cols) + 2, n_features_e2=len(cols) + 6,
                   alpha=float(reg.alpha_), seeds_treino=s_tr, seeds_val=s_va, seeds_teste=s_te,
                   estagio1=met1, estagio2=met2, gerado_em=str(datetime.now())),
              f, indent=2, default=float)

t = met2["Teste — pista predita (cascata)"]
log.info("\n=== CONCLUÍDO — sistema só com o assento ===\n"
         "  Estágio 1 (teste)        : %.2f %% de acurácia\n"
         "  Estágio 2 (teste, cascata): erro %.2f p.p. | %.1f %% exato | %.1f %% dentro de ±1 classe\n"
         "  Artefatos : %s\n  Log       : %s",
         met1["Teste"]["acuracia"], t["erro_pp"], t["acuracia"],
         t["dentro_1_classe"], MODELS_DIR, _LOG_FILE)
