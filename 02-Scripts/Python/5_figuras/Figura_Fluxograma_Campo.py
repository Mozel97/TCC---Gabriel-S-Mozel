"""
=============================================================================
FLUXOGRAMA — DO TREINAMENTO A OPERACAO EM CAMPO
=============================================================================
Desenha a cadeia proposta em duas colunas: a etapa de treinamento, executada
uma vez em laboratorio, e a operacao em campo, executada a cada trajeto com um
telefone fixo no assento. Os criterios de validade do trecho, o limiar de
confianca e as faixas de diagnostico da coluna de campo sao PROPOSTAS de
implementacao, nao resultados validados — ver Secao 6.2.3 do relatorio.

Saida: 03-QA/figuras/fig_fluxograma_pipeline_campo.png
Uso:   python Figura_Fluxograma_Campo.py
=============================================================================
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DESTINO = C.FIGURAS / "fig_fluxograma_pipeline_campo.png"

AZUL, AZUL_F = "#2a78d6", "#e8f0fb"
LARANJA, LARANJA_F = "#eb6834", "#fdeee6"
CINZA, CINZA_F, TINTA = "#6b6a66", "#f1f0ec", "#111111"


def caixa(ax, x, y, w, h, texto, fc, ec, fs=8.6, peso="normal"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.004,rounding_size=0.012",
                                fc=fc, ec=ec, lw=1.3, zorder=2))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, color=TINTA,
            fontweight=peso, zorder=3, linespacing=1.35)


def losango(ax, x, y, w, h, texto, fs=8.2):
    ax.add_patch(Polygon([(x - w / 2, y), (x, y + h / 2), (x + w / 2, y), (x, y - h / 2)],
                         closed=True, fc="white", ec=CINZA, lw=1.3, zorder=2))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, color=TINTA,
            zorder=3, linespacing=1.3)


def seta(ax, xy0, xy1, cor=CINZA, texto=None, ls="-", lado="right", conn="arc3"):
    ax.annotate("", xy=xy1, xytext=xy0, zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=cor, lw=1.3, ls=ls,
                                shrinkA=0, shrinkB=0, connectionstyle=conn))
    if texto:
        xm, ym = (xy0[0] + xy1[0]) / 2, (xy0[1] + xy1[1]) / 2
        ax.text(xm + (0.008 if lado == "right" else -0.008), ym, texto, fontsize=7.8,
                color=cor, ha="left" if lado == "right" else "right", va="center",
                style="italic")


def main():
    fig, ax = plt.subplots(figsize=(12, 12.6))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    xl, wl = 0.23, 0.40            # coluna de treinamento
    xr, wr = 0.68, 0.36            # coluna de campo
    h = 0.072

    ax.text(xl, 0.985, "TREINAMENTO", ha="center", fontsize=11, fontweight="bold", color=AZUL)
    ax.text(xl, 0.966, "uma vez, em laboratório  ·  ≈ 40 min", ha="center", fontsize=8.6, color=CINZA)
    ax.text(xr, 0.985, "OPERAÇÃO EM CAMPO", ha="center", fontsize=11, fontweight="bold", color=LARANJA)
    ax.text(xr, 0.966, "a cada trajeto  ·  proposta de implementação", ha="center", fontsize=8.6, color=CINZA)
    ax.plot([0.455, 0.455], [0.02, 0.975], c="#dcdbd6", lw=1, ls="--", zorder=0)

    # ------------------------------------------------------------ treinamento
    L = [(0.895, "Campanha de simulação — modelo de 20 GL corrigido\n"
                 "4 classes de via ISO 8608 × velocidades sorteadas\n"
                 "em 20–120 km/h × 6 graus de saúde (via emparelhada)"),
         (0.765, "Leituras sorteadas por simulação\n"
                 "taxa 150–1000 Hz · duração 12–30 s\n"
                 "ruído de sensor 0–400 µg/√Hz"),
         (0.635, "Extração de atributos\n"
                 "PSD em quadros de 5 s → 24 bandas mel (0,5–50 Hz)\n"
                 "→ 10 coeficientes, média e desvio = 20 atributos"),
         (0.505, "Estágio 1 — regressão logística multinomial\n"
                 "20 MFCC + v + v²  →  classe da via, A a D"),
         (0.375, "Estágio 2 — regressão de Ridge\n"
                 "20 MFCC + v + v² + via (one-hot)  →  saúde, %"),
         (0.245, "Verificação\n"
                 "partição por semente · linhas de base\n"
                 "permutação · validação cruzada k = 5"),
         (0.115, "Pacote do modelo\n5 arquivos · 5,7 kB · 119 parâmetros")]
    for i, (y, txt) in enumerate(L):
        ultimo = i == len(L) - 1
        caixa(ax, xl, y, wl, h, txt, AZUL if ultimo else AZUL_F, AZUL,
              peso="bold" if ultimo else "normal")
        if ultimo:
            ax.texts[-1].set_color("white")
        if i:
            seta(ax, (xl, L[i - 1][0] - h / 2), (xl, y + h / 2), cor=AZUL)

    # ------------------------------------------------------------ campo
    y1, y2, y3, y4, y5, y6, y7, y8 = 0.895, 0.775, 0.660, 0.560, 0.455, 0.350, 0.235, 0.110
    caixa(ax, xr, y1, wr, h, "Telefone fixo no assento\n"
                            "aceleração vertical + velocidade (GPS ou OBD-II)", LARANJA_F, LARANJA)
    losango(ax, xr, y2, 0.36, 0.095, "Trecho válido?\nv estável (±5 %)\n20–120 km/h, ≥ 20 s", fs=7.9)
    caixa(ax, xr, y3, wr, 0.060, "Extração no aparelho\no mesmo extrator do treino", LARANJA_F, LARANJA)
    caixa(ax, xr, y4, wr, 0.060, "Estágio 1  →  classe da via e confiança", LARANJA_F, LARANJA)
    losango(ax, xr, y5, 0.26, 0.075, "Confiança\nda via ≥ 0,9?")
    caixa(ax, xr, y6, wr, 0.060, "Estágio 2  →  saúde do registro", LARANJA_F, LARANJA)
    caixa(ax, xr, y7, wr, h, "Agregação por veículo\n"
                            "média de N ≥ 5 registros e IC 95 %\n"
                            "calibração a·ŷ + b, opcional", LARANJA_F, LARANJA)
    caixa(ax, xr, y8, wr, h, "Diagnóstico\n"
                            "≥ 85 %: normal   ·   70–85 %: atenção\n< 70 %: inspecionar",
          LARANJA, LARANJA, peso="bold")
    ax.texts[-1].set_color("white")

    seta(ax, (xr, y1 - h / 2), (xr, y2 + 0.0475), LARANJA)
    seta(ax, (xr, y2 - 0.0475), (xr, y3 + 0.030), LARANJA, "sim")
    seta(ax, (xr, y3 - 0.030), (xr, y4 + 0.030), LARANJA)
    seta(ax, (xr, y4 - 0.030), (xr, y5 + 0.0375), LARANJA)
    seta(ax, (xr, y5 - 0.0375), (xr, y6 + 0.030), LARANJA, "sim")
    seta(ax, (xr, y6 - 0.030), (xr, y7 + h / 2), LARANJA)
    seta(ax, (xr, y7 - h / 2), (xr, y8 + h / 2), LARANJA)

    # ramos "nao"
    xs = 0.935
    caixa(ax, xs, y2, 0.11, 0.050, "aguardar o\npróximo trecho", CINZA_F, CINZA, fs=7.8)
    seta(ax, (xr + 0.18, y2), (xs - 0.055, y2), CINZA)
    ax.text(xr + 0.19, y2 - 0.016, "não", fontsize=7.8, color=CINZA, style="italic", va="top")
    caixa(ax, xs, y5, 0.11, 0.050, "descartar\no registro", CINZA_F, CINZA, fs=7.8)
    seta(ax, (xr + 0.13, y5), (xs - 0.055, y5), CINZA)
    ax.text(xr + 0.14, y5 + 0.012, "não", fontsize=7.8, color=CINZA, style="italic")
    for yy in (y2, y5):                      # volta a aquisicao
        ax.plot([xs, xs], [yy + 0.025, y1], c=CINZA, lw=1.1, ls=":", zorder=1)
    seta(ax, (xs, y1), (xr + wr / 2, y1), CINZA, ls=":")

    # o pacote do treinamento alimenta os dois estagios em campo
    xb = 0.478
    ax.plot([xl + wl / 2, xb, xb], [0.115, 0.115, y4], c=AZUL, lw=1.3, ls="--", zorder=1)
    for yy in (y4, y6):
        seta(ax, (xb, yy), (xr - wr / 2, yy), AZUL, ls="--")
    ax.text(xb - 0.008, 0.20, "pacote instalado no aparelho", rotation=90, ha="right",
            va="bottom", fontsize=8, color=AZUL, style="italic")

    fig.savefig(DESTINO, dpi=170, bbox_inches="tight", facecolor="white")
    print(f"-> {DESTINO}")


if __name__ == "__main__":
    main()
