"""
=============================================================================
FIGURAS DA VERSAO LATEX (TEMPLATE UFRGS, 15 PAGINAS)
=============================================================================
Regera as sete figuras de 01-Documentacao/LaTeX/0-figuras
com os mesmos dados e as mesmas rotinas das figuras do relatorio, ajustando a
apresentacao ao corpo do texto:

  - sem titulo dentro da imagem: o titulo e a legenda do LaTeX;
  - virgula decimal e sinal de menos tipografico;
  - sem travessoes;
  - "saude" onde o valor e a saude s (as figuras antigas diziam "degradacao");
  - notacao da equacao de degradacao (s/100) no esquema do modelo.

Duas figuras foram redesenhadas porque o conteudo estava desatualizado:
  fig16_pipeline.png              a referencia aparecia com um LSTM no Estagio 1
                                  e com erros anteriores a correcao do
                                  simulador; agora mostra a cascata vigente;
  fig20_modelo_final_assento.png  so a matriz do Estagio 2, porque a do
                                  Estagio 1 ja esta na Tabela 2 do texto.

Nada e simulado de novo. Dados:
  fig11          Python/dados/mfcc_offgrid_vcont/*.csv, sistema final e PINN de
                 models/pinn_so_assento_mfcc_vcont (comparacao_so_assento.py mfcc_vcont)
  fig13, fig14   Python/dados/resultados_fixedphase/*.npz
  fig15          nenhum (esquema)
  fig20          03-QA/metricas/so_assento_mfcc_vcont.json
  fig23          03-QA/metricas/varredura_velocidade.csv

Uso:  python Figuras_LaTeX.py
=============================================================================
"""
import glob
import json
import locale
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.text import Text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DESTINO = C.FIG_LATEX
MET = C.METRICAS

import Figuras_Espectro_MFCC as fe      # noqa: E402  fig13 e fig14
import Figuras_Esquemas as fx           # noqa: E402  fig15 e auxiliares de desenho
import Teste_ForaDaGrade as tf          # noqa: E402  fig11

locale.setlocale(locale.LC_NUMERIC, "pt_BR.utf8")
plt.rcParams["axes.formatter.use_locale"] = True

ALVOS = {"fig11_resposta_fora_da_grade.png", "fig13_espectro_degradacao.png",
         "fig14_pipeline_mfcc.png", "fig15_modelo_20gl.png", "fig16_pipeline.png",
         "fig20_modelo_final_assento.png", "fig23_varredura_velocidade.png"}

TROCAS = {
    # fig11
    "Ridge — saída contínua": "(a) Ridge: saída contínua",
    "PINN — saída em classes": "(b) PINN: saída em classes",
    "PINN — saída contínua": "(c) PINN: saída contínua",
    "Degradação real [%] — fora da grade": "Integridade real [%]",
    "Degradação estimada [%]": "Integridade estimada [%]",
    # fig14
    "d) O que separa as classes": "d) Diferença em relação à saúde de 100 %",
    "Variação face ao nominal": "Diferença no coeficiente",
    # fig15
    "7 GL do veículo  +  13 GL do ocupante  =  20 graus de liberdade": "",
    "perfil da via — ISO 8608, classes A a D": "perfil da via (ISO 8608, classes A a D)",
    "$k_1 = d\\,k_{1,nom}$\n$c_1 = d\\,c_{1,nom}$\ncorpo degradado":
        "$k_1 = k_{1,\\mathrm{nom}}\\,s/100$\n$c_1 = c_{1,\\mathrm{nom}}\\,s/100$\n"
        "suspensão degradada",
    "13 GL\nmodelo biodinâmico\ndo ocupante":
        "13 GL: assento e\nocupante, com 12 massas\n(esquema simplificado)",
}

PAINEL = re.compile(r"^\(?[a-d]\)")


def ajusta_texto(s):
    """Travessao, virgula decimal e sinal de menos; dentro de $...$ usa {,}."""
    s = TROCAS.get(s, s)
    if "—" in s:
        s = s.replace(" — ", ": " if PAINEL.match(s) else ", ").replace("—", ", ")
    partes = s.split("$")
    for i, p in enumerate(partes):
        if i % 2 == 0:
            p = re.sub(r"(?<=\d)\.(?=\d)", ",", p)
            p = re.sub(r"(^|[\s(=])-(?=\d)", "\\1\u2212", p)
        else:
            p = re.sub(r"(?<=\d)\.(?=\d)", "{,}", p)
        partes[i] = p
    return "$".join(partes)


def ajuste_fig13(fig):
    # os rotulos dos dois modos se sobrepunham no painel (b)
    for t in fig.findobj(Text):
        if t.get_text() == "modo baixo":
            t.set_ha("right")
        elif t.get_text() == "modo alto":
            t.set_ha("left")


def ajuste_fig15(fig):
    # sem o titulo, a faixa superior do eixo ficaria em branco
    fig.axes[0].set_ylim(0, 0.85)


AJUSTES = {"fig13_espectro_degradacao.png": ajuste_fig13,
           "fig15_modelo_20gl.png": ajuste_fig15}

_salvar = Figure.savefig


def salvar_latex(self, fname, *a, **k):
    """Intercepta o savefig das rotinas originais: so grava as figuras do
    LaTeX, ja com os textos ajustados, na pasta do template."""
    nome = Path(str(fname)).name
    if nome not in ALVOS:
        return None
    if self._suptitle is not None:
        self._suptitle.set_text("")
    for t in self.findobj(Text):
        s = t.get_text()
        if s:
            novo = ajusta_texto(s)
            if novo != s:
                t.set_text(novo)
    AJUSTES.get(nome, lambda f: None)(self)
    k["bbox_inches"] = "tight"
    k.setdefault("dpi", 200)
    _salvar(self, DESTINO / nome, *a, **k)
    print("  ->", nome)
    return None


Figure.savefig = salvar_latex


# ============================================================ fig16
def fig_cascata():
    """Cascata vigente: Estagio 1 por regressao logistica sobre o assento,
    Estagio 2 por Ridge com a classe predita. Desde 09/11/2026 sem a nota da
    configuracao de referencia (assento e chassi), retirada do texto."""
    # ~6 pt na largura de 0,64 do texto; sem a nota da referência, o eixo x
    # termina na última caixa e a largura cai na mesma proporção (escala igual)
    fig, ax = plt.subplots(figsize=(5.4, 2.9))
    fx.limpa(ax); ax.set_xlim(-0.015, 0.815); ax.set_ylim(0, 1)
    y1, y2, h = 0.62, 0.12, 0.25
    canal = 0.50
    X = [0.00, 0.185, 0.420, 0.630]
    L = [0.140, 0.190, 0.165, 0.170]

    fx.caixa(ax, X[0], y2, L[0], y1 - y2 + h,
             "$a_8$\nassento\n\nveloci-\ndade $v$", fc="white", ec=fx.AGUA, lw=1.4, fs=8.5)
    linhas = [(y1, "20 MFCC do assento\n+ $v$ + $v^2$ = 22", "Regressão\nlogística",
               "classe de via\nA, B, C ou D"),
              (y2, "as mesmas 22\n+ classe = 26", "Ridge\n$\\alpha = 0{,}01$",
               "saúde\n50 a 100 %\ncontínua")]
    for y, ftxt, mtxt, saida in linhas:
        fx.caixa(ax, X[1], y, L[1], h, ftxt, fc=fx.CLARO, ec=fx.CINZA, fs=8.5)
        fx.caixa(ax, X[2], y, L[2], h, mtxt, fc="white", ec=fx.AZUL, lw=1.5, fs=8.8)
        fx.caixa(ax, X[3], y, L[3], h, saida, fc="#eef7f2", ec=fx.AGUA, lw=1.4, fs=8.5)
        for k in range(3):
            fx.seta(ax, (X[k] + L[k], y + h / 2), (X[k + 1], y + h / 2))
    ax.text(X[1], y1 + h + 0.035, "Estágio 1: classe de via", fontsize=8.5,
            color=fx.CINZA, fontweight="bold")
    ax.text(X[1], y2 - 0.075, "Estágio 2: saúde da suspensão", fontsize=8.5,
            color=fx.CINZA, fontweight="bold")

    xf = X[3] + L[3] / 2
    ax.plot([xf, xf], [y1, canal], color=fx.AGUA, lw=1.5, zorder=5)
    ax.plot([xf, X[1] + L[1] / 2], [canal, canal], color=fx.AGUA, lw=1.5, zorder=5)
    fx.seta(ax, (X[1] + L[1] / 2, canal), (X[1] + L[1] / 2, y2 + h), cor=fx.AGUA, lw=1.5)
    ax.text((xf + X[1] + L[1] / 2) / 2, canal + 0.025, "classe predita",
            fontsize=8.5, color=fx.AGUA, ha="center", fontweight="bold")
    fig.tight_layout()
    fig.savefig(DESTINO / "fig16_pipeline.png")
    plt.close(fig)


# ============================================================ fig20
def fig_matriz_estagio2():
    d = json.loads((MET / "so_assento_mfcc_vcont.json").read_text())
    cm = np.asarray(d["estagio2"]["Teste — pista predita (cascata)"]["cm"], dtype=float)
    niveis = [str(v) for v in d["niveis"]]
    pct = cm / cm.sum(axis=1, keepdims=True) * 100
    # tamanho escolhido para ~7 pt na largura de 0,40 do texto
    fig, ax = plt.subplots(figsize=(3.4, 3.0))
    ax.imshow(pct, cmap="Oranges", vmin=0, vmax=100)
    n = len(niveis)
    for i in range(n):
        for j in range(n):
            if cm[i, j]:
                ax.text(j, i, f"{int(cm[i, j])}", ha="center", va="center", fontsize=8.5,
                        color="white" if pct[i, j] > 55 else fx.TINTA,
                        fontweight="bold" if i == j else "normal")
    ax.set_xticks(range(n)); ax.set_xticklabels(niveis)
    ax.set_yticks(range(n)); ax.set_yticklabels(niveis)
    ax.set_xlabel("faixa estimada [%]"); ax.set_ylabel("saúde real [%]")
    ax.set_xticks(np.arange(-.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.4)
    ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(DESTINO / "fig20_modelo_final_assento.png")
    plt.close(fig)
    print(f"     matriz do Estágio 2: {int(cm.sum())} registros, "
          f"diagonal {int(np.trace(cm))}, linha de 100 %: {cm[-1].astype(int).tolist()}")


# ============================================================ fig23
def fig_varredura():
    d = pd.read_csv(MET / "varredura_velocidade.csv")
    laranja, azul = fx.LARANJA, fx.RAMPA[1]
    # tamanho escolhido para ~6 pt na largura de 0,52 do texto
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(5.2, 3.2), sharex=True,
                                 gridspec_kw={"height_ratios": [2.1, 1]})
    a1.semilogy(d.vel, d.grade, "o-", color=laranja, ms=3.5, lw=1.3,
                label="grade de seis velocidades")
    a1.semilogy(d.vel, d.cont, "o-", color=azul, ms=3.5, lw=1.3, label="velocidades contínuas")
    g = d[d.na_grade]
    a1.semilogy(g.vel, g.grade, "s", color=laranja, ms=8, mfc="none", mew=1.2)
    for ax in (a1, a2):
        for v in (20, 40, 60, 80, 100, 120):
            ax.axvline(v, color=fx.GRID, lw=1, zorder=0)
    a1.axhline(5, color=fx.CINZA, ls=":", lw=1)
    a1.text(121, 5, " 5 p.p.", fontsize=7, color=fx.CINZA, va="center")
    a1.set_ylabel("erro do Estágio 2 [p.p.]")
    a1.legend(fontsize=7.5, loc="upper right"); a1.grid(True, which="both", alpha=.4)
    a2.plot(d.vel, d.via_grade, "o-", color=laranja, ms=3, lw=1.3)
    a2.plot(d.vel, d.via_cont, "o-", color=azul, ms=3, lw=1.3)
    a2.set_ylim(-5, 108); a2.set_ylabel("acerto do\nEstágio 1 [%]")
    a2.set_xlabel("velocidade [km/h]"); a2.grid(True, alpha=.4)
    fig.tight_layout()
    fig.savefig(DESTINO / "fig23_varredura_velocidade.png")
    plt.close(fig)
    print(f"     média: grade {d.grade.mean():.2f} | contínuo {d.cont.mean():.2f} | "
          f"fora dos pontos da grade: {d[~d.na_grade].grade.mean():.2f} e "
          f"{d[~d.na_grade].cont.mean():.2f}")


# ============================================================ fig11
def fig_fora_da_grade():
    """Desde 09/11/2026 usa a campanha de velocidades contínuas e só o assento:
    o Ridge do sistema final e a PINN da comparação entre formulações (antes:
    modelos da grade fixa com dois acelerômetros, em dados/mfcc_offgrid)."""
    csvs = sorted(glob.glob(str(C.DADOS / "mfcc_offgrid_vcont" / "*.csv")))
    df = tf.predizer_vcont(pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True))
    erro = {m: np.abs(df[m] - df.deg_pct).mean() for m in ("ridge", "pinn", "pinn_cont")}
    print(f"     {len(df)} registros | Estágio 1 {(df.pista_pred == df.pista_cn).mean()*100:.1f} % | "
          f"erro Ridge {erro['ridge']:.3f}, PINN {erro['pinn']:.3f}, PINN contínua {erro['pinn_cont']:.3f} | valores distintos: "
          f"Ridge {df.ridge.nunique()}, PINN {df.pinn.nunique()}")
    tab = df.groupby("deg_pct")[["ridge", "pinn", "pinn_cont"]].mean()
    tab.loc["erro"] = [erro["ridge"], erro["pinn"], erro["pinn_cont"]]
    tab.to_csv(MET / "teste_fora_da_grade_vcont_ridge_pinn.csv")
    tf.fig_resposta(df)


if __name__ == "__main__":
    print("Figuras do LaTeX em", DESTINO)
    dados, sweep = fe.carregar(), fe.varredura()
    fe.fig_espectro(dados, sweep)
    fe.fig_pipeline(dados)
    fx.fig_modelo()
    fig_cascata()
    fig_matriz_estagio2()
    fig_varredura()
    fig_fora_da_grade()
