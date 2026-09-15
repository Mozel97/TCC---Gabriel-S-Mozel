"""
=============================================================================
FIGURAS DOS ACHADOS DE 10/09 — para a Fundamentacao e os Resultados
=============================================================================
Tres figuras, todas com dados calculados aqui, sem valor digitado a mao:

  fig21_convergencia_newmark.png  erro da aceleracao do assento em funcao do
      passo de integracao, contra a solucao convergida. Sustenta a distincao
      entre estabilidade incondicional e exatidao, que a Secao 2.2 nao fazia.

  fig22_invariancia_psd.png       coeficiente c0 em funcao da taxa de
      amostragem, para o espectro cru da Equacao (9) e para o espectro
      normalizado em densidade espectral de potencia.

  fig23_varredura_velocidade.png  erro do Estagio 2 e acerto do Estagio 1 ao
      longo da faixa de velocidades, para os dois delineamentos.

Uso:  python figuras_fundamentacao.py [--rapido]
=============================================================================
"""
import sys
from fractions import Fraction
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.fft import dct
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
import DoE_Simulacoes as doe
import gerar_dataset_mfcc as gm
import mfcc_generico as mg
from experimento_controlado import simular

FIG = RAIZ / "TCC_Final" / "03_RESULTADOS" / "figuras"
MET = RAIZ / "TCC_Final" / "03_RESULTADOS" / "metricas"
FIG.mkdir(parents=True, exist_ok=True)
RAPIDO = "--rapido" in sys.argv

AZUL, LARANJA, VERDE = "#1c5ca8", "#b4501c", "#1b6b4f"
CINZA, GRID, TINTA = "#52514e", "#dcdbd6", "#0b0b0b"
plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": TINTA,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "grid.color": GRID, "grid.linewidth": 0.6, "legend.frameon": False,
})


def para(x, fs, alvo=1000.0):
    if abs(fs - alvo) < 1e-9:
        return np.asarray(x, float)
    fr = Fraction(alvo / fs).limit_denominator(5000)
    return resample_poly(x, fr.numerator, fr.denominator)


def mfcc_cru(x, fs):
    """Extrator da Equacao (9): |FFT|^2 sem normalizacao."""
    fp = int(round(gm.FRAME_S * fs)); hp = fp // 2
    fb = gm.build_mel_filterbank(fp, fs)
    mf = gm.mfcc_frames(np.asarray(x, float), fs, fb, fp, hp)
    return mf.mean(axis=0)


def mfcc_psd(x, fs):
    """Espectro escalado para densidade espectral de potencia."""
    fp = int(round(gm.FRAME_S * fs)); hp = fp // 2
    fb = gm.build_mel_filterbank(fp, fs)
    jan = np.hanning(fp); U = (jan ** 2).sum(); df = fs / fp
    co = []
    for i in range(0, len(x) - fp + 1, hp):
        seg = np.asarray(x[i:i + fp], float); seg = seg - seg.mean()
        P = np.abs(np.fft.rfft(seg * jan)) ** 2 * (2.0 / (fs * U))
        co.append(dct(np.log((fb @ P) * df + 1e-20), type=2, norm="ortho")[:gm.N_MFCC])
    return np.array(co).mean(axis=0)


# ============================================================ figura 21
def fig_convergencia():
    print("  fig21 — convergência do passo de integração...", flush=True)
    T, cn, saude = 20.0, 3, 80
    freq19 = np.sqrt(doe.k19 / doe.m19) / (2 * np.pi)
    linhas = []
    for vel in (20.0, 60.0, 120.0):
        dt_prof = 1.0 / (10 * (vel / 3.6) * doe.nmax)
        passos = sorted({dt_prof, dt_prof / 2, 0.001, 0.0005, 0.0002, 0.0001}, reverse=True)
        ref = para(simular(cn, vel, saude, 0.00005, T, True, 5150), 20000.0)
        m_ref = mfcc_psd(ref, 1000.0)
        for dt in passos:
            a = para(simular(cn, vel, saude, dt, T, True, 5150), 1.0 / dt)
            linhas.append(dict(vel=vel, dt=dt, pts=1.0 / (dt * freq19),
                               erro=float(np.linalg.norm(mfcc_psd(a, 1000.0) - m_ref)),
                               dt_prof=dt_prof))
    d = pd.DataFrame(linhas)
    d.to_csv(MET / "convergencia_newmark.csv", index=False)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.6))
    for (vel, g), cor in zip(d.groupby("vel"), (AZUL, LARANJA, VERDE)):
        g = g.sort_values("dt")
        a1.loglog(g.dt * 1000, g.erro + 1e-4, "o-", color=cor, ms=4,
                  label=f"{vel:.0f} km/h")
        dp = g.dt_prof.iloc[0] * 1000
        a1.plot([dp], [g[np.isclose(g.dt * 1000, dp)].erro.iloc[0] + 1e-4], "s",
                color=cor, ms=9, mfc="none", mew=1.6)
        a2.semilogy(g.pts, g.erro + 1e-4, "o-", color=cor, ms=4, label=f"{vel:.0f} km/h")
    a1.axvline(1.0, color=CINZA, ls="--", lw=1)
    a1.text(1.05, a1.get_ylim()[1] * 0.4, "passo adotado\n(1 ms)", fontsize=7.5, color=CINZA)
    a1.set_xlabel("passo de integração $\\Delta t$ [ms]")
    a1.set_ylabel("distância ao MFCC convergido")
    a1.set_title("(a) erro contra a solução de referência\nquadrado = passo da base validada", pad=8)
    a1.grid(True, which="both", alpha=.5); a1.legend(fontsize=8)
    a2.axvline(10, color=CINZA, ls="--", lw=1)
    a2.text(10.6, a2.get_ylim()[1] * 0.4, "10 pontos\npor período", fontsize=7.5, color=CINZA)
    a2.set_xscale("log")
    a2.set_xlabel(f"pontos por período do modo de {freq19:.0f} Hz (GL 19)")
    a2.set_ylabel("distância ao MFCC convergido")
    a2.set_title("(b) o mesmo erro, contra a resolução\ndo modo mais rápido do modelo", pad=8)
    a2.grid(True, which="both", alpha=.5); a2.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "fig21_convergencia_newmark.png", dpi=200,
                                    bbox_inches="tight"); plt.close(fig)
    print(f"     -> fig21 ({len(d)} pontos)")


# ============================================================ figura 22
def fig_invariancia():
    print("  fig22 — invariância à taxa de amostragem...", flush=True)
    a = simular(3, 80.0, 80, 0.001, 20.0, True, 5151)
    taxas = [1000., 900., 800., 700., 600., 500., 400., 300., 250., 200., 160.]
    L = []
    for alvo in taxas:
        fr = Fraction(alvo / 1000.0).limit_denominator(2000)
        y = resample_poly(a, fr.numerator, fr.denominator)
        fs = 1000.0 * fr.numerator / fr.denominator
        L.append(dict(fs=fs, cru=mfcc_cru(y, fs)[0], psd=mfcc_psd(y, fs)[0]))
    d = pd.DataFrame(L).sort_values("fs")
    d.to_csv(MET / "invariancia_taxa.csv", index=False)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    a1.plot(d.fs, d.cru, "o-", color=LARANJA, ms=5)
    a1.set_title(f"(a) espectro da Equação (9), sem normalizar\namplitude de variação: "
                 f"{d.cru.max()-d.cru.min():.1f} unidades", pad=8)
    a2.plot(d.fs, d.psd, "o-", color=AZUL, ms=5)
    a2.set_title(f"(b) espectro em densidade de potência\namplitude de variação: "
                 f"{d.psd.max()-d.psd.min():.3f} unidades", pad=8)
    for ax, serie in ((a1, d.cru), (a2, d.psd)):
        ax.set_xlabel("taxa de amostragem [Hz]"); ax.set_ylabel("coeficiente $c_0$")
        ax.grid(True, alpha=.5)
        m = serie.mean(); folga = max(serie.max() - serie.min(), 0.4) * 0.6
        ax.set_ylim(m - folga - (serie.max()-serie.min())/2, m + folga + (serie.max()-serie.min())/2)
        ax.axhline(serie.iloc[-1], color=CINZA, ls=":", lw=1)
    fig.tight_layout(); fig.savefig(FIG / "fig22_invariancia_psd.png", dpi=200,
                                    bbox_inches="tight"); plt.close(fig)
    print(f"     -> fig22 (cru varia {d.cru.max()-d.cru.min():.2f}, "
          f"PSD varia {d.psd.max()-d.psd.min():.4f})")


# ============================================================ figura 23
def fig_varredura():
    print("  fig23 — varredura de velocidade...", flush=True)
    def carrega(p):
        return {k: joblib.load(RAIZ / "Python" / "models" / p / f"{f}.pkl") for k, f in
                [("clf", "estagio1_pista"), ("sc1", "estagio1_scaler"),
                 ("reg", "estagio2_degradacao"), ("sc2", "estagio2_scaler"),
                 ("ohe", "onehot_pista")]}
    GRADE, CONT = carrega("so_assento_mfcc"), carrega("so_assento_mfcc_vcont")

    def f20(x, fs):
        fp = int(round(5 * fs)); hp = fp // 2
        fb = gm.build_mel_filterbank(fp, fs)
        mf = gm.mfcc_frames(np.asarray(x, float), fs, fb, fp, hp)
        return np.array([v for j in range(10) for v in (mf[:, j].mean(), mf[:, j].std())])

    def prev(m, f, vel):
        x1 = np.hstack([f, vel, vel ** 2]).reshape(1, -1)
        p = int(m["clf"].predict(m["sc1"].transform(x1))[0])
        x2 = np.hstack([x1.ravel(),
                        m["ohe"].transform(pd.DataFrame({"pista_cn": [p]}))[0]]).reshape(1, -1)
        return p, float(m["reg"].predict(m["sc2"].transform(x2))[0])

    vels = [20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90, 100, 110, 120]
    if RAPIDO:
        vels = [20, 30, 40, 50, 60, 80, 100, 120]
    L = []
    for vel in vels:
        eg, ec, vg, vc = [], [], [], []
        for cn in (2, 3):
            for saude in (70, 90):
                # 30 s, a mesma duracao do treino: com 20 s o modelo de extrator
                # original erra 33 p.p. a 20 km/h so pela duracao (diario de 14/09)
                a = simular(cn, float(vel), saude, 0.001, 30.0, True, 5152 + cn)
                f = f20(a, 1000.0)
                pg, dg = prev(GRADE, f, float(vel)); pc, dc = prev(CONT, f, float(vel))
                eg.append(abs(dg - saude)); ec.append(abs(dc - saude))
                vg.append(pg == cn); vc.append(pc == cn)
        L.append(dict(vel=vel, grade=np.mean(eg), cont=np.mean(ec),
                      via_grade=100 * np.mean(vg), via_cont=100 * np.mean(vc),
                      na_grade=vel in (20, 40, 60, 80, 100, 120)))
        print(f"     {vel:5.0f} km/h  grade {np.mean(eg):8.2f}  contínuo {np.mean(ec):6.2f}",
              flush=True)
    d = pd.DataFrame(L)
    d.to_csv(MET / "varredura_velocidade.csv", index=False)

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.4, 5.6), sharex=True,
                                 gridspec_kw={"height_ratios": [2.1, 1]})
    a1.semilogy(d.vel, d.grade + .05, "o-", color=LARANJA, ms=5,
                label="grade de 6 velocidades")
    a1.semilogy(d.vel, d.cont + .05, "o-", color=AZUL, ms=5,
                label="velocidades contínuas")
    g = d[d.na_grade]
    a1.semilogy(g.vel, g.grade + .05, "s", color=LARANJA, ms=11, mfc="none", mew=1.6)
    for v in (20, 40, 60, 80, 100, 120):
        a1.axvline(v, color=GRID, lw=1, zorder=0)
    a1.axhline(5, color=CINZA, ls=":", lw=1)
    a1.text(121, 5, " 5 p.p.", fontsize=7.5, color=CINZA, va="center")
    a1.set_ylabel("erro do Estágio 2 [p.p.]")
    a1.set_title("Erro ao longo da faixa de velocidades. Linhas verticais e quadrados marcam\n"
                 "as seis velocidades da grade de treinamento do primeiro modelo", pad=9)
    a1.legend(fontsize=8.5, loc="upper right"); a1.grid(True, which="both", alpha=.4)
    a2.plot(d.vel, d.via_grade, "o-", color=LARANJA, ms=4)
    a2.plot(d.vel, d.via_cont, "o-", color=AZUL, ms=4)
    for v in (20, 40, 60, 80, 100, 120):
        a2.axvline(v, color=GRID, lw=1, zorder=0)
    a2.set_ylim(-5, 108); a2.set_ylabel("acerto do\nEstágio 1 [%]")
    a2.set_xlabel("velocidade [km/h]"); a2.grid(True, alpha=.4)
    fig.tight_layout(); fig.savefig(FIG / "fig23_varredura_velocidade.png", dpi=200,
                                    bbox_inches="tight"); plt.close(fig)
    print(f"     -> fig23 | média grade {d.grade.mean():.2f} | contínuo {d.cont.mean():.2f}")


if __name__ == "__main__":
    fig_invariancia()
    fig_convergencia()
    fig_varredura()
    print("\nfiguras em", FIG)
