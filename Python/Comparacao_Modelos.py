"""
=============================================================================
COMPARAÇÃO DE MODELOS E GERAÇÃO DE FIGURAS — TCC Gabriel S. Mozel
=============================================================================
Reavalia todos os modelos tabulares sobre as mesmas features e o mesmo split,
consolida os resultados das redes (lidos dos JSON salvos), e gera as figuras
do relatório.

Todos os modelos são avaliados com DUAS métricas de acerto:
  - EXATO      : predição cai na classe correta
  - ±1 CLASSE  : predição cai na classe correta ou numa adjacente
                 (na grade de 10 pp isso é ±10 pp; na de 5 pp, ±5 pp)

Uso:
    python Comparacao_Modelos.py
Saída:
    TCC_Final/03_RESULTADOS/figuras/*.png
    TCC_Final/03_RESULTADOS/metricas/comparacao_modelos.csv
=============================================================================
"""

import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from sklearn.linear_model import RidgeCV, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from scipy.stats import spearmanr

RAIZ    = Path(__file__).resolve().parent
FIG_DIR = RAIZ.parent / "TCC_Final" / "03_RESULTADOS" / "figuras"
MET_DIR = RAIZ.parent / "TCC_Final" / "03_RESULTADOS" / "metricas"
FIG_DIR.mkdir(parents=True, exist_ok=True)
MET_DIR.mkdir(parents=True, exist_ok=True)

# --- Paleta (validada; slots 1–3 são seguros para daltonismo em todos os pares) --
AZUL, LARANJA, AGUA = "#2a78d6", "#eb6834", "#1baf7a"
CINZA_TXT, CINZA_SEC, CINZA_GRID = "#0b0b0b", "#52514e", "#dcdbd6"
RAMPA_AZUL = LinearSegmentedColormap.from_list(
    "azul_seq", ["#ffffff", "#cde2fb", "#9ec5f4", "#5598e7", "#2a78d6", "#184f95"])

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA_SEC, "axes.labelcolor": CINZA_TXT,
    "text.color": CINZA_TXT, "xtick.color": CINZA_SEC, "ytick.color": CINZA_SEC,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": CINZA_GRID, "grid.linewidth": 0.6,
})


# =============================================================================
# SEÇÃO 1 — Dados e avaliação comum
# =============================================================================
def carregar(subdir):
    csvs = sorted((RAIZ / "dados" / subdir).glob("mfcc_seed*.csv"))
    if not csvs:
        return None
    return pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)


def preparar(df):
    """Split por rodada (60/20/20) e matriz de features padronizada."""
    seeds = sorted(df.seed_base.unique()); n = len(seeds)
    tr, va, te = seeds[:int(.6*n)], seeds[int(.6*n):int(.8*n)], seeds[int(.8*n):]
    cols = [c for c in df.columns if c.startswith("mfcc_")]
    ohe = OneHotEncoder(sparse_output=False)

    def X(d, fit=False):
        oh = ohe.fit_transform(d[["pista_cn"]]) if fit else ohe.transform(d[["pista_cn"]])
        return np.hstack([d[cols].values, d[["vel_kmh"]].values,
                          d[["vel_kmh"]].values ** 2, oh])

    d_tr, d_va, d_te = (df[df.seed_base.isin(s)] for s in (tr, va, te))
    sc = StandardScaler().fit(X(d_tr, fit=True))
    return (sc.transform(X(d_tr)), d_tr, sc.transform(X(d_va)), d_va,
            sc.transform(X(d_te)), d_te)


def metricas(pred, y_true, passo):
    """EXATO e ±1 CLASSE, além do erro em pontos percentuais."""
    erro = np.abs(pred - y_true)
    return dict(
        acuracia=accuracy_score(y_true, pred) * 100,
        f1=f1_score(y_true, pred, average="macro", zero_division=0),
        tol1=(erro <= passo).mean() * 100,      # ±1 classe
        erro_pp=erro.mean(),
    )


def para_classe(pred_cont, niveis):
    return niveis[np.argmin(np.abs(niveis[:, None] - pred_cont[None, :]), axis=0)]


# =============================================================================
# SEÇÃO 2 — Avaliação de todos os modelos tabulares
# =============================================================================
def avaliar_tabulares(subdir, passo, rotulo):
    df = carregar(subdir)
    if df is None:
        return [], None
    niveis = np.arange(50, 101, passo)
    Xtr, dtr, Xva, dva, Xte, dte = preparar(df)
    ytr, yte = dtr.deg_pct.values, dte.deg_pct.values
    linhas, matrizes = [], {}

    # Ridge (regressão + arredondamento)
    r = RidgeCV(alphas=np.logspace(-2, 3, 20)).fit(Xtr, ytr)
    pc = r.predict(Xte)
    pred = para_classe(pc, niveis)
    m = metricas(pred, yte, passo)
    m.update(modelo="Ridge (regressão)", dataset=rotulo, passo=passo,
             erro_continuo=np.abs(pc - yte).mean(), spearman=spearmanr(yte, pc).statistic,
             f1_treino=f1_score(ytr, para_classe(r.predict(Xtr), niveis),
                                average="macro", zero_division=0))
    linhas.append(m); matrizes["Ridge"] = confusion_matrix(yte, pred, labels=niveis)

    # Random Forest (regressor)
    rf = RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=4).fit(Xtr, ytr)
    pc = rf.predict(Xte); pred = para_classe(pc, niveis)
    m = metricas(pred, yte, passo)
    m.update(modelo="Random Forest (regr.)", dataset=rotulo, passo=passo,
             erro_continuo=np.abs(pc - yte).mean(), spearman=spearmanr(yte, pc).statistic,
             f1_treino=f1_score(ytr, para_classe(rf.predict(Xtr), niveis),
                                average="macro", zero_division=0))
    linhas.append(m); matrizes["RandomForest"] = confusion_matrix(yte, pred, labels=niveis)

    # Random Forest (classificador)
    rfc = RandomForestClassifier(n_estimators=400, random_state=42, n_jobs=4).fit(Xtr, ytr)
    pred = rfc.predict(Xte)
    m = metricas(pred, yte, passo)
    m.update(modelo="Random Forest (class.)", dataset=rotulo, passo=passo,
             erro_continuo=np.nan, spearman=spearmanr(yte, pred).statistic,
             f1_treino=f1_score(ytr, rfc.predict(Xtr), average="macro", zero_division=0))
    linhas.append(m)

    # Regressão logística multinomial
    lr = LogisticRegression(C=1.0, max_iter=3000).fit(Xtr, ytr)
    pred = lr.predict(Xte)
    m = metricas(pred, yte, passo)
    m.update(modelo="Regressão logística", dataset=rotulo, passo=passo,
             erro_continuo=np.nan, spearman=spearmanr(yte, pred).statistic,
             f1_treino=f1_score(ytr, lr.predict(Xtr), average="macro", zero_division=0))
    linhas.append(m)

    return linhas, matrizes


def resultados_pinn(subdir, passo, rotulo):
    """Lê as métricas já salvas pelo PINN_Degradacao_Pipeline.
    A execução original da grade de 10 pp é anterior ao sufixo de dataset no
    nome do diretório, por isso o caminho alternativo `pinn_degradacao/`."""
    p = RAIZ / "models" / f"pinn_degradacao_{subdir}" / "resultados_pinn.json"
    if not p.exists():
        p = RAIZ / "models" / "pinn_degradacao" / "resultados_pinn.json"
    if not p.exists():
        return []
    info = json.loads(p.read_text())
    cfg = info["melhor_config"]; t = info["metricas"][cfg]["test"]
    # `mae_pp` só passou a ser gravado depois da rodada de 10 pp; deriva-se do
    # erro ordinal em classes quando ausente.
    mae_pp = t.get("mae_pp", t["mae_ordinal"] * passo)
    return [dict(modelo="PINN (classificação)", dataset=rotulo, passo=passo,
                 acuracia=t["acc"] * 100, f1=t["f1_macro"],
                 tol1=t["tol_acc"] * 100, erro_pp=mae_pp,
                 erro_continuo=np.nan, spearman=np.nan,
                 f1_treino=info["metricas_treino_modelo_final"]["f1_macro"])]


# =============================================================================
# SEÇÃO 3 — Figuras
# =============================================================================
def fig_comparacao_modelos(tab):
    """Barras agrupadas: acerto exato × dentro de ±1 classe."""
    for passo, arq, titulo in [
            (10, "fig1_comparacao_modelos_10pp.png", "Grade de 10 p.p. (6 classes)"),
            (5,  "fig2_comparacao_modelos_5pp.png",  "Grade de 5 p.p. (11 classes)")]:
        d = tab[tab.passo == passo].sort_values("acuracia")
        if d.empty:
            continue
        fig, ax = plt.subplots(figsize=(7.2, 3.4))
        y = np.arange(len(d)); h = 0.38
        ax.barh(y + h/2, d.tol1, h, color=AGUA, label="Dentro de ±1 classe", zorder=3)
        ax.barh(y - h/2, d.acuracia, h, color=AZUL, label="Acerto exato", zorder=3)
        for i, (a, t) in enumerate(zip(d.acuracia, d.tol1)):
            ax.text(a + 1.2, i - h/2, f"{a:.1f}", va="center", fontsize=8, color=CINZA_SEC)
            ax.text(t + 1.2, i + h/2, f"{t:.1f}", va="center", fontsize=8, color=CINZA_SEC)
        acaso = 100 / (len(np.arange(50, 101, passo)))
        ax.axvline(acaso, color=CINZA_SEC, ls=":", lw=1,
                   label=f"Acaso ({acaso:.1f} %)", zorder=2)
        ax.set_yticks(y); ax.set_yticklabels(d.modelo)
        ax.set_xlabel("Acerto no conjunto de teste [%]"); ax.set_xlim(0, 108)
        ax.set_title(titulo, loc="left", pad=8)
        ax.xaxis.grid(True, zorder=0); ax.set_axisbelow(True)
        # legenda abaixo do eixo: dentro da área de plotagem ela colidia com os
        # rótulos das barras inferiores
        ax.legend(frameon=False, fontsize=8, ncol=3,
                  loc="upper center", bbox_to_anchor=(0.5, -0.22))
        fig.tight_layout(); fig.savefig(FIG_DIR / arq, dpi=200, bbox_inches="tight")
        plt.close(fig)
        print("  ->", arq)


def fig_erro_pp(tab):
    """Erro médio em pontos percentuais — métrica comparável entre grades."""
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    grades = [(10, AZUL, "Grade 10 p.p."), (5, LARANJA, "Grade 5 p.p.")]
    modelos = list(dict.fromkeys(tab.modelo))
    x = np.arange(len(modelos)); w = 0.38
    for k, (passo, cor, rot) in enumerate(grades):
        d = tab[tab.passo == passo].set_index("modelo").reindex(modelos)
        pos = x + (k - 0.5) * w
        ax.bar(pos, d.erro_pp.values, w, color=cor, label=rot, zorder=3)
        for xi, v in zip(pos, d.erro_pp.values):
            if not np.isnan(v):
                ax.text(xi, v + 0.12, f"{v:.2f}", ha="center", fontsize=8, color=CINZA_SEC)
    ax.set_xticks(x); ax.set_xticklabels(modelos, fontsize=8)
    ax.set_ylabel("Erro médio [pontos percentuais]")
    ax.set_title("Erro de estimativa da degradação (menor é melhor)", loc="left", pad=8)
    ax.yaxis.grid(True, zorder=0); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(FIG_DIR / "fig3_erro_pontos_percentuais.png", dpi=200)
    plt.close(fig); print("  -> fig3_erro_pontos_percentuais.png")


def fig_overfitting(tab):
    """Treino × teste: expõe a memorização dos modelos de alta variância."""
    d = tab[tab.passo == 10].dropna(subset=["f1_treino"]).sort_values("f1")
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    y = np.arange(len(d)); h = 0.38
    ax.barh(y + h/2, d.f1_treino, h, color=LARANJA, label="Treino", zorder=3)
    ax.barh(y - h/2, d.f1, h, color=AZUL, label="Teste", zorder=3)
    for i, (tr, te) in enumerate(zip(d.f1_treino, d.f1)):
        ax.text(tr + .012, i + h/2, f"{tr:.3f}", va="center", fontsize=8, color=CINZA_SEC)
        ax.text(te + .012, i - h/2, f"{te:.3f}", va="center", fontsize=8, color=CINZA_SEC)
    ax.set_yticks(y); ax.set_yticklabels(d.modelo)
    ax.set_xlabel("F1 macro"); ax.set_xlim(0, 1.15)
    ax.set_title("Treino × teste — quanto maior a distância, mais o modelo decorou",
                 loc="left", pad=8)
    ax.xaxis.grid(True, zorder=0); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncol=2,
              loc="upper center", bbox_to_anchor=(0.5, -0.18))
    fig.tight_layout(); fig.savefig(FIG_DIR / "fig4_treino_vs_teste.png", dpi=200,
                                    bbox_inches="tight")
    plt.close(fig); print("  -> fig4_treino_vs_teste.png")


def fig_matriz(cm, niveis, titulo, arquivo):
    fig, ax = plt.subplots(figsize=(4.6, 4.1))
    pct = cm / cm.sum(axis=1, keepdims=True) * 100
    im = ax.imshow(pct, cmap=RAMPA_AZUL, vmin=0, vmax=100)
    for i in range(len(niveis)):
        for j in range(len(niveis)):
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=7,
                        color="white" if pct[i, j] > 55 else CINZA_TXT)
    ax.set_xticks(range(len(niveis))); ax.set_xticklabels(niveis, fontsize=7)
    ax.set_yticks(range(len(niveis))); ax.set_yticklabels(niveis, fontsize=7)
    ax.set_xlabel("Predito [% de saúde]"); ax.set_ylabel("Real [% de saúde]")
    ax.set_title(titulo, loc="left", fontsize=9, pad=8)
    fig.colorbar(im, ax=ax, shrink=.8, label="% da linha")
    fig.tight_layout(); fig.savefig(FIG_DIR / arquivo, dpi=200); plt.close(fig)
    print("  ->", arquivo)


def fig_escala_dados():
    camp = [10, 20, 30]; f1 = [0.478, 0.554, 0.650]; tol = [85.8, 92.5, 99.1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    a1.plot(camp, f1, "-o", color=AZUL, lw=2, ms=7, zorder=3)
    for c, v in zip(camp, f1):
        a1.annotate(f"{v:.3f}", (c, v), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8, color=CINZA_SEC)
    a1.set_xlabel("Campanhas de simulação"); a1.set_ylabel("F1 macro (teste)")
    a1.set_title("PINN — F1 macro", loc="left"); a1.set_ylim(0.40, 0.72)
    a2.plot(camp, tol, "-o", color=AGUA, lw=2, ms=7, zorder=3)
    for c, v in zip(camp, tol):
        a2.annotate(f"{v:.1f} %", (c, v), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8, color=CINZA_SEC)
    a2.set_xlabel("Campanhas de simulação"); a2.set_ylabel("Dentro de ±1 classe [%]")
    a2.set_title("PINN — acerto tolerante", loc="left"); a2.set_ylim(82, 103)
    for a in (a1, a2):
        a.set_xticks(camp); a.yaxis.grid(True, zorder=0); a.set_axisbelow(True)
    fig.suptitle("Curva de escala — o desempenho não saturou", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG_DIR / "fig7_curva_escala_dados.png", dpi=200); plt.close(fig)
    print("  -> fig7_curva_escala_dados.png")


def fig_quadro_mfcc():
    quadros = [5, 10, 15]
    sinal = [0.0654, 0.0646, 0.0648]; ruido = [0.1061, 0.0960, 0.0890]
    erro_A = [4.74, 4.14, 4.48]; erro_B = [4.69, 4.00, 4.39]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    a1.plot(quadros, sinal, "-o", color=AZUL, lw=2, ms=7, label="Sinal (5 p.p.)", zorder=3)
    a1.plot(quadros, ruido, "-s", color=LARANJA, lw=2, ms=7, label="Ruído (perfil de via)", zorder=3)
    a1.set_xlabel("Comprimento do quadro [s]"); a1.set_ylabel("Magnitude no espaço MFCC")
    a1.set_title("O sinal é constante; o ruído cai", loc="left")
    a1.set_xticks(quadros); a1.set_ylim(0, 0.125)
    a1.legend(frameon=False, fontsize=8)
    a2.plot(quadros, erro_A, "-o", color=AZUL, lw=2, ms=7, label="Só entropia cruzada", zorder=3)
    a2.plot(quadros, erro_B, "-s", color=AGUA, lw=2, ms=7, label="+ perda ordinal", zorder=3)
    a2.set_xlabel("Comprimento do quadro [s]"); a2.set_ylabel("Erro médio [p.p.]")
    a2.set_title("Ótimo em 10 s", loc="left"); a2.set_xticks(quadros)
    a2.legend(frameon=False, fontsize=8)
    for a in (a1, a2):
        a.yaxis.grid(True, zorder=0); a.set_axisbelow(True)
    fig.suptitle("Comprimento do quadro MFCC — o ganho vem de reduzir variância, não de resolução",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(FIG_DIR / "fig8_quadro_mfcc.png", dpi=200); plt.close(fig)
    print("  -> fig8_quadro_mfcc.png")


def fig_dispersao_ridge():
    """Predito × real da Ridge, e distribuição do erro contínuo."""
    df = carregar("mfcc")
    Xtr, dtr, Xva, dva, Xte, dte = preparar(df)
    r = RidgeCV(alphas=np.logspace(-2, 3, 20)).fit(Xtr, dtr.deg_pct)
    pc = r.predict(Xte); y = dte.deg_pct.values; err = pc - y

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.1))
    jit = (np.random.default_rng(0).random(len(y)) - .5) * 3.2
    a1.scatter(y + jit, pc, s=5, alpha=.25, color=AZUL, edgecolors="none", zorder=3)
    a1.plot([45, 105], [45, 105], color=CINZA_SEC, lw=1.2, ls="--", zorder=4)
    a1.set_xlabel("Real [% de saúde]"); a1.set_ylabel("Estimado [% de saúde]")
    a1.set_xlim(45, 105); a1.set_ylim(45, 105)
    a1.set_title(f"Ridge — R² = {r.score(Xte, y):.3f}", loc="left")

    a2.hist(np.abs(err), bins=30, color=AZUL, zorder=3)
    a2.axvline(np.abs(err).mean(), color=LARANJA, lw=2, zorder=4,
               label=f"Média = {np.abs(err).mean():.2f} p.p.")
    a2.axvline(np.percentile(np.abs(err), 90), color=AGUA, lw=2, ls="--", zorder=4,
               label=f"P90 = {np.percentile(np.abs(err),90):.2f} p.p.")
    a2.set_xlabel("Erro absoluto [p.p.]"); a2.set_ylabel("Simulações de teste")
    a2.set_title("Distribuição do erro", loc="left"); a2.legend(frameon=False, fontsize=8)
    for a in (a1, a2):
        a.grid(True, zorder=0); a.set_axisbelow(True)
    fig.suptitle("Estimativa contínua da Ridge — grade de 10 p.p., 864 simulações de teste",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(FIG_DIR / "fig9_ridge_dispersao_erro.png", dpi=200); plt.close(fig)
    print("  -> fig9_ridge_dispersao_erro.png")


# =============================================================================
# SEÇÃO 4 — Execução
# =============================================================================
if __name__ == "__main__":
    print("Avaliando modelos tabulares...")
    linhas, mats10 = avaliar_tabulares("mfcc", 10, "10 p.p. (quadro 5 s)")
    linhas += resultados_pinn("mfcc", 10, "10 p.p. (quadro 5 s)")
    l5, mats5 = avaliar_tabulares("mfcc_5pp_f10", 5, "5 p.p. (quadro 10 s)")
    linhas += l5 + resultados_pinn("mfcc_5pp_f10", 5, "5 p.p. (quadro 10 s)")

    tab = pd.DataFrame(linhas)[
        ["modelo", "dataset", "passo", "acuracia", "tol1", "f1", "f1_treino",
         "erro_pp", "erro_continuo", "spearman"]]
    tab.to_csv(MET_DIR / "comparacao_modelos.csv", index=False)
    print(tab.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    print("\nGerando figuras...")
    fig_comparacao_modelos(tab)
    fig_erro_pp(tab)
    fig_overfitting(tab)
    if mats10:
        fig_matriz(mats10["Ridge"], np.arange(50, 101, 10),
                   "Ridge — grade de 10 p.p. (teste)", "fig5_matriz_ridge_10pp.png")
        fig_matriz(mats10["RandomForest"], np.arange(50, 101, 10),
                   "Random Forest — grade de 10 p.p. (teste)", "fig6_matriz_rf_10pp.png")
    if mats5:
        fig_matriz(mats5["Ridge"], np.arange(50, 101, 5),
                   "Ridge — grade de 5 p.p. (teste)", "fig10_matriz_ridge_5pp.png")
    fig_escala_dados()
    fig_quadro_mfcc()
    fig_dispersao_ridge()
    print(f"\nFiguras em: {FIG_DIR}")
