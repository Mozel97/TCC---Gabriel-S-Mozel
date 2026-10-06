"""
=============================================================================
CLASSES DE VIA DA ISO 8608 E PERFIS SIMULADOS (APENDICE D DO LATEX)
=============================================================================
Desenha, no formato da Figura C.2 da ISO 8608 ("Classification of roads,
classes A to H"), os limites das classes A a H em G_d(n) e, sobre eles, a
densidade espectral do perfil de entrada da roda dianteira esquerda (Ub[0])
de quatro simulacoes da campanha B, uma por classe de A a D, a 80 km/h e
saude de 100 % (a de classe C e a mesma da Figura 3 do texto).

Nada e simulado de novo: os perfis vem dos .npz gravados. A PSD e estimada
por Welch sobre o eixo espacial (dx = v dt) e e unilateral, em m^3, como a
G_d(n) da norma.

Observacao: o gerador perfilestrada.py, herdado do perfilestrada.m de
Fedatto (2019), usa amplitude sqrt(G dw) por harmonica, e nao sqrt(2 G dw);
a PSD gerada e a metade da nominal, e cada perfil cai no limite inferior da
classe. A figura mostra os perfis como foram gerados, sem correcao.

Uso:  python 5_figuras/Figura_ISO8608_Classes.py
Saida: 01-Documentacao/LaTeX/0-figuras/fig24_iso8608_classes.png
=============================================================================
"""
import locale
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import welch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C

locale.setlocale(locale.LC_NUMERIC, "pt_BR.utf8")
plt.rcParams["axes.formatter.use_locale"] = True

TINTA, CINZA, GRID = "#1f2328", "#59636e", "#e6e8eb"
plt.rcParams.update({
    "font.size": 9, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": TINTA,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": GRID, "grid.linewidth": 0.6,
})

N0, W = 0.1, 2.0                     # ISO 8608: n0 = 0,1 ciclo/m, w = 2
NMIN, NMAX = 0.01, 2.5               # banda de sintese dos perfis (DoE_Simulacoes)
CLASSES = "ABCDEFGH"
MEDIA = {c: 16e-6 * 4 ** k for k, c in enumerate(CLASSES)}       # G_d(n0) [m^3]
LIMITES = [2 * MEDIA[c] for c in CLASSES[:-1]]                   # fronteiras A/B ... G/H

SIMS = [("A", "sim_019_pistaA_vel080_deg100.npz", "#9ecae1"),
        ("B", "sim_055_pistaB_vel080_deg100.npz", "#4e93d8"),
        ("C", "sim_091_pistaC_vel080_deg100.npz", "#1c5ca8"),
        ("D", "sim_127_pistaD_vel080_deg100.npz", "#0b2f5c")]


def gd(n, gd_n0):
    return gd_n0 * (n / N0) ** (-W)


def psd_espacial(arquivo):
    d = np.load(C.DADOS / "resultados_fixedphase" / arquivo)
    perfil, dx = d["Ub"][0], float(d["vel"]) * float(d["dt"])
    n, G = welch(perfil - perfil.mean(), fs=1.0 / dx, nperseg=len(perfil) // 4)
    # fora das bordas da banda de sintese: abaixo de ~3 raias o Welch vaza e,
    # na raia que cruza 2,5 ciclo/m, metade da largura ja esta fora da banda
    banda = (n >= 3 * n[1]) & (n <= 0.96 * NMAX)
    return n[banda], G[banda]


def main():
    fig, ax = plt.subplots(figsize=(6.0, 4.6))
    n = np.logspace(-2, 1, 200)

    for lim in LIMITES:
        ax.loglog(n, gd(n, lim), color=TINTA, lw=1.1)
    for c in CLASSES:
        ax.loglog(n, gd(n, MEDIA[c]), color=CINZA, lw=0.6, ls="--")
        ax.text(5.0, gd(5.0, MEDIA[c]), c, ha="center", va="center", fontsize=9,
                fontweight="bold", color=TINTA,
                bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))

    for classe, arq, cor in SIMS:
        nn, G = psd_espacial(arq)
        ax.loglog(nn, G, color=cor, lw=1.3, label=f"simulação, classe {classe}")

    ax.set_xlim(1e-2, 1e1)
    ax.set_ylim(1e-9, 1e1)
    ax.set_xlabel("Frequência espacial $n$ (ciclo/m)")
    ax.set_ylabel("Densidade espectral do deslocamento $G_d(n)$ (m$^3$)")
    ax.grid(True, which="major")
    ax.legend(loc="lower left", frameon=True, framealpha=1, edgecolor=GRID, fontsize=8)

    destino = C.FIG_LATEX / "fig24_iso8608_classes.png"
    fig.savefig(destino, dpi=200, bbox_inches="tight")
    print(f"  -> {destino.name}")
    for classe, arq, _ in SIMS:
        nn, G = psd_espacial(arq)
        faixa = (nn > 0.05) & (nn < 2.0)
        r = np.median(G[faixa] / gd(nn[faixa], MEDIA[classe]))
        print(f"     classe {classe}: PSD simulada / média geométrica da classe = {r:.3f}")


if __name__ == "__main__":
    main()
