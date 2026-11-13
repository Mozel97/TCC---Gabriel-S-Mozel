"""
=============================================================================
TESTE FORA DA GRADE — TCC Gabriel S. Mozel
=============================================================================
Avalia os modelos em graus de degradação que NÃO existem na grade de treino
(50, 60, 70, 80, 90, 100 %). Foram simulados 55, 63, 73, 81, 88 e 95 % —
nenhum deles visto por qualquer modelo.

Por que este teste importa
--------------------------
Um veículo real não tem a suspensão exatamente em 70 % ou 80 % de saúde: a
degradação é contínua. Se o sistema só souber responder nos valores da grade
de treino, ele é um artefato do experimento, não um instrumento de medida.

O teste separa de forma limpa as duas formulações:
  - REGRESSÃO (Ridge): a saída é contínua, então pode interpolar entre os
    níveis vistos;
  - CLASSIFICAÇÃO (PINN): a saída é um `argmax` sobre 6 classes, logo só
    consegue devolver valores da grade — 73 % nunca poderá ser respondido.

Uso:
    python Teste_ForaDaGrade.py
Requer:
    dados/mfcc_offgrid/   (gerar com doe.degradacoes = [95,88,81,73,63,55])
Saída:
    03-QA/figuras/fig11_*.png, fig12_*.png
    03-QA/metricas/teste_fora_da_grade.csv
=============================================================================
"""

import glob
import json
import sys
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C

FIG  = C.FIGURAS
MET  = C.METRICAS
FIG.mkdir(parents=True, exist_ok=True); MET.mkdir(parents=True, exist_ok=True)

AZUL, LARANJA, AGUA = "#2a78d6", "#eb6834", "#1baf7a"
CINZA, GRID = "#52514e", "#dcdbd6"
GRADE = np.array([50, 60, 70, 80, 90, 100])

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": "#0b0b0b",
    "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": GRID, "grid.linewidth": 0.6,
})


class PINNDegradacao(nn.Module):
    def __init__(self, nf, h, e, dr, nc):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(nf, h), nn.ReLU(), nn.Dropout(dr),
                                     nn.Linear(h, e), nn.ReLU(), nn.Dropout(dr))
        self.head_cls = nn.Linear(e, nc); self.head_phys = nn.Linear(e, 1)

    def forward(self, x):
        c = self.encoder(x)
        return self.head_cls(c), self.head_phys(c).squeeze(-1)


def predizer_todos(df):
    """Aplica os três modelos ao conjunto fora da grade."""
    cols = [c for c in df.columns if c.startswith("mfcc_")]

    d = C.MODELOS / "regressao_mfcc"
    oh = joblib.load(d / "onehot_pista.pkl")
    X = np.hstack([df[cols].values, df[["vel_kmh"]].values,
                   df[["vel_kmh"]].values ** 2, oh.transform(df[["pista_cn"]])])
    df["ridge"] = joblib.load(d / "ridge_mfcc.pkl").predict(
        joblib.load(d / "scaler.pkl").transform(X))

    d = C.MODELOS / "pinn_degradacao"
    info = json.loads((d / "resultados_pinn.json").read_text())
    ck = torch.load(d / f"pinn_{info['melhor_config']}_init42.pt", weights_only=True)
    cf = ck["config"]
    net = PINNDegradacao(cf["n_feats"], cf["hidden"], cf["emb_dim"],
                         cf["dropout"], cf["n_classes"])
    net.load_state_dict(ck["model_state_dict"]); net.eval()
    Xp = np.hstack([df[cols].values, df[["vel_kmh"]].values,
                    df[["vel_kmh"]].values ** 2,
                    joblib.load(d / "onehot_pista_pinn.pkl").transform(df[["pista_cn"]])])
    with torch.no_grad():
        lg, _ = net(torch.tensor(joblib.load(d / "scaler_pinn.pkl").transform(Xp),
                                 dtype=torch.float32))
    df["pinn"] = GRADE[lg.argmax(1).numpy()]

    d = C.MODELOS / "so_assento_mfcc"
    ass = [c for c in cols if "assento" in c]
    x1 = np.hstack([df[ass].values, df[["vel_kmh"]].values, df[["vel_kmh"]].values ** 2])
    pista = joblib.load(d / "estagio1_pista.pkl").predict(
        joblib.load(d / "estagio1_scaler.pkl").transform(x1))
    x2 = np.hstack([x1, joblib.load(d / "onehot_pista.pkl").transform(pista.reshape(-1, 1))])
    df["so_assento"] = joblib.load(d / "estagio2_degradacao.pkl").predict(
        joblib.load(d / "estagio2_scaler.pkl").transform(x2))
    df["pista_pred"] = pista
    return df


def predizer_vcont(df):
    """Os dois modelos da campanha de velocidades contínuas, só com o assento:
    o Ridge é o sistema final (pipeline_final/modelo) e a PINN é a da comparação
    entre formulações (comparacao_so_assento.py mfcc_vcont). Nos dois, a classe
    da via é a predita pelo Estágio 1 do sistema final, como em operação.
    Usar em dados/mfcc_offgrid_vcont/."""
    d = C.PY / "pipeline_final" / "modelo"
    ass = [c for c in df.columns if c.startswith("mfcc_") and "assento" in c]
    x1 = np.hstack([df[ass].values, df[["vel_kmh"]].values, df[["vel_kmh"]].values ** 2])
    pista = joblib.load(d / "estagio1_pista.pkl").predict(
        joblib.load(d / "estagio1_scaler.pkl").transform(x1))
    x2 = np.hstack([x1, joblib.load(d / "onehot_pista.pkl").transform(pista.reshape(-1, 1))])
    df["ridge"] = joblib.load(d / "estagio2_degradacao.pkl").predict(
        joblib.load(d / "estagio2_scaler.pkl").transform(x2))
    df["pista_pred"] = pista

    d = C.MODELOS / "pinn_so_assento_mfcc_vcont"
    ck = torch.load(d / "pinn.pt", weights_only=True)
    cf, niveis = ck["config"], np.array(ck["niveis"])
    net = PINNDegradacao(cf["n_feats"], cf["hidden"], cf["emb_dim"], cf["dropout"], len(niveis))
    net.load_state_dict(ck["state"]); net.eval()
    xp = np.hstack([x1, joblib.load(d / "onehot_pista.pkl").transform(
        pd.DataFrame({"pista_cn": pista}))])
    with torch.no_grad():
        lg, sh = net(torch.tensor(joblib.load(d / "scaler.pkl").transform(xp),
                                 dtype=torch.float32))
    df["pinn"] = niveis[lg.argmax(1).numpy()]
    # saída contínua da mesma rede: a cabeça física estima s = √(integridade/100)
    df["pinn_cont"] = 100.0 * sh.numpy() ** 2
    return df


def fig_resposta(df):
    """Predito × real: a regressão interpola, o classificador só degraus."""
    # com a saída contínua da PINN (predizer_vcont), um terceiro painel na mesma formulação do Ridge
    paineis = [("ridge", AZUL, "Ridge — saída contínua"), ("pinn", LARANJA, "PINN — saída em classes")]
    if "pinn_cont" in df:
        paineis.append(("pinn_cont", "#8a5cc2", "PINN — saída contínua"))
    tam = (7.6, 3.4) if len(paineis) == 2 else (3.25 * len(paineis), 3.1)   # 3 painéis: letras legíveis na largura da página
    fig, axs = plt.subplots(1, len(paineis), figsize=tam, sharey=True)
    a1 = axs[0]
    niveis = np.sort(df.deg_pct.unique())
    jit = (np.random.default_rng(0).random(len(df)) - .5) * 2.4

    for ax, (col, cor, tit) in zip(axs, paineis):
        for g in GRADE:                                    # grade de treino
            ax.axhline(g, color=GRID, lw=.8, zorder=0)
            ax.axvline(g, color=GRID, lw=.8, zorder=0)
        ax.scatter(df.deg_pct + jit, df[col], s=6, alpha=.20, color=cor,
                   edgecolors="none", zorder=3)
        med = df.groupby("deg_pct")[col].mean()
        ax.plot(med.index, med.values, "-o", color=cor, lw=2, ms=6, zorder=5,
                label="média por nível")
        ax.plot([50, 100], [50, 100], "--", color=CINZA, lw=1.2, zorder=4, label="ideal")
        if "pinn_cont" in df:                              # erro médio de cada painel, na própria figura
            ax.text(0.97, 0.05, f"erro {np.abs(df[col] - df.deg_pct).mean():.2f} p.p.",
                    transform=ax.transAxes, ha="right", fontsize=9)
        ax.set_xticks(niveis); ax.set_xticklabels(niveis, fontsize=8)
        ax.set_xlim(50, 100); ax.set_ylim(40, 106)        # 40: um ponto do Ridge fica em 44 %
        ax.set_xlabel("Degradação real [%] — fora da grade")
        ax.set_title(tit, loc="left")
        ax.legend(frameon=False, fontsize=8, loc="upper left")
    a1.set_ylabel("Degradação estimada [%]")
    fig.suptitle("Resposta a valores nunca vistos no treino — linhas cinza = grade de treino",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig11_resposta_fora_da_grade.png", dpi=200); plt.close(fig)
    print("  -> fig11_resposta_fora_da_grade.png")


def fig_erro(df, erro_grade):
    """Erro por nível, dentro e fora da grade."""
    fig, ax = plt.subplots(figsize=(7.6, 3.3))
    niveis = np.sort(df.deg_pct.unique())
    larg = 2.0
    for k, (col, cor, rot) in enumerate([("ridge", AZUL, "Ridge (regressão)"),
                                         ("so_assento", AGUA, "Só-assento (regressão)"),
                                         ("pinn", LARANJA, "PINN (classificação)")]):
        # erro calculado antes do groupby: `include_groups=False` removeria a
        # própria coluna de agrupamento de dentro do grupo
        e = df.assign(_e=np.abs(df[col] - df.deg_pct)).groupby("deg_pct")["_e"].mean()
        ax.bar(niveis + (k - 1) * larg, e.values, larg, color=cor, label=rot, zorder=3)
    for nome, val, cor in [("Ridge — erro dentro da grade", erro_grade, AZUL)]:
        ax.axhline(val, color=cor, ls=":", lw=1.5, zorder=4)
        ax.text(97, val + .12, nome, fontsize=8, ha="right", color=cor)
    ax.set_xticks(niveis); ax.set_xlabel("Degradação real [%] — nenhum valor visto no treino")
    ax.set_ylabel("Erro absoluto médio [p.p.]")
    ax.set_title("Erro por nível fora da grade", loc="left")
    ax.yaxis.grid(True, zorder=0); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper center",
              bbox_to_anchor=(0.5, -0.20))
    fig.tight_layout(); fig.savefig(FIG / "fig12_erro_fora_da_grade.png", dpi=200,
                                    bbox_inches="tight")
    plt.close(fig); print("  -> fig12_erro_fora_da_grade.png")


if __name__ == "__main__":
    csvs = sorted(glob.glob(str(C.DADOS / "mfcc_offgrid" / "*.csv")))
    if not csvs:
        sys.exit("Gere primeiro dados/mfcc_offgrid/ (ver docstring)")
    df = predizer_todos(pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True))

    print(f"{len(df)} simulações | níveis: {sorted(df.deg_pct.unique())} "
          f"(nenhum na grade {GRADE.tolist()})\n")
    print(f"{'deg real':>9}{'Ridge':>10}{'erro':>8}{'PINN':>10}{'erro':>8}"
          f"{'só-assento':>13}{'erro':>8}")
    linhas = []
    for d_ in sorted(df.deg_pct.unique()):
        g = df[df.deg_pct == d_]
        r = dict(deg_real=d_,
                 ridge=g.ridge.mean(), erro_ridge=np.abs(g.ridge - d_).mean(),
                 pinn=g.pinn.mean(), erro_pinn=np.abs(g.pinn - d_).mean(),
                 so_assento=g.so_assento.mean(), erro_so_assento=np.abs(g.so_assento - d_).mean())
        linhas.append(r)
        print(f"{d_:>9}{r['ridge']:>10.2f}{r['erro_ridge']:>8.2f}{r['pinn']:>10.2f}"
              f"{r['erro_pinn']:>8.2f}{r['so_assento']:>13.2f}{r['erro_so_assento']:>8.2f}")
    tot = dict(deg_real="TOTAL",
               ridge=np.nan, erro_ridge=np.abs(df.ridge - df.deg_pct).mean(),
               pinn=np.nan, erro_pinn=np.abs(df.pinn - df.deg_pct).mean(),
               so_assento=np.nan, erro_so_assento=np.abs(df.so_assento - df.deg_pct).mean())
    print(f"{'TOTAL':>9}{'':>10}{tot['erro_ridge']:>8.2f}{'':>10}{tot['erro_pinn']:>8.2f}"
          f"{'':>13}{tot['erro_so_assento']:>8.2f}")
    print(f"\nEstágio 1 (só assento): {(df.pista_pred == df.pista_cn).mean()*100:.2f} % de acurácia")
    print(f"Valores distintos — Ridge: {df.ridge.nunique()} (contínuo) | "
          f"PINN: {sorted(df.pinn.unique())}")

    pd.DataFrame(linhas + [tot]).to_csv(MET / "teste_fora_da_grade.csv", index=False)
    print("\nGerando figuras...")
    fig_resposta(df)
    fig_erro(df, erro_grade=2.58)   # referência: erro do Ridge dentro da grade
