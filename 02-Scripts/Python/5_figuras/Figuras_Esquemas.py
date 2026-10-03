"""
=============================================================================
FIGURAS ESQUEMÁTICAS — TCC Gabriel S. Mozel
=============================================================================
Diagramas do modelo físico, do pipeline, das arquiteturas de rede e do
delineamento experimental. Geradas em PNG para uso simultâneo no LaTeX
(includegraphics) e na pré-visualização HTML.

    fig15_modelo_20gl.png        esquema do modelo de 20 GL
    fig16_pipeline.png           cascata de dois estágios, configurações A e B
    fig17_teoria_degradacao.png  efeito de d sobre wn, zeta e a resposta
    fig18_arquiteturas.png       célula LSTM e arquitetura da PINN
    fig19_delineamento.png       agrupamento de sementes no DoE

Uso:  python Figuras_Esquemas.py
=============================================================================
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
FIG = C.FIGURAS
FIG.mkdir(parents=True, exist_ok=True)

AZUL, LARANJA, AGUA = "#2a78d6", "#eb6834", "#1baf7a"
CINZA, GRID, TINTA = "#52514e", "#dcdbd6", "#0b0b0b"
RAMPA = ["#4e93d8", "#1c5ca8", "#0b2f5c"]
CLARO = "#eaf1f9"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": TINTA,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": GRID, "grid.linewidth": 0.6,
})


def caixa(ax, x, y, w, h, txt, fc="white", ec=CINZA, fs=8.5, lw=1.1, peso="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                fc=fc, ec=ec, lw=lw, zorder=3))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center",
            fontsize=fs, zorder=4, linespacing=1.45, fontweight=peso)


def seta(ax, p0, p1, cor=CINZA, lw=1.2, estilo="-|>"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=estilo, mutation_scale=11,
                                 color=cor, lw=lw, zorder=5,
                                 shrinkA=2, shrinkB=2))


def mola(ax, x, y0, y1, n=6, larg=0.012, cor=CINZA, lw=1.1):
    ys = np.linspace(y0, y1, 2 * n + 3)
    xs = [x, x] + [x + larg * (-1) ** i for i in range(2 * n)] + [x]
    ax.plot(xs[:len(ys)], ys, color=cor, lw=lw, zorder=3, solid_joinstyle="miter")


def amortecedor(ax, x, y0, y1, larg=0.014, cor=CINZA, lw=1.1):
    ym = (y0 + y1) / 2
    ax.plot([x, x], [y0, ym - 0.012], color=cor, lw=lw, zorder=3)
    ax.plot([x, x], [ym + 0.016, y1], color=cor, lw=lw, zorder=3)
    ax.add_patch(Rectangle((x - larg, ym - 0.012), 2 * larg, 0.028,
                           fc="white", ec=cor, lw=lw, zorder=3))
    ax.plot([x - larg * .8, x + larg * .8], [ym + 0.016, ym + 0.016], color=cor, lw=lw + .5, zorder=4)


def limpa(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


# =============================================================================
# Figura 15 — modelo de 20 GL
# =============================================================================
def fig_modelo():
    fig, ax = plt.subplots(figsize=(8.4, 5.0))
    limpa(ax); ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    solo, y_rod, y_ch = 0.085, 0.185, 0.345
    ax.plot([0.06, 0.70], [solo, solo], color=CINZA, lw=1.6, zorder=2)
    for x in np.arange(0.07, 0.70, 0.034):
        ax.plot([x, x - 0.016], [solo, solo - 0.030], color=GRID, lw=1.0, zorder=1)
    ax.text(0.38, solo - 0.060, "perfil da via — ISO 8608, classes A a D",
            ha="center", fontsize=8, color=CINZA, style="italic")

    # massa suspensa
    ax.add_patch(Rectangle((0.13, y_ch), 0.49, 0.065, fc=CLARO, ec=CINZA, lw=1.3, zorder=3))
    ax.text(0.375, y_ch + 0.032, "massa suspensa   $m_c = 2160$ kg",
            ha="center", va="center", fontsize=8.5, zorder=4)
    ax.text(0.125, y_ch + 0.032, "3 GL", ha="right", va="center",
            fontsize=7.5, color=CINZA)

    # rodas, pneus e suspensões
    for x, rot, mrod, deg in [(0.19, "traseira", "$m_2$", False),
                              (0.54, "dianteira", "$m_1$", True)]:
        ax.add_patch(Rectangle((x - 0.042, y_rod), 0.084, 0.046,
                               fc="#fdece4" if deg else "white",
                               ec=LARANJA if deg else CINZA, lw=1.4 if deg else 1.1, zorder=3))
        ax.text(x, y_rod + 0.023, mrod, ha="center", va="center", fontsize=8.5, zorder=4)
        mola(ax, x, solo, y_rod, n=5)
        ax.text(x - 0.030, (solo + y_rod) / 2, "$k_t$", fontsize=8, ha="right", color=CINZA)
        cor = LARANJA if deg else CINZA
        mola(ax, x - 0.020, y_rod + 0.046, y_ch, n=5, cor=cor, lw=1.3 if deg else 1.1)
        amortecedor(ax, x + 0.022, y_rod + 0.046, y_ch, cor=cor, lw=1.3 if deg else 1.1)
        ax.text(x + 0.050, y_rod + 0.023, rot, ha="left", va="center",
                fontsize=7.5, color=CINZA)
    ax.text(0.145, y_rod + 0.023, "4 GL", ha="right", va="center", fontsize=7.5, color=CINZA)

    ax.annotate("$k_1 = d\\,k_{1,nom}$\n$c_1 = d\\,c_{1,nom}$\ncorpo degradado",
                xy=(0.565, (y_rod + y_ch) / 2), xytext=(0.645, (y_rod + y_ch) / 2),
                fontsize=8, color=LARANJA, va="center", linespacing=1.6,
                fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=LARANJA, lw=.9))

    # assento e cadeia biodinâmica, compactos
    y = y_ch + 0.065
    mola(ax, 0.255, y, y + 0.048, n=3)
    amortecedor(ax, 0.300, y, y + 0.048)
    ax.text(0.222, y + 0.024, "$k_a, c_a$", fontsize=8, ha="right", color=CINZA)
    y += 0.048
    ax.add_patch(Rectangle((0.225, y), 0.105, 0.040, fc=CLARO, ec=AZUL, lw=1.4, zorder=3))
    ax.text(0.2775, y + 0.020, "assento  $m_a$", ha="center", va="center",
            fontsize=7.5, zorder=4)
    y_a8 = y + 0.020
    y += 0.040

    for nome in ["pelve", "abdômen", "tórax", "pescoço", "cabeça  $m_{20}$"]:
        mola(ax, 0.258, y, y + 0.026, n=3)
        amortecedor(ax, 0.298, y, y + 0.026)
        y += 0.026
        ax.add_patch(Rectangle((0.225, y), 0.105, 0.034, fc="white", ec=CINZA, lw=1.0, zorder=3))
        ax.text(0.2775, y + 0.017, nome, ha="center", va="center", fontsize=7, zorder=4)
        y += 0.034
    ax.text(0.345, (y_ch + 0.10 + y) / 2, "13 GL\nmodelo biodinâmico\ndo ocupante",
            ha="left", va="center", fontsize=7.5, color=CINZA, linespacing=1.4)

    # pontos de medição
    ax.add_patch(Circle((0.585, y_ch + 0.065), 0.013, fc=AZUL, ec="white", lw=1.4, zorder=6))
    ax.text(0.605, y_ch + 0.085, "$a_1$  chassi", fontsize=8.5, va="center",
            color=AZUL, fontweight="bold", zorder=6)
    ax.add_patch(Circle((0.335, y_a8), 0.013, fc=AZUL, ec="white", lw=1.4, zorder=6))
    ax.text(0.355, y_a8 - 0.026, "$a_8$  assento", fontsize=8.5, va="center",
            color=AZUL, fontweight="bold", zorder=6)

    ax.text(0.70, 0.80, "Sinais medidos", fontsize=9, color=AZUL, fontweight="bold")
    ax.text(0.70, 0.755, "somente $a_1$, $a_8$ e a velocidade\nalimentam os modelos",
            fontsize=8, color=CINZA, va="top", linespacing=1.5)
    ax.text(0.70, 0.655, "A aceleração da cabeça ($m_{20}$)\nexiste no modelo, mas não é\n"
                         "mensurável em campo",
            fontsize=7.5, color=LARANJA, va="top", linespacing=1.5)

    ax.text(0.06, 0.955, "7 GL do veículo  +  13 GL do ocupante  =  20 graus de liberdade",
            fontsize=9.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG / "fig15_modelo_20gl.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("  -> fig15_modelo_20gl.png")


# =============================================================================
# Figura 16 — pipeline em cascata
# =============================================================================
def fig_pipeline():
    fig, eixos = plt.subplots(2, 1, figsize=(9.2, 7.0))

    def desenha(ax, titulo, sensores, f1, m1, f2, m2, cor, nota):
        limpa(ax); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.text(0.0, 0.97, titulo, fontsize=10.5, fontweight="bold", color=cor, va="top")
        ax.text(0.0, 0.885, nota, fontsize=8.2, color=CINZA, va="top")

        y1, y2, h = 0.545, 0.075, 0.235       # linhas dos dois estágios
        canal = 0.435                          # canal livre para a realimentação
        X = [0.00, 0.225, 0.455, 0.690]        # colunas
        L = [0.165, 0.185, 0.175, 0.170]

        caixa(ax, X[0], y2, L[0], y1 - y2 + h, sensores, fc="white", ec=cor, lw=1.4, fs=8.2)
        for y, ftxt, mtxt, saida in [
                (y1, f1, m1, "classe da via\nA · B · C · D"),
                (y2, f2, m2, "degradação\n50 – 100 %\ncontínua")]:
            caixa(ax, X[1], y, L[1], h, ftxt, fc=CLARO, ec=CINZA, fs=8)
            caixa(ax, X[2], y, L[2], h, mtxt, fc="white", ec=AZUL, lw=1.5, fs=8.5)
            caixa(ax, X[3], y, L[3], h, saida, fc="#eef7f2", ec=AGUA, lw=1.4, fs=8)
            for k in range(3):
                seta(ax, (X[k] + L[k], y + h / 2), (X[k + 1], y + h / 2))

        ax.text(X[1], y1 + h + 0.022, "ESTÁGIO 1 — classe da via", fontsize=8,
                color=CINZA, fontweight="bold")
        ax.text(X[1], y2 - 0.048, "ESTÁGIO 2 — degradação", fontsize=8,
                color=CINZA, fontweight="bold")

        # realimentação: a classe PREDITA desce pelo canal livre e entra no Estágio 2
        xf = X[3] + L[3] / 2
        ax.plot([xf, xf], [y1, canal], color=AGUA, lw=1.5, zorder=5)
        ax.plot([xf, X[1] + L[1] / 2], [canal, canal], color=AGUA, lw=1.5, zorder=5)
        seta(ax, (X[1] + L[1] / 2, canal), (X[1] + L[1] / 2, y2 + h), cor=AGUA, lw=1.5)
        ax.text((xf + X[1]) / 2, canal + 0.028, "classe PREDITA, nunca a real",
                fontsize=8, color=AGUA, ha="center", fontweight="bold")

    desenha(eixos[0], "Configuração A — chassi e assento",
            "$a_1$   chassi\n$a_8$   assento\n\nvelocidade",
            "6 descritores de\njanela de 1 s,\nem sequência", "LSTM\n2 × 32",
            "40 MFCC\n+ $V$ + $V^2$\n+ classe  =  46", "Ridge\n$\\alpha = 0{,}01$",
            AZUL, "dois acelerômetros · erro de 2,58 p.p. no Estágio 2")
    desenha(eixos[1], "Configuração B — somente o assento",
            "$a_8$   assento\n\nvelocidade",
            "20 MFCC do assento\n+ $V$ + $V^2$  =  22", "Regressão\nlogística",
            "as mesmas 22\n+ classe  =  26", "Ridge\n$\\alpha = 0{,}01$",
            AGUA, "um acelerômetro, nenhum sensor instalado · erro de 4,06 p.p.")

    fig.suptitle("Cascata de dois estágios: a classe da via é predita, nunca informada",
                 x=0.008, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(FIG / "fig16_pipeline.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("  -> fig16_pipeline.png")


# =============================================================================
# Figura 17 — efeito teórico da degradação
# =============================================================================
def fig_teoria():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.6, 3.4))
    d = np.linspace(0.5, 1.0, 200)

    a1.plot(d * 100, np.sqrt(d), color=AZUL, lw=2.2, zorder=4,
            label="$\\omega_n/\\omega_{n,nom} = \\sqrt{d}$")
    a1.plot(d * 100, np.sqrt(d), color=LARANJA, lw=2.2, ls=(0, (5, 3)), zorder=5,
            label="$\\zeta/\\zeta_{nom} = \\sqrt{d}$")
    a1.plot(d * 100, d, color=CINZA, lw=1.2, ls=":", zorder=3,
            label="$k_1/k_{1,nom} = d$  (imposto)")
    a1.set_xlim(50, 100); a1.set_ylim(0.45, 1.04)
    a1.set_xlabel("Saúde da suspensão  $d$  [%]")
    a1.set_ylabel("Razão face ao nominal")
    a1.set_title("a) Equações (6) e (7)", loc="left")
    a1.grid(True, zorder=0); a1.set_axisbelow(True)
    a1.legend(frameon=False, fontsize=8, loc="lower right")
    a1.annotate("ambos escalam com $\\sqrt{d}$:\no efeito é espectral",
                xy=(70, np.sqrt(0.70)), xytext=(56, 0.99), fontsize=8, color=CINZA,
                va="top", arrowprops=dict(arrowstyle="->", color=CINZA, lw=.9),
                linespacing=1.5)

    # resposta em frequência de um oscilador equivalente
    f = np.linspace(0.2, 6, 800)
    wn0, z0 = 2 * np.pi * 1.8, 0.30
    for dd, cor in zip([1.0, 0.7, 0.5], RAMPA):
        wn, z = wn0 * np.sqrt(dd), z0 * np.sqrt(dd)
        w = 2 * np.pi * f
        r = w / wn
        H = (1 + (2 * z * r) ** 2) ** .5 / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2) ** .5
        a2.plot(f, H, color=cor, lw=1.9, zorder=3, label=f"$d$ = {dd:.1f}")
        i = H.argmax(); a2.plot([f[i]], [H[i]], "o", color=cor, ms=5, zorder=5)
    a2.set_xlim(0.2, 6); a2.set_ylim(0, 3.15); a2.set_xlabel("Frequência [Hz]")
    a2.set_ylabel("Transmissibilidade  $|H|$")
    a2.set_title("b) Consequência sobre a resposta", loc="left")
    a2.grid(True, zorder=0); a2.set_axisbelow(True)
    a2.legend(frameon=False, fontsize=8, title="saúde", title_fontsize=8)
    a2.annotate("", xy=(1.22, 2.82), xytext=(1.72, 2.82),
                arrowprops=dict(arrowstyle="-|>", color=CINZA, lw=1.3))
    a2.text(1.47, 2.90, "o pico desloca", fontsize=8, color=CINZA, ha="center",
            fontweight="bold")

    fig.suptitle("Por que a degradação é um efeito espectral e não de amplitude",
                 x=0.008, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig17_teoria_degradacao.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("  -> fig17_teoria_degradacao.png")


# =============================================================================
# Figura 18 — arquiteturas das redes
# =============================================================================
def fig_arquiteturas():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.4, 4.2))
    for ax in (a1, a2):
        limpa(ax); ax.set_xlim(0, 1); ax.set_ylim(0, 1)

    # ---- (a) célula LSTM -----------------------------------------------------
    a1.text(0.0, 0.97, "a) Célula LSTM — Estágio 1 da configuração A",
            fontsize=9.5, fontweight="bold", va="top")
    a1.text(0.0, 0.90, "as portas decidem o que reter da sequência de janelas",
            fontsize=8, color=CINZA, va="top")

    a1.add_patch(FancyBboxPatch((0.10, 0.19), 0.80, 0.58,
                                boxstyle="round,pad=0.012,rounding_size=0.03",
                                fc="#f7f9fc", ec=CINZA, lw=1.2, zorder=2))
    for x, nome, sig, cor in [(0.22, "esquecer", "$f_t$", LARANJA),
                              (0.41, "entrada", "$i_t$", AZUL),
                              (0.60, "candidato", "$\\tilde{C}_t$", AZUL),
                              (0.79, "saída", "$o_t$", AGUA)]:
        caixa(a1, x - 0.075, 0.30, 0.15, 0.15, f"{nome}\n{sig}", fc="white",
              ec=cor, lw=1.3, fs=8)
        seta(a1, (x, 0.45), (x, 0.545), cor=cor, lw=1.1)

    a1.plot([0.16, 0.86], [0.615, 0.615], color=CINZA, lw=2.0, zorder=4)
    a1.text(0.51, 0.655, "estado da célula   $C_t = f_t \\odot C_{t-1} + i_t \\odot \\tilde{C}_t$",
            fontsize=8.5, ha="center", zorder=5)
    for x, sim in [(0.22, "×"), (0.505, "+")]:
        a1.add_patch(Circle((x, 0.615), 0.026, fc="white", ec=CINZA, lw=1.2, zorder=5))
        a1.text(x, 0.615, sim, ha="center", va="center", fontsize=10, zorder=6)

    seta(a1, (0.03, 0.615), (0.16, 0.615)); a1.text(0.03, 0.655, "$C_{t-1}$", fontsize=8.5)
    seta(a1, (0.86, 0.615), (0.97, 0.615)); a1.text(0.90, 0.655, "$C_t$", fontsize=8.5)
    seta(a1, (0.03, 0.25), (0.10, 0.25)); a1.text(0.005, 0.19, "$h_{t-1}$", fontsize=8.5)
    seta(a1, (0.90, 0.25), (0.97, 0.25)); a1.text(0.90, 0.19, "$h_t$", fontsize=8.5)
    seta(a1, (0.50, 0.06), (0.50, 0.19))
    a1.text(0.50, 0.02, "$x_t$ — 6 descritores da janela $t$", fontsize=8,
            ha="center", color=CINZA)

    # ---- (b) PINN ------------------------------------------------------------
    a2.text(0.0, 0.97, "b) PINN — perdas auxiliares informadas pela física",
            fontsize=9.5, fontweight="bold", va="top")
    a2.text(0.0, 0.90, "duas cabeças de saída sobre um mesmo vetor latente",
            fontsize=8, color=CINZA, va="top")

    caixa(a2, 0.00, 0.45, 0.125, 0.18, "46\natributos", fc="white", ec=CINZA, fs=7.8)
    caixa(a2, 0.165, 0.41, 0.165, 0.26, "codificador\n\nLinear + ReLU\n+ Dropout\n(2 camadas)",
          fc=CLARO, ec=CINZA, fs=7.5)
    caixa(a2, 0.370, 0.46, 0.105, 0.16, "vetor\nlatente", fc="white", ec=AZUL, lw=1.4, fs=7.8)
    caixa(a2, 0.545, 0.66, 0.165, 0.17, "cabeça de\nclassificação\n6 classes",
          fc="white", ec=AZUL, lw=1.3, fs=7.5)
    caixa(a2, 0.545, 0.245, 0.165, 0.17, "cabeça física\nprediz $\\sqrt{d}$",
          fc="white", ec=LARANJA, lw=1.3, fs=7.5)

    seta(a2, (0.125, 0.54), (0.165, 0.54))
    seta(a2, (0.330, 0.54), (0.370, 0.54))
    seta(a2, (0.475, 0.56), (0.545, 0.72))
    seta(a2, (0.475, 0.52), (0.545, 0.35), cor=LARANJA)

    # perdas, à direita de cada cabeça, sem sobrepor as caixas
    seta(a2, (0.710, 0.745), (0.760, 0.745), cor=AZUL, lw=1.0)
    a2.text(0.775, 0.795, "$\\mathcal{L}_{CE}$", fontsize=9, color=AZUL, va="center")
    a2.text(0.775, 0.700, "$\\mathcal{L}_{ord}$", fontsize=9, color=AZUL, va="center")
    a2.text(0.855, 0.795, "entropia cruzada", fontsize=7.5, color=AZUL, va="center")
    a2.text(0.855, 0.700, "penalidade\nordinal, Eq. (17)", fontsize=7.5, color=AZUL,
            va="center", linespacing=1.4)
    seta(a2, (0.710, 0.330), (0.760, 0.330), cor=LARANJA, lw=1.0)
    a2.text(0.775, 0.330, "$\\mathcal{L}_{fis}$", fontsize=9, color=LARANJA, va="center")
    a2.text(0.855, 0.330, "resíduo físico", fontsize=7.5, color=LARANJA, va="center")

    a2.text(0.0, 0.11, "$\\mathcal{L} = \\mathcal{L}_{CE} + \\lambda_{ord}\\,"
                       "\\mathcal{L}_{ord} + \\lambda_{fis}\\,\\mathcal{L}_{fis}$",
            fontsize=10, va="center")
    a2.text(0.0, 0.028, "a penalidade ordinal é normalizada por $(K-1)$;\n"
                        "sem isso passa a dominar a entropia cruzada",
            fontsize=7.5, color=CINZA, va="center", linespacing=1.5)

    fig.tight_layout()
    fig.savefig(FIG / "fig18_arquiteturas.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("  -> fig18_arquiteturas.png")


# =============================================================================
# Figura 19 — delineamento experimental
# =============================================================================
def fig_delineamento():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.8, 3.6))
    degs = [100, 90, 80, 70, 60, 50]
    rng = np.random.default_rng(7)
    cmap = plt.get_cmap("Blues")

    for ax, g, titulo, veredito, cor_v in [
            (a1, 1, "a) Uma via sorteada por simulação  ($g = 1$)",
             "a degradação fica confundida com a via", LARANJA),
            (a2, 6, "b) Via fixa dentro do grupo  ($g = 6$)",
             "comparação pareada: só a degradação varia", AGUA)]:
        limpa(ax); ax.set_xlim(-0.6, 6.4); ax.set_ylim(-1.5, 3.4)
        for j in range(3):                       # três grupos (classe, velocidade)
            for i, dg in enumerate(degs):
                semente = (j * 6 + i) if g == 1 else j
                ax.add_patch(Rectangle((i, 2 - j), .86, .86,
                                       fc=cmap(0.25 + 0.11 * (semente % 6)),
                                       ec="white", lw=1.4, zorder=3))
                ax.text(i + .43, 2.43 - j, f"{semente + 1}", ha="center", va="center",
                        fontsize=7.5, color="white", fontweight="bold", zorder=4)
        for i, dg in enumerate(degs):
            ax.text(i + .43, 3.02, f"{dg}", ha="center", fontsize=7.5, color=CINZA)
        ax.text(-0.12, 3.02, "$d$ =", ha="right", fontsize=7.5, color=CINZA)
        for j in range(3):
            ax.text(-0.12, 2.43 - j, f"grupo {j+1}", ha="right", va="center",
                    fontsize=7.5, color=CINZA)
        ax.set_title(titulo, loc="left", fontsize=9.5)
        ax.text(0, -0.55, "número na célula = realização da via", fontsize=7.5, color=CINZA)
        ax.text(0, -1.15, veredito, fontsize=8.5, color=cor_v, fontweight="bold")

    fig.suptitle("Delineamento: o agrupamento de sementes, Equação (15)",
                 x=0.008, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig19_delineamento.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("  -> fig19_delineamento.png")


if __name__ == "__main__":
    fig_modelo(); fig_pipeline(); fig_teoria(); fig_arquiteturas(); fig_delineamento()
