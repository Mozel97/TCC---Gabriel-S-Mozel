"""
=============================================================================
FIGURAS DE ESPECTRO E MFCC — TCC Gabriel S. Mozel
=============================================================================
Gera as duas figuras didáticas que justificam a escolha da representação
espectral: mostram *por que* o MFCC enxerga a degradação e os descritores
estatísticos no tempo não.

Usa a campanha B (fase fixa): o mesmo perfil de via em todas as degradações,
de modo que qualquer diferença no espectro vem da suspensão — não da estrada.

    fig13_espectro_degradacao.png   FFT do assento; RMS achata, espectro desloca
    fig14_pipeline_mfcc.png         banco mel -> log-energias -> MFCC

Achado que a figura 13 documenta: entre 100 % e 50 % de saúde o RMS do sinal
cai apenas 3 % e SATURA (60 % e 50 % dão o mesmo valor), enquanto o centroide
espectral do modo do corpo cai 17 % de forma monotônica. Não há dois picos que
"se deslocam": a energia MIGRA de um modo (~1,8 Hz) para outro (~1,2 Hz), o que
torna a frequência de pico uma estatística descontínua e o centroide, contínua.

Uso:
    python Figuras_Espectro_MFCC.py
=============================================================================
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from gerar_dataset_mfcc import (build_mel_filterbank, mfcc_frames, hz_to_mel,
                                mel_to_hz, N_MELS, N_MFCC, F_MIN, F_MAX)

FIG = RAIZ.parent / "TCC_Final" / "03_RESULTADOS" / "figuras"
FIG.mkdir(parents=True, exist_ok=True)
DADOS = RAIZ / "dados" / "resultados_fixedphase"

# Rampa sequencial de um único tom: a degradação é uma GRANDEZA, não uma
# identidade — mais escuro = mais degradado. Validada para contraste (>=3:1)
# e separação sob daltonismo (ΔE >= 15).
RAMPA = ["#4e93d8", "#1c5ca8", "#0b2f5c"]
AZUL, LARANJA = "#2a78d6", "#eb6834"      # par categórico do painel (c)
CINZA, GRID, TINTA = "#52514e", "#dcdbd6", "#0b0b0b"

TODAS_DEG = [100, 90, 80, 70, 60, 50]     # varredura completa no painel (c)
# bandas dos dois modos do corpo, lidas do próprio espectro
BANDA_CORPO = (0.8, 2.8)

# pista C, 80 km/h — mesma realização de via nos três arquivos
CASOS = [("sim_091_pistaC_vel080_deg100.npz", 100, RAMPA[0]),
         ("sim_094_pistaC_vel080_deg070.npz",  70, RAMPA[1]),
         ("sim_096_pistaC_vel080_deg050.npz",  50, RAMPA[2])]

DOF_ASSENTO = 7          # at[7] = aceleração do assento
FS, FRAME_PTS, HOP_PTS = 1000.0, 5000, 2500

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": TINTA,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": GRID, "grid.linewidth": 0.6,
})


def psd_welch(sinal):
    """Espectro médio com o MESMO enquadramento do MFCC (Hann de 5 s, 50 %).
    Promediar os quadros reduz a variância do periodograma; sem isso o
    espectro de uma única FFT de 30 000 pontos é ruído demais para ler."""
    janela = np.hanning(FRAME_PTS)
    acc, n = 0.0, 0
    for i in range(0, len(sinal) - FRAME_PTS + 1, HOP_PTS):
        seg = sinal[i:i + FRAME_PTS]
        acc = acc + np.abs(np.fft.rfft((seg - seg.mean()) * janela)) ** 2
        n += 1
    return np.fft.rfftfreq(FRAME_PTS, 1 / FS), acc / n


def carregar():
    dados = []
    for arq, deg, cor in CASOS:
        d = np.load(DADOS / arq)
        s = d["at"][DOF_ASSENTO]
        f, P = psd_welch(s)
        dados.append(dict(deg=deg, cor=cor, sinal=s, f=f, P=P,
                          rms=float(np.std(s - s.mean())), Ub=d["Ub"]))
    if not all(np.array_equal(dados[0]["Ub"], c["Ub"]) for c in dados[1:]):
        sys.exit("ERRO: os arquivos não compartilham o perfil de via — "
                 "use a campanha de fase fixa.")
    return dados


def pico(f, P, lo, hi):
    m = (f >= lo) & (f <= hi)
    return f[m][P[m].argmax()], P[m].max()


def centroide(f, P, lo=BANDA_CORPO[0], hi=BANDA_CORPO[1]):
    """Centro de massa espectral da banda do modo do corpo.
    Ao contrário da frequência de pico, é contínuo: quando a energia migra de
    um modo para o outro o pico SALTA, mas o centroide acompanha a migração."""
    m = (f >= lo) & (f <= hi)
    return float((f[m] * P[m]).sum() / P[m].sum())


def varredura():
    """RMS e centroide espectral nos seis graus da grade, mesma via."""
    import glob
    linhas = []
    for deg in TODAS_DEG:
        arq = glob.glob(str(DADOS / f"sim_*_pistaC_vel080_deg{deg:03d}.npz"))
        if not arq:
            sys.exit(f"falta a simulação de deg {deg} % em {DADOS}")
        s = np.load(arq[0])["at"][DOF_ASSENTO]
        f, P = psd_welch(s)
        linhas.append(dict(deg=deg, rms=float(np.std(s - s.mean())),
                           cen=centroide(f, P)))
    return linhas


# =============================================================================
# Figura 13 — espectro
# =============================================================================
def fig_espectro(dados, sweep):
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.2, 3.5))
    f = dados[0]["f"]
    banda = (f >= F_MIN) & (f <= F_MAX)

    # --- a) banda completa, log-log ------------------------------------------
    for c in dados:
        ax1.loglog(f[banda], c["P"][banda], color=c["cor"], lw=1.3, zorder=3)
    ax1.axvspan(*BANDA_CORPO, color=LARANJA, alpha=.10, zorder=1, lw=0)
    ax1.set_xlim(F_MIN, F_MAX)
    ax1.set_xlabel("Frequência [Hz]")
    ax1.set_ylabel("Densidade espectral do assento")
    ax1.set_title("a) Espectro na banda de análise", loc="left")
    ax1.grid(True, which="both", zorder=0); ax1.set_axisbelow(True)
    y0, y1 = ax1.get_ylim()
    seta = dict(arrowstyle="-", color=CINZA, lw=.8, shrinkA=2, shrinkB=2)
    ax1.annotate("modo do corpo", xy=(1.5, 2e5), xytext=(1.5, 8e0),
                 fontsize=7.5, color=CINZA, ha="center", arrowprops=seta)
    ax1.annotate("modo da roda", xy=(10.5, 4e3), xytext=(10.5, 4e-1),
                 fontsize=7.5, color=CINZA, ha="center", arrowprops=seta)
    ax1.set_ylim(y0, y1)

    # --- b) zoom: a energia migra entre os dois modos -------------------------
    z = (f >= BANDA_CORPO[0]) & (f <= BANDA_CORPO[1])
    esc = max(c["P"][z].max() for c in dados)
    # marcadores nas raias: a resolução é 0,2 Hz — a linha não é uma curva lisa
    for c in dados:
        ax2.plot(f[z], c["P"][z] / esc, "-o", color=c["cor"], lw=1.8, ms=3,
                 zorder=3, label=f"{c['deg']} %")
    f_baixo = pico(f, dados[-1]["P"], *BANDA_CORPO)[0]     # pico a 50 %
    f_alto = pico(f, dados[0]["P"], *BANDA_CORPO)[0]       # pico a 100 %
    for x, lab in [(f_baixo, "modo baixo"), (f_alto, "modo alto")]:
        ax2.axvline(x, color=GRID, lw=1.0, zorder=1)
        ax2.text(x, 1.30, lab, fontsize=7.5, color=CINZA, ha="center")
    ax2.annotate("", xy=(f_baixo + 0.06, 1.15), xytext=(f_alto - 0.06, 1.15),
                 arrowprops=dict(arrowstyle="-|>", color=CINZA, lw=1.3,
                                 shrinkA=0, shrinkB=0), zorder=6)
    ax2.text((f_baixo + f_alto) / 2, 1.185, "a energia migra", fontsize=8, color=CINZA, ha="center",
             fontweight="bold")
    ax2.set_xlim(*BANDA_CORPO); ax2.set_ylim(0, 1.40)
    ax2.set_xlabel("Frequência [Hz]")
    ax2.set_ylabel("Densidade espectral (normalizada)")
    ax2.set_title("b) Ampliação do modo do corpo", loc="left")
    ax2.grid(True, axis="y", zorder=0); ax2.set_axisbelow(True)
    # sem título na legenda: colidia com "modo alto"; a legenda de (a) e (b)
    # é a mesma e o supertítulo já diz que a rampa é a saúde da suspensão
    ax2.legend(frameon=False, fontsize=8, loc="center right", borderaxespad=.4,
               handlelength=1.6, labelspacing=.5)

    # --- c) o painel decisivo: tempo achata, espectro desloca -----------------
    # ambas as grandezas indexadas ao valor nominal (100 %) — mesma unidade,
    # um único eixo. Comparar m/s² com Hz em dois eixos y seria enganoso.
    deg = np.array([l["deg"] for l in sweep])
    rms = np.array([l["rms"] for l in sweep]); rms = rms / rms[0] * 100
    cen = np.array([l["cen"] for l in sweep]); cen = cen / cen[0] * 100
    ax3.plot(deg, rms, "-o", color=LARANJA, lw=2, ms=6, zorder=4)
    ax3.plot(deg, cen, "-o", color=AZUL, lw=2, ms=6, zorder=4)
    ax3.annotate(f"RMS do sinal\n{rms[-1] - 100:+.1f} %" + (" — e satura" if abs(rms[-1] - rms[-2]) < 0.05 else " — sem saturar"),
                 xy=(deg[-1], rms[-1]), xytext=(6, -1), textcoords="offset points",
                 fontsize=8, color=LARANJA, fontweight="bold", ha="left",
                 va="top")
    ax3.annotate(f"centroide espectral\n{cen[-1] - 100:+.1f} % — monotônico",
                 xy=(deg[-1], cen[-1]), xytext=(6, -6), textcoords="offset points",
                 fontsize=8, color=AZUL, fontweight="bold", ha="left")
    ax3.axhline(100, color=CINZA, ls=":", lw=1, zorder=2)
    ax3.set_xticks(deg); ax3.invert_xaxis()
    ax3.set_xlim(103, 38)
    ax3.set_xlabel("Saúde da suspensão [%]  →  pior")
    ax3.set_ylabel("Variação relativa ao nominal [%]")
    ax3.set_title("c) Descritor no tempo × no espectro", loc="left")
    ax3.grid(True, axis="y", zorder=0); ax3.set_axisbelow(True)

    fig.suptitle("Assento · pista C · 80 km/h · perfil de via idêntico nas seis "
                 "simulações — a degradação quase não muda a intensidade da "
                 "vibração, muda onde ela está",
                 x=0.008, ha="left", fontsize=9.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIG / "fig13_espectro_degradacao.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> fig13_espectro_degradacao.png   RMS {rms[-1]-100:+.1f} % · "
          f"centroide {cen[-1]-100:+.1f} %")


# =============================================================================
# Figura 14 — pipeline MFCC
# =============================================================================
def fig_pipeline(dados):
    fb = build_mel_filterbank(FRAME_PTS, FS)
    freqs = np.fft.rfftfreq(FRAME_PTS, 1 / FS)
    hz_pts = mel_to_hz(np.linspace(hz_to_mel(F_MIN), hz_to_mel(F_MAX), N_MELS + 2))
    centros, larguras = hz_pts[1:-1], hz_pts[2:] - hz_pts[:-2]

    fig, ax = plt.subplots(2, 2, figsize=(9.4, 6.2))
    (a1, a2), (a3, a4) = ax

    # --- a) banco de filtros, eixo LINEAR ------------------------------------
    # em eixo log os triângulos pareceriam estreitar-se à direita, invertendo a
    # leitura; em eixo linear vê-se o que de fato acontece: eles se alargam.
    for i in range(N_MELS):
        a1.plot(freqs, fb[i], color=RAMPA[1], lw=.9, alpha=.75, zorder=3)
    a1.axvspan(*BANDA_CORPO, color=LARANJA, alpha=.12, zorder=1, lw=0)
    a1.set_xlim(0, F_MAX); a1.set_ylim(0, 1.32)
    a1.set_xlabel("Frequência [Hz]"); a1.set_ylabel("Ganho do filtro")
    a1.set_title(f"a) Banco mel — {N_MELS} filtros triangulares", loc="left")
    a1.annotate(f"{larguras[0]:.1f} Hz de largura\nno modo do corpo",
                xy=(centros[0], 1.02), xytext=(7.5, 1.24), fontsize=7.5,
                color=CINZA, ha="left", va="top",
                arrowprops=dict(arrowstyle="-", color=CINZA, lw=.8))
    a1.annotate(f"{larguras[-1]:.1f} Hz aqui — {larguras[-1]/larguras[0]:.0f}× mais largo",
                xy=(centros[-1], 1.02), xytext=(44, 1.24), fontsize=7.5,
                color=CINZA, ha="right", va="top",
                arrowprops=dict(arrowstyle="-", color=CINZA, lw=.8))
    a1.grid(True, axis="y", zorder=0); a1.set_axisbelow(True)

    # --- b) log-energia por banda --------------------------------------------
    janela = np.hanning(FRAME_PTS)
    for c in dados:
        # média sobre todos os quadros, como faz o modelo — não só o primeiro
        acc, n = 0.0, 0
        for i in range(0, len(c["sinal"]) - FRAME_PTS + 1, HOP_PTS):
            seg = c["sinal"][i:i + FRAME_PTS]
            acc = acc + np.abs(np.fft.rfft((seg - seg.mean()) * janela)) ** 2
            n += 1
        c["logE"] = np.log(fb @ (acc / n) + 1e-12)
        a2.plot(centros, c["logE"], "-o", color=c["cor"], lw=1.6, ms=3.5,
                zorder=3, label=f"{c['deg']} %")
    a2.set_xscale("log"); a2.set_xlim(F_MIN, F_MAX)
    a2.set_xlabel("Frequência central da banda [Hz]")
    a2.set_ylabel("log-energia")
    a2.set_title("b) Log-energia nas 24 bandas", loc="left")
    a2.grid(True, which="both", zorder=0); a2.set_axisbelow(True)
    d_log = np.abs(dados[0]["logE"] - dados[-1]["logE"])
    kmax = int(d_log.argmax())
    a2.annotate(f"maior diferença: banda de {centros[kmax]:.1f} Hz",
                xy=(centros[kmax], dados[-1]["logE"][kmax]),
                xytext=(0.30, 0.12), textcoords="axes fraction",
                fontsize=7.5, color=CINZA,
                arrowprops=dict(arrowstyle="->", color=CINZA, lw=.9))

    # --- c) MFCC absoluto -----------------------------------------------------
    larg = 0.26
    for k, c in enumerate(dados):
        c["mfcc"] = mfcc_frames(c["sinal"], FS, fb, FRAME_PTS, HOP_PTS).mean(axis=0)
        a3.bar(np.arange(N_MFCC) + (k - 1) * larg, c["mfcc"], larg,
               color=c["cor"], zorder=3, label=f"{c['deg']} %")
    a3.axhline(0, color=CINZA, lw=.8, zorder=4)
    a3.set_xticks(range(N_MFCC)); a3.set_xlabel("Índice do coeficiente")
    a3.set_ylabel("Valor médio")
    a3.set_title(f"c) MFCC — os {N_MFCC} coeficientes", loc="left")
    a3.yaxis.grid(True, zorder=0); a3.set_axisbelow(True)

    # --- d) o que discrimina: variação em relação ao nominal ------------------
    # em (c) as três barras parecem iguais porque c0 e c1 dominam a escala; é a
    # DIFERENÇA em relação ao nominal que o modelo usa para separar as classes.
    base = dados[0]["mfcc"]
    for k, c in enumerate(dados):
        a4.bar(np.arange(N_MFCC) + (k - 1) * larg, c["mfcc"] - base, larg,
               color=c["cor"], zorder=3)
    a4.axhline(0, color=CINZA, lw=.9, zorder=4)
    a4.set_xticks(range(N_MFCC)); a4.set_xlabel("Índice do coeficiente")
    a4.set_ylabel("Variação face ao nominal")
    a4.set_title("d) O que separa as classes", loc="left")
    a4.yaxis.grid(True, zorder=0); a4.set_axisbelow(True)
    delta = dados[-1]["mfcc"] - base
    j = int(np.abs(delta).argmax())
    a4.annotate(f"c{j} = {delta[j]:+.2f}\n(energia total cai)",
                xy=(j + larg, delta[j]), xytext=(14, 14),
                textcoords="offset points", fontsize=8, color=RAMPA[2],
                fontweight="bold", va="center", ha="left",
                arrowprops=dict(arrowstyle="-", color=RAMPA[2], lw=.9))

    h, l = a3.get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8.5, ncol=3, loc="lower center",
               bbox_to_anchor=(0.5, -0.005), title="saúde da suspensão",
               title_fontsize=8.5)
    fig.suptitle("Da FFT ao MFCC: 2 501 raias espectrais → 24 bandas mel → "
                 f"{N_MFCC} coeficientes por quadro",
                 x=0.008, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.955))
    fig.savefig(FIG / "fig14_pipeline_mfcc.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> fig14_pipeline_mfcc.png         banda mais sensível "
          f"{centros[kmax]:.1f} Hz · maior Δ MFCC: c{j} = {delta[j]:+.2f}")


if __name__ == "__main__":
    if not DADOS.exists():
        sys.exit(f"Faltam os dados brutos de fase fixa em {DADOS}")
    dados, sweep = carregar(), varredura()
    print("Campanha de fase fixa · pista C · 80 km/h · perfil de via idêntico\n")
    print(f"{'deg':>5} {'RMS [m/s²]':>11} {'pico [Hz]':>10} {'centroide [Hz]':>15}")
    for l in sweep:
        arq = __import__("glob").glob(str(DADOS / f"sim_*_vel080_deg{l['deg']:03d}.npz"))
        f, P = psd_welch(np.load(
            [a for a in arq if "pistaC" in a][0])["at"][DOF_ASSENTO])
        fp, _ = pico(f, P, *BANDA_CORPO)
        print(f"{l['deg']:>4} % {l['rms']:>11.4f} {fp:>10.2f} {l['cen']:>15.3f}")
    print("\nGerando figuras...")
    fig_espectro(dados, sweep)
    fig_pipeline(dados)
