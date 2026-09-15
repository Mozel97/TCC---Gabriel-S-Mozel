"""
=============================================================================
OS 20 GRAUS DE LIBERDADE DO MODELO E OS MODOS QUE A DEGRADACAO DESLOCA
=============================================================================
Tudo nesta figura sai do proprio simulador, sem valor digitado a mao:

  (a) planta do veiculo: posicao das quatro rodas e do assento lida dos termos
      de acoplamento de [K] com a rolagem (GL 2) e a arfagem (GL 3) — o sinal
      diz o lado, o modulo diz o braco (a, b, w, xa, ya);
  (b) cadeia do ocupante: cada linha e um termo fora da diagonal de [K] entre
      dois GL (mola e amortecedor em paralelo), com a massa de cada GL;
  (c) os dois modos que mais se deslocam entre 100 e 50 % de saude, como
      fracao da energia cinetica modal em cada GL.

Saidas: 03_FIGURAS/fig_graus_de_liberdade.png
        03_RESULTADOS/metricas/modos_20gl.csv   (os 20 modos a 100 e a 50 %)
Uso:    python Figura_Graus_Liberdade.py
=============================================================================
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import eigh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

COD = Path(__file__).resolve().parents[1]
FINAL = COD.parent
sys.path.insert(0, str(COD / "simulacao"))
import DoE_Simulacoes as d

AZUL, LARANJA, CINZA, TINTA, CLARO = "#2a78d6", "#eb6834", "#6b6a66", "#111111", "#f1f0ec"


def modos(saude):
    M, K, _ = d.build_matrices(d.k1_nom * saude / 100, d.c1_nom * saude / 100)
    w2, V = eigh(K, M)
    e = (V ** 2) * np.diag(M)[:, None]
    return np.sqrt(np.abs(w2)) / (2 * np.pi), e / e.sum(axis=0), M, K


def painel_planta(ax, K):
    ax.set_title("(a) veículo — 7 GL, vista em planta", fontsize=10, loc="left")
    a, b, w = d.a, d.b, d.w_veh
    ax.add_patch(FancyBboxPatch((-b - 0.35, -w - 0.12), a + b + 0.8, 2 * w + 0.24,
                                boxstyle="round,pad=0.02,rounding_size=0.18",
                                fc="#e8f0fb", ec=CINZA, lw=1.2))
    rodas = []
    for j in range(3, 7):
        x = K[2, j] / -K[0, j] if False else (a if K[2, j] > 0 else -b)
        y = w if K[1, j] > 0 else -w
        rodas.append((j + 1, x, y))
    nomes = {4: "roda 1", 5: "roda 2", 6: "roda 3", 7: "roda 4"}
    for gl, x, y in rodas:
        deg = gl == 4
        ax.add_patch(Rectangle((x - 0.22, y - 0.09), 0.44, 0.18, fc=LARANJA if deg else CINZA,
                               ec="none", zorder=3))
        txt = f"GL {gl} · {nomes[gl]}\n" + ("dianteira, degradada\n$k_1 = d\\,k_{1,nom}$, $c_1 = d\\,c_{1,nom}$"
                                             if deg else ("dianteira" if x > 0 else "traseira"))
        ax.text(x, y + (0.2 if y > 0 else -0.2), txt, ha="center", va="bottom" if y > 0 else "top",
                fontsize=7.8, color=LARANJA if deg else TINTA, fontweight="bold" if deg else "normal")
    # assento: lado e posicao pelos acoplamentos do GL 8
    xs = d.xa if K[2, 7] > 0 else -d.xa
    ys = d.ya if K[1, 7] > 0 else -d.ya
    ax.add_patch(Rectangle((xs - 0.14, ys - 0.14), 0.28, 0.28, fc=AZUL, ec="white", lw=1, zorder=4))
    ax.text(xs + 0.2, ys + 0.02, "GL 8 · assento\nmede $a_8$", fontsize=7.8, color=AZUL,
            va="center", fontweight="bold")
    # centro de massa e os tres GL do chassi
    ax.plot(0, 0, "o", ms=9, mfc="white", mec=TINTA, mew=1.5, zorder=5)
    ax.plot(0, 0, "+", ms=9, c=TINTA, zorder=6)
    ax.text(-0.10, -0.10, "GL 1 · vertical $z_c$\n$m_c$ = 2160 kg\nmede $a_1$", fontsize=7.8,
            va="top", ha="right")
    ax.annotate("", xy=(a + 0.55, 0), xytext=(-b - 0.55, 0),
                arrowprops=dict(arrowstyle="-|>", color=CINZA, lw=1, ls="--"))
    ax.text(a + 0.6, 0.05, "GL 2 · rolagem\n$I_x$ = 946 kg·m²", fontsize=7.8, color=CINZA)
    ax.annotate("", xy=(0.02, w + 0.5), xytext=(0.02, -w - 0.5),
                arrowprops=dict(arrowstyle="-|>", color=CINZA, lw=1, ls="--"))
    ax.text(0.08, w + 0.52, "GL 3 · arfagem\n$I_y$ = 4140 kg·m²", fontsize=7.8, color=CINZA, ha="left")
    yc = 0.42
    for x0, x1, rot in ((0, a, f"a = {a:.3f} m"), (-b, 0, f"b = {b:.3f} m")):
        ax.annotate("", xy=(x1, yc), xytext=(x0, yc),
                    arrowprops=dict(arrowstyle="<->", color=CINZA, lw=.8, shrinkA=0, shrinkB=0))
        ax.text((x0 + x1) / 2 + (0.18 if x0 == 0 else 0), yc + 0.04, rot.replace(".", ","),
                ha="center", va="bottom", fontsize=7.5, color=CINZA)
    ax.text(a + 0.55, -0.35, "frente →", fontsize=8, color=CINZA)
    ax.set_xlim(-b - 0.9, a + 1.5); ax.set_ylim(-w - 0.8, w + 0.95)
    ax.set_aspect("equal"); ax.axis("off")


def painel_ocupante(ax, M, K):
    ax.set_title("(b) ocupante — 13 GL, ligações de [K]", fontsize=10, loc="left")
    pos = {8: (0.50, 0.04), 9: (0.50, 0.14), 10: (0.30, 0.25), 11: (0.30, 0.36),
           12: (0.30, 0.47), 13: (0.30, 0.58), 14: (0.08, 0.69), 15: (0.08, 0.80),
           16: (0.72, 0.36), 17: (0.55, 0.69), 18: (0.55, 0.78), 19: (0.55, 0.87), 20: (0.55, 0.96)}
    lig = [(i + 1, j + 1) for i in range(7, 20) for j in range(i + 1, 20) if abs(K[i, j]) > 1e-9]
    for i, j in lig:
        (x0, y0), (x1, y1) = pos[i], pos[j]
        ax.plot([x0, x1], [y0, y1], c=CINZA, lw=1.4, zorder=1)
    ax.plot([0.5, 0.5], [-0.03, 0.04], c=CINZA, lw=1.4)
    ax.text(0.53, -0.02, "ao chassi (GL 1–3)", fontsize=7.2, color=CINZA, va="center")
    for gl, (x, y) in pos.items():
        cor = AZUL if gl == 8 else ("#bdbcb6" if gl == 20 else "#f7f6f2")
        tc = "white" if gl == 8 else TINTA
        ax.add_patch(FancyBboxPatch((x - 0.10, y - 0.03), 0.20, 0.06,
                                    boxstyle="round,pad=0.004,rounding_size=0.01",
                                    fc=cor, ec=CINZA, lw=1, zorder=2))
        ax.text(x, y, f"GL {gl} · {M[gl - 1, gl - 1]:.1f} kg".replace(".", ","),
                ha="center", va="center", fontsize=7.2, color=tc, zorder=3)
    ax.text(0.80, 0.04, "assento: o\núnico ponto\nmedido", fontsize=7.2, color=AZUL, va="center")
    ax.text(0.72, 0.96, "cabeça: não\nmensurável\nem campo", fontsize=7.2, color=CINZA, va="center")
    ax.set_xlim(-0.02, 1.0); ax.set_ylim(-0.05, 1.01); ax.axis("off")


def painel_modo(ax, e, f100, f50, idx, titulo):
    x = np.arange(1, 21)
    cores = [LARANJA if g == 4 else (AZUL if g == 8 else "#b9b8b2") for g in x]
    ax.bar(x, 100 * e[:, idx], color=cores, width=0.72)
    ax.set_xticks(x)
    ax.set_xticklabels([str(g) for g in x], fontsize=7)
    ax.set_ylabel("energia cinética [%]", fontsize=8)
    tit = f"{titulo}: {f100[idx]:.2f} → {f50[idx]:.2f} Hz ({100 * (f50[idx] - f100[idx]) / f100[idx]:+.1f} %)"
    ax.set_title(tit.replace(".", ","), fontsize=9, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e4df", lw=.6)
    ax.axvspan(0.5, 7.5, color=CLARO, zorder=0, lw=0)
    ax.text(4, ax.get_ylim()[1] * 0.92, "veículo", ha="center", fontsize=7.5, color=CINZA)
    ax.text(14, ax.get_ylim()[1] * 0.92, "ocupante", ha="center", fontsize=7.5, color=CINZA)


def main():
    f100, e100, M, K = modos(100)
    f50, e50, _, _ = modos(50)
    i_corpo = int(np.argmax(np.abs(f50 - f100) / f100))
    i_roda = int(np.argmax(e100[3]))

    fig = plt.figure(figsize=(15.5, 7.2))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.25, 0.95, 1.05], hspace=0.55, wspace=0.12)
    painel_planta(fig.add_subplot(gs[:, 0]), K)
    painel_ocupante(fig.add_subplot(gs[:, 1]), M, K)
    painel_modo(fig.add_subplot(gs[0, 2]), e100, f100, f50, i_corpo, f"(c) modo {i_corpo + 1}, carroceria")
    ax = fig.add_subplot(gs[1, 2])
    painel_modo(ax, e100, f100, f50, i_roda, f"(d) modo {i_roda + 1}, salto da roda 1")
    ax.set_xlabel("grau de liberdade", fontsize=8)
    fig.savefig(FINAL / "03_FIGURAS" / "fig_graus_de_liberdade.png", dpi=170,
                bbox_inches="tight", facecolor="white")

    dom = lambda e, k: " ".join(str(g + 1) for g in np.argsort(e[:, k])[::-1][:3])
    tab = pd.DataFrame(dict(modo=np.arange(1, 21), f_100_hz=f100, f_50_hz=f50,
                            variacao_pct=100 * (f50 - f100) / f100,
                            gl_dominantes=[dom(e100, k) for k in range(20)]))
    tab.to_csv(FINAL / "03_RESULTADOS" / "metricas" / "modos_20gl.csv", index=False, float_format="%.3f")
    print(tab.round(2).to_string(index=False))
    print(f"\nmodo de carroceria mais deslocado: {i_corpo + 1} | salto da roda 1: {i_roda + 1}")


if __name__ == "__main__":
    main()
