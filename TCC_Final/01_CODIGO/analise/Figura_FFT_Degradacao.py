"""
=============================================================================
ESPECTRO DO ASSENTO POR GRAU DE DEGRADACAO — MESMA VIA, MESMA VELOCIDADE
=============================================================================
Simula o mesmo trecho de via, na mesma velocidade, para cada grau de saude da
suspensao, e sobrepoe o modulo da FFT da aceleracao vertical do assento. Como a
realizacao da via e a mesma em todos os graus — o delineamento emparelhado da
Secao 3.2.1 —, toda diferenca entre as curvas vem da degradacao.

  * FFT sobre os mesmos quadros que alimentam o MFCC: 5 s, janela de Hann,
    50 % de sobreposicao. Media de potencia sobre os quadros e sobre as
    realizacoes de via, raiz no fim; escala de amplitude em m/s^2.
  * Frequencias naturais do modelo de 20 GL em cada grau, por autovalores de
    (K, M), para localizar os modos que a degradacao desloca.

Saidas:
  fig_fft_degradacao_<via>_<v>kmh.png          figura de tres paineis
  fft_por_degradacao_<via>_<v>kmh.csv          descritores por grau
  fft_por_degradacao_<via>_<v>kmh_espectros.csv   os espectros, para replotar

Uso:
  python Figura_FFT_Degradacao.py [--pista C] [--vel 80] [--sementes 5]
                                  [--niveis 50,60,70,80,90,100] [--saida PASTA]
=============================================================================
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import eigh

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent                                     # 01_CODIGO
FINAL = COD.parent                                    # TCC_Final
sys.path.insert(0, str(COD / "simulacao"))
sys.path.insert(0, str(COD / "features"))
import DoE_Simulacoes as doe
import gerar_dataset_mfcc as gm

FS = 1000.0
SEMENTE0 = 900_001        # disjunta das sementes de via de qualquer campanha de treino
BANDAS = [(0.5, 3.0), (3.0, 8.0), (8.0, 20.0), (20.0, 50.0)]
BANDA_CORPO = (0.8, 2.8)  # a mesma do centroide da Tabela 5
GL_RODA = 3               # indice do GL 4: massa nao suspensa da roda degradada
AZUL, VERMELHO = "#1f4e79", "#c0504d"


def potencia_por_quadro(a, fs=FS):
    fp, hp = int(round(gm.FRAME_S * fs)), int(round(gm.HOP_S * fs))
    w = np.hanning(fp)
    P = [np.abs(np.fft.rfft((a[i:i + fp] - a[i:i + fp].mean()) * w)) ** 2
         for i in range(0, len(a) - fp + 1, hp)]
    return np.fft.rfftfreq(fp, 1 / fs), np.mean(P, axis=0), w.sum()


def frequencias_naturais(saude):
    M, K, _ = doe.build_matrices(doe.k1_nom * saude / 100, doe.c1_nom * saude / 100)
    w2, V = eigh(K, M)
    f = np.sqrt(np.abs(w2)) / (2 * np.pi)
    e = (V ** 2) * np.diag(M)[:, None]
    e = e / e.sum(axis=0)                             # fracao de energia cinetica por modo
    return f, f[np.argmax(e[GL_RODA])]


def nulos_entre_eixos(vel_kmh, fmax=50.0):
    """Zeros do filtro de entre-eixos. A roda traseira percorre o mesmo perfil
    com atraso tau = (a+b)/v; a soma das duas excitacoes se anula em
    f = (2k+1)/(2 tau). Ali o espectro do assento cai a quase zero em qualquer
    grau de saude, e a razao entre graus perde o significado fisico."""
    tau = (doe.a + doe.b) / (vel_kmh / 3.6)
    f = [(2 * k + 1) / (2 * tau) for k in range(200)]
    return [x for x in f if 0.5 <= x <= fmax]


def mascara_vales(f, A, nulos, meia=0.8, frac=0.2):
    """Falso a +-`meia` Hz do vale real associado a cada zero de entre-eixos,
    quando o vale e profundo (minimo abaixo de `frac` da mediana em +-2 Hz).
    O vale real fica um pouco deslocado do zero teorico, porque o assento nao
    responde so ao movimento vertical — a arfagem pondera diferente as duas
    rodas —, por isso a mascara centra no minimo encontrado, nao em `n`."""
    ok = np.ones(len(A), bool)
    for n in nulos:
        busca = np.abs(f - n) <= 1.0
        if not busca.any():
            continue
        i = np.flatnonzero(busca)[np.argmin(A[busca])]
        viz = np.abs(f - f[i]) <= 2.0
        if A[i] < frac * np.median(A[viz]):
            ok[np.abs(f - f[i]) <= meia] = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pista", default="C", choices=list("ABCD"))
    ap.add_argument("--vel", type=float, default=80.0, help="km/h")
    ap.add_argument("--sementes", type=int, default=5, help="realizacoes de via")
    ap.add_argument("--niveis", default="50,60,70,80,90,100", help="saude em %%")
    ap.add_argument("--saida", default=None, help="pasta para a figura e as tabelas")
    args = ap.parse_args()

    niveis = sorted(int(x) for x in args.niveis.split(","))
    sementes = [SEMENTE0 + i for i in range(args.sementes)]
    dir_fig = Path(args.saida) if args.saida else FINAL / "03_FIGURAS"
    dir_csv = Path(args.saida) if args.saida else FINAL / "03_RESULTADOS" / "metricas"
    dir_fig.mkdir(parents=True, exist_ok=True)
    dir_csv.mkdir(parents=True, exist_ok=True)
    sufixo = f"{args.pista}_{args.vel:g}kmh"

    # o modo de carroceria que mais se desloca entre 100 e 50 %
    f100, _ = frequencias_naturais(100)
    f50, _ = frequencias_naturais(50)
    baixos = np.where(f100 < 3.0)[0]
    i_corpo = baixos[np.argmax(np.abs(f50[baixos] - f100[baixos]) / f100[baixos])]

    print(f"via {args.pista}, {args.vel:g} km/h, {len(sementes)} realizacoes de via "
          f"(sementes {sementes[0]}-{sementes[-1]}), saude {niveis}\n")
    res = {}
    for s in niveis:
        Pm, rms = 0.0, []
        for sd in sementes:
            _, a8 = gm.simular("ABCD".index(args.pista), args.vel, s, sd)
            f, P, wsum = potencia_por_quadro(a8)
            Pm = Pm + P / len(sementes)
            rms.append(a8.std())
        fn, f_roda = frequencias_naturais(s)
        A = 2 * np.sqrt(Pm) / wsum                    # amplitude, m/s^2
        banda = (f >= 0.5) & (f <= 50)
        corpo = (f >= BANDA_CORPO[0]) & (f <= BANDA_CORPO[1])
        roda = (f >= 6) & (f <= 14)
        linha = dict(saude_pct=s, rms_ms2=np.mean(rms),
                     f_corpo_teorica_hz=fn[i_corpo], f_roda_teorica_hz=f_roda,
                     pico_roda_medido_hz=f[roda][np.argmax(Pm[roda])],
                     centroide_corpo_hz=(f[corpo] * Pm[corpo]).sum() / Pm[corpo].sum())
        for lo, hi in BANDAS:
            m = (f >= lo) & (f < hi)
            linha[f"energia_{lo:g}_{hi:g}hz_pct"] = 100 * Pm[m].sum() / Pm[banda].sum()
        res[s] = dict(A=A, **linha)
        print(f"  saude {s:3d} %  RMS {linha['rms_ms2']:.4f} m/s2 | modo corpo "
              f"{linha['f_corpo_teorica_hz']:.2f} Hz | salto da roda: teorico "
              f"{f_roda:.2f}, medido {linha['pico_roda_medido_hz']:.2f} Hz | "
              f"centroide {linha['centroide_corpo_hz']:.3f} Hz")

    tab = pd.DataFrame([{k: v for k, v in r.items() if k != "A"} for r in res.values()])
    tab.to_csv(dir_csv / f"fft_por_degradacao_{sufixo}.csv", index=False, float_format="%.5f")
    esp = pd.DataFrame({"f_hz": f, **{f"A_saude{s}": res[s]["A"] for s in niveis}})
    esp[(esp.f_hz >= 0.2) & (esp.f_hz <= 60)].to_csv(
        dir_csv / f"fft_por_degradacao_{sufixo}_espectros.csv", index=False, float_format="%.6e")
    figura(f, res, niveis, args, dir_fig / f"fig_fft_degradacao_{sufixo}.png")
    print(f"\n-> {dir_csv / f'fft_por_degradacao_{sufixo}.csv'}")


def figura(f, res, niveis, args, destino):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    cmap = LinearSegmentedColormap.from_list("saude", [VERMELHO, "#e8a33d", AZUL])
    cor = {s: cmap((s - min(niveis)) / max(1, max(niveis) - min(niveis))) for s in niveis}
    ref = res[max(niveis)]["A"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 4.5),
                                        gridspec_kw={"width_ratios": [1.15, 1, 1.15]})

    m = (f >= 0.5) & (f <= 50)
    nulos = nulos_entre_eixos(args.vel)
    for s in niveis:
        ax1.loglog(f[m], res[s]["A"][m], c=cor[s], lw=1.1, label=f"{s} %")
    for n in nulos:
        ax1.axvline(n, c="gray", ls=":", lw=.8)
    ax1.text(.98, .96, "pontilhado: zeros do filtro\nde entre-eixos", fontsize=7, color="gray",
             transform=ax1.transAxes, ha="right", va="top")
    ax1.set_xlabel("frequência [Hz]")
    ax1.set_ylabel("|FFT| da aceleração do assento [m/s²]")
    ax1.set_title("(a) banda completa do MFCC, 0,5–50 Hz", fontsize=10)
    ax1.legend(title="saúde", fontsize=8, title_fontsize=8, loc="lower left")
    ax1.grid(which="both", alpha=.25)

    z = (f >= 0.5) & (f <= 12)
    for s in niveis:
        ax2.semilogy(f[z], res[s]["A"][z], c=cor[s], lw=1.1)
    lo, hi = min(niveis), max(niveis)
    for chave, rot, y in (("f_corpo_teorica_hz", "carroceria", .16), ("f_roda_teorica_hz", "salto da roda", .93)):
        for s, ls in ((hi, "-"), (lo, "--")):
            ax2.axvline(res[s][chave], c=cor[s], ls=ls, lw=.9, alpha=.8)
        ax2.text(res[hi][chave], y, f" {rot}\n {res[hi][chave]:.2f}→{res[lo][chave]:.2f} Hz",
                 transform=ax2.get_xaxis_transform(), fontsize=7.5, va="top")
    ax2.set_xlabel("frequência [Hz]")
    ax2.set_title("(b) detalhe 0,5–12 Hz e modos deslocados", fontsize=10)
    ax2.grid(which="both", alpha=.25)

    # (c) em energia por banda mel: e o que o MFCC ve, e a integracao na banda
    # elimina a razao entre dois valores quase nulos nos zeros de entre-eixos
    fp = int(round(gm.FRAME_S * FS))
    fb = gm.build_mel_filterbank(fp, FS)
    if fb.shape[0] > fb.shape[1]:
        fb = fb.T
    centros = f[np.argmax(fb, axis=1)]
    E = {s: fb @ (res[s]["A"] ** 2) for s in niveis}
    dentro = (centros >= 0.5) & (centros <= 50)
    for s in niveis[:-1]:
        ax3.semilogx(centros[dentro], 10 * np.log10(E[s][dentro] / E[hi][dentro]),
                     "-o", c=cor[s], lw=1.2, ms=3, label=f"{s} %")
    ax3.axhline(0, c="k", lw=.8)
    for n in nulos:
        ax3.axvline(n, c="gray", ls=":", lw=.8)
    ax3.set_xlabel("frequência [Hz]")
    ax3.set_ylabel(f"energia na banda mel, relativa a {hi} % [dB]")
    ax3.set_title("(c) o que o MFCC vê: energia por banda mel", fontsize=10)
    ax3.grid(which="both", alpha=.25)
    ax3.legend(fontsize=8, loc="upper right")

    fig.suptitle(f"Via {args.pista}, {args.vel:g} km/h — a mesma via em todos os graus, "
                 f"média de {args.sementes} realizações", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(destino, dpi=160)
    print(f"-> {destino}")


if __name__ == "__main__":
    main()
