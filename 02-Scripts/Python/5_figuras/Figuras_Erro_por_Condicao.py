"""
=============================================================================
FIGURAS — ERRO DE CADA METODO POR VELOCIDADE, GRAU DE DEGRADACAO E VIA
=============================================================================
Le 03-QA/metricas/erro_por_condicao.csv (gerado por
Erro_por_Condicao.py) e desenha tres figuras, uma por eixo:

  fig_erro_por_velocidade.png   erro medio x velocidade
  fig_erro_por_degradacao.png   erro medio e erro com sinal x grau de saude
  fig_erro_por_via.png          erro medio x classe da via

Cada ponto e a media de todas as simulacoes naquela condicao (44 por
velocidade, 44 por grau, 121 por via). A linha tracejada cinza e o erro de
prever sempre a media do intervalo (75 %), a linha de base trivial.

Cores: paleta categorica de referencia, em ordem fixa; cada metodo tem tambem
um marcador proprio, para leitura em impressao monocromatica.

Uso:  python Figuras_Erro_por_Condicao.py
=============================================================================
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DADOS = C.METRICAS / "erro_por_condicao.csv"
FIGS = C.FIGURAS

METODOS = ["Só assento, grade (Tabela 10)", "Só assento, velocidade contínua",
           "Genérico (só assento)", "Ridge MFCC (chassi + assento)",
           "PINN MFCC (chassi + assento)", "Ridge estatístico", "LSTM PhysicsAux",
           "Ridge MFCC, velocidade contínua (chassi + assento)"]
CORES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
MARC = ["o", "s", "^", "D", "v", "P", "X", "*"]
GRADE_VEL = [20, 40, 60, 80, 100, 120]
TINTA, SEC, GRID = "#111111", "#52514e", "#dcdbd6"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": SEC, "axes.labelcolor": TINTA,
                     "xtick.color": SEC, "ytick.color": SEC,
                     "axes.spines.top": False, "axes.spines.right": False})


def base_trivial(t):
    """Erro de prever sempre 75 % — a media do intervalo de saude."""
    return (t.drop_duplicates("sid").saude_pct - 75).abs().mean()


def eixo_log(ax, vmin, vmax):
    ax.set_yscale("log")
    ticks = [t for t in (1, 2, 3, 5, 10, 20, 30, 50, 100) if vmin * 0.8 <= t <= vmax * 1.25]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_ylim(vmin * 0.8, vmax * 1.25)
    ax.grid(axis="y", color=GRID, lw=.6)


def series(ax, t, col, xs=None):
    for m, cor, mk in zip(METODOS, CORES, MARC):
        g = t[t.metodo == m].groupby(col).erro_pp.mean()
        x = g.index if xs is None else [xs[v] for v in g.index]
        ax.plot(x, g.values, color=cor, marker=mk, ms=5.5, lw=1.8, label=m,
                mec="white", mew=.8, zorder=3)


def legenda(fig, ax):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=8.2,
               bbox_to_anchor=(0.5, -0.01))


def fig_velocidade(t, ref):
    fig, ax = plt.subplots(figsize=(10, 4.9))
    for v in range(30, 121, 20):
        ax.axvspan(v - 4, v + 4, color="#f1f0ec", zorder=0, lw=0)
    series(ax, t, "vel_kmh")
    ax.axhline(ref, color=SEC, ls="--", lw=1)
    ax.text(121, ref * 1.06, "prever a média", fontsize=8, color=SEC, ha="right")
    g = t.groupby(["metodo", "vel_kmh"]).erro_pp.mean()
    eixo_log(ax, g.min(), max(g.max(), ref))
    ax.set_xticks(range(20, 121, 10))
    ax.set_xlabel("velocidade [km/h]   (faixas cinza: velocidades ausentes da grade de treino)")
    ax.set_ylabel("erro absoluto médio [p.p.], escala log")
    ax.set_title("Erro de cada método por velocidade — média de 4 vias × 11 graus", fontsize=10, loc="left")
    legenda(fig, ax)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(FIGS / "fig_erro_por_velocidade.png", dpi=170)
    plt.close(fig)


def fig_degradacao(t, ref):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.9))
    for s in range(55, 100, 10):
        for ax in (a1, a2):
            ax.axvspan(s - 2, s + 2, color="#f1f0ec", zorder=0, lw=0)
    series(a1, t, "saude_pct")
    triv = t.drop_duplicates("sid").groupby("saude_pct").saude_pct.first().sub(75).abs()
    # em 75 % o erro da linha de base e zero: fora da escala log, entao fica sem o ponto
    a1.plot(triv.index, triv.replace(0, np.nan).values, color=SEC, ls="--", lw=1, label="prever a média")
    g = t.groupby(["metodo", "saude_pct"]).erro_pp.mean()
    eixo_log(a1, max(g.min(), 0.5), max(g.max(), 25))
    a1.set_xlabel("saúde da suspensão [%]")
    a1.set_ylabel("erro absoluto médio [p.p.], escala log")
    a1.set_title("(a) erro absoluto", fontsize=10, loc="left")
    for m, cor, mk in zip(METODOS, CORES, MARC):
        b = t[t.metodo == m].groupby("saude_pct").erro_sinal_pp.mean()
        a2.plot(b.index, b.values, color=cor, marker=mk, ms=5.5, lw=1.8, mec="white", mew=.8)
    a2.axhline(0, color=TINTA, lw=.8)
    a2.set_xlabel("saúde da suspensão [%]")
    a2.set_ylabel("erro com sinal, predito − real [p.p.]")
    a2.set_title("(b) viés: positivo superestima a saúde", fontsize=10, loc="left")
    a2.grid(axis="y", color=GRID, lw=.6)
    lim = np.nanpercentile(np.abs(t.groupby(["metodo", "saude_pct"]).erro_sinal_pp.mean()), 97)
    a2.set_ylim(-lim * 1.15, lim * 1.15)
    for ax in (a1, a2):
        ax.set_xticks(range(50, 101, 5))
    legenda(fig, a1)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(FIGS / "fig_erro_por_degradacao.png", dpi=170)
    plt.close(fig)


def fig_via(t, ref):
    fig, ax = plt.subplots(figsize=(8.5, 4.9))
    xs = {v: i for i, v in enumerate("ABCD")}
    series(ax, t, "via", xs)
    ax.axhline(ref, color=SEC, ls="--", lw=1)
    ax.text(3.1, ref * 1.06, "prever a média", fontsize=8, color=SEC, ha="right")
    g = t.groupby(["metodo", "via"]).erro_pp.mean()
    eixo_log(ax, g.min(), max(g.max(), ref))
    ax.set_xticks(range(4))
    ax.set_xticklabels(["A\nmuito boa", "B\nboa", "C\nmédia", "D\nruim"])
    ax.set_xlim(-0.3, 3.3)
    ax.set_xlabel("classe da via, ISO 8608")
    ax.set_ylabel("erro absoluto médio [p.p.], escala log")
    ax.set_title("Erro de cada método por classe de via — média de 11 velocidades × 11 graus",
                 fontsize=10, loc="left")
    legenda(fig, ax)
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(FIGS / "fig_erro_por_via.png", dpi=170)
    plt.close(fig)


def resumo(t):
    linhas = []
    for m in METODOS:
        s = t[t.metodo == m]
        linhas.append(dict(
            metodo=m, erro_geral=s.erro_pp.mean(),
            vel_na_grade=s[s.vel_na_grade].erro_pp.mean(), vel_fora=s[~s.vel_na_grade].erro_pp.mean(),
            saude_na_grade=s[s.saude_na_grade].erro_pp.mean(), saude_fora=s[~s.saude_na_grade].erro_pp.mean(),
            erro_sem_20kmh=s[s.vel_kmh > 20].erro_pp.mean(),
            acerto_via=100 * (s.via_predita == s.via).mean(),
            vies=s.erro_sinal_pp.mean()))
    r = pd.DataFrame(linhas)
    r.to_csv(DADOS.with_name("erro_por_condicao_resumo.csv"), index=False, float_format="%.3f")
    return r


def main():
    t = pd.read_csv(DADOS)
    faltam = set(METODOS) - set(t.metodo)
    if faltam:
        raise SystemExit(f"metodos ausentes no CSV: {faltam}")
    ref = base_trivial(t)
    fig_velocidade(t, ref)
    fig_degradacao(t, ref)
    fig_via(t, ref)
    r = resumo(t)
    pd.set_option("display.width", 200)
    print(r.round(2).to_string(index=False))
    print(f"\nlinha de base (prever 75 %): {ref:.2f} p.p.")
    print("figuras em", FIGS)


if __name__ == "__main__":
    main()
