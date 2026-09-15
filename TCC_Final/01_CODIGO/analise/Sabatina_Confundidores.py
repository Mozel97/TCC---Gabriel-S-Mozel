"""
=============================================================================
SABATINA — FATORES NAO CONTROLADOS E VALIDADE DO MODELO LINEAR
=============================================================================
Estimativas que respondem com numero aos ataques da sabatina simulada de 15/09
(04_DIARIO/2026-09-15_sabatina_banca_perguntas_respostas_referencias.md).

Blocos:
  modal  frequencias e zeta dos modos 2, 4 e 8 com degradacao em k e c juntos,
         so em k e so em c; modo 2 com ocupante de 60, 91,3 e 110 kg; atitude
         estatica da carroceria com a mola da roda 1 enfraquecida
  dlc    coeficiente de carga dinamica do pneu DE e curso 3-sigma da suspensao,
         no dominio da frequencia (classes A-D, 40/80/120 km/h, saude 100 e 50 %)
  sim    simulacao no tempo + diagnostico pelos modelos final e generico:
         base, so k, so c, ocupante 60/110 kg, pneu -20 %, carga +150 kg,
         buraco de 3 cm x 1 m e montagem do celular (filtro de 4 e 6 Hz)
  extra  erro de ganho do sensor (+-3 e +-5 %), celular sobre espuma (25 Hz) e
         velocidade informada com erro de +-5 km/h
  via    rugosidade entre as classes B e C (cn = 2,25; 2,5; 2,75 na Eq. 7),
         que o treino, com quatro niveis discretos, nunca viu

Condicao comum: vias B e C, 80 km/h, sementes 940 001 a 940 003 (fora de todo
treino). Seis registros por celula — estimativa de ordem de grandeza, nao
caracterizacao.

Saidas: 03_RESULTADOS/metricas/sabatina_*.csv
Uso:    python Sabatina_Confundidores.py              (todos os blocos, ~7 min)
        python Sabatina_Confundidores.py modal dlc    (so os blocos pedidos)
=============================================================================
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal
from scipy.stats import norm

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent
FINAL = COD.parent
for p in (COD / "simulacao", COD / "features", FINAL / "06_EXEMPLOS"):
    sys.path.insert(0, str(p))
import DoE_Simulacoes as doe
import diagnosticar as dg
from perfilestrada import perfilestrada

METR = FINAL / "03_RESULTADOS" / "metricas"
BODY = ["m9", "m10", "m11", "m12", "m13", "m14", "m15", "m16", "m17", "m18", "m19", "m20"]
BODY0 = {n: getattr(doe, n) for n in BODY}
MC0, KT0 = doe.mc, doe.kt1
VEL = 80.0
VIAS = ("B", "C")
SEMENTES = (940_001, 940_002, 940_003)


def ajustar(occ_kg=None, kt_fator=1.0, carga_kg=0.0):
    """Altera os parametros globais do simulador; sem argumentos, restaura."""
    s = 1.0 if occ_kg is None else occ_kg / sum(BODY0.values())
    for n in BODY:
        setattr(doe, n, BODY0[n] * s)
    doe.mc = MC0 + carga_kg
    doe.kt1 = doe.kt2 = doe.kt3 = doe.kt4 = KT0 * kt_fator


def matrizes(kf, cf):
    return doe.build_matrices(doe.k1_nom * kf, doe.c1_nom * cf)


def peso():
    return -doe.g * np.array([doe.mc, 0, 0, doe.m1, doe.m2, doe.m3, doe.m4, doe.ma]
                             + [getattr(doe, n) for n in BODY])


def modos_nd(kf, cf):
    M, K, _ = matrizes(kf, cf)
    return np.sqrt(np.sort(np.linalg.eigvals(np.linalg.solve(M, K)).real)) / (2 * np.pi)


def modos_amort(kf, cf):
    """Frequencia e zeta pelos autovalores de estado, ordenados por |lambda|.
    A correspondencia por ordem com os modos nao amortecidos e aproximada."""
    M, K, C = matrizes(kf, cf)
    n = M.shape[0]
    Mi = np.linalg.inv(M)
    lam = np.linalg.eigvals(np.block([[np.zeros((n, n)), np.eye(n)], [-Mi @ K, -Mi @ C]]))
    lam = lam[lam.imag > 1e-6]
    o = np.argsort(np.abs(lam))
    return np.abs(lam[o]) / (2 * np.pi), -lam[o].real / np.abs(lam[o])


def simular(pista_idx, vel_kmh, kf, cf, seed, buraco=False, cn=None):
    """Mesma fisica de gerar_dataset_mfcc.simular, com k1 e c1 independentes,
    um buraco opcional (3 cm x 1 m, cossenoide) na trilha da roda 1 aos 12 s e
    classe de via continua opcional (cn da Eq. 7)."""
    cn = doe.pista_cn[pista_idx] if cn is None else cn
    vel = vel_kmh / 3.6
    M, K, C = matrizes(kf, cf)
    Fg = peso()
    Ug = np.linalg.solve(K, Fg)
    Ke = np.zeros((20, 4))
    Ke[3, 0] = doe.kt1; Ke[4, 1] = doe.kt2; Ke[5, 2] = doe.kt3; Ke[6, 3] = doe.kt4
    tdef = (doe.a + doe.b) / vel
    Ub = np.array(perfilestrada(vel, doe.ww, doe.no0, (4 ** (cn + 1)) * 1e-6, doe.nls, tdef,
                                doe.T, doe.n_pts, 2 * np.pi * vel * doe.nmin,
                                2 * np.pi * vel * doe.nmax, seed=seed), float, copy=True)
    n, dt, al, be = doe.n_pts, doe.dt, doe.alfa, doe.beta
    if buraco:
        nb = int(round(1.0 / vel / dt))
        forma = -0.03 * 0.5 * (1 - np.cos(2 * np.pi * np.arange(nb) / nb))
        i0 = int(round(12.0 / dt))
        i1 = i0 + int(round(tdef / dt))
        Ub[0, i0:i0 + nb] += forma
        Ub[1, i1:i1 + nb] += forma
    x = np.zeros((20, n)); v = np.zeros((20, n)); a = np.zeros((20, n))
    x[:, 0] = Ug
    a[:, 0] = np.linalg.solve(M, Fg - K @ Ug)
    T1 = np.linalg.inv((1 / (al * dt**2)) * M + (be / (al * dt)) * C + K)
    cm1, cm2, cm3 = 1 / (al * dt**2), 1 / (al * dt), 1 / (2 * al) - 1
    cc1, cc2, cc3 = be / (al * dt), be / al - 1, (be / al - 2) * dt / 2
    for i in range(n - 1):
        xi, vi, ai = x[:, i], v[:, i], a[:, i]
        rhs = Fg + Ke @ Ub[:, i + 1] + M @ (cm1 * xi + cm2 * vi + cm3 * ai) \
            + C @ (cc1 * xi + cc2 * vi + cc3 * ai)
        x[:, i + 1] = T1 @ rhs
        a[:, i + 1] = cm1 * (x[:, i + 1] - xi) - cm2 * vi - cm3 * ai
        v[:, i + 1] = vi + (1 - be) * dt * ai + be * dt * a[:, i + 1]
    return a[7]


def montagem(a8, fn, zeta, fs=1000.0):
    """Sensor sobre suporte complacente: transmissibilidade de base de 2a ordem."""
    wn = 2 * np.pi * fn
    b, a = signal.bilinear([2 * zeta * wn, wn**2], [1, 2 * zeta * wn, wn**2], fs)
    return signal.lfilter(b, a, a8)


def diagnosticar(x, vel, mods):
    out = {}
    for mk, m in mods.items():
        pista, _, pred = dg.prever(dg.atributos(x, 1000.0, mk), vel, m)
        out[mk] = (pista, pred)
    return out


# -----------------------------------------------------------------------------
def bloco_modal():
    linhas = []
    for nome, kf, cf in [("base", 1, 1), ("k e c, d=0,5", .5, .5),
                         ("so k, d=0,5", .5, 1), ("so c, d=0,5", 1, .5)]:
        fnd = modos_nd(kf, cf)
        fa, z = modos_amort(kf, cf)
        for m in (2, 4, 8):
            linhas.append(dict(caso=nome, modo=m, f_nd_hz=fnd[m - 1],
                               zeta_aprox=z[m - 1] if m == 2 else np.nan))
    for occ in (60.0, 91.3, 110.0):
        ajustar(occ_kg=occ)
        for d in (1.0, 0.5):
            linhas.append(dict(caso=f"ocupante {occ:g} kg, d={d:g}", modo=2,
                               f_nd_hz=modos_nd(d, d)[1], zeta_aprox=np.nan))
    ajustar()
    t = pd.DataFrame(linhas)
    t.to_csv(METR / "sabatina_modal.csv", index=False, float_format="%.4f")
    print(t.round(4).to_string())

    est = []
    for kf in (1.0, 0.75, 0.5):
        M, K, _ = matrizes(kf, 1.0)
        U = np.linalg.solve(K, peso())
        est.append(dict(k1_fator=kf, heave_mm=U[0] * 1e3, rolagem_graus=np.degrees(U[1]),
                        arfagem_graus=np.degrees(U[2]), assento_mm=U[7] * 1e3,
                        carga_pneu_DE_N=-doe.kt1 * U[3]))
    t = pd.DataFrame(est)
    t.to_csv(METR / "sabatina_atitude_estatica.csv", index=False, float_format="%.4f")
    print(t.round(4).to_string())


def bloco_dlc():
    f = np.linspace(0.05, 60, 12000); df = f[1] - f[0]; w = 2 * np.pi * f
    ctf = 0.2
    e0 = np.array([1, 0, 0, 0])
    trk = np.array([0, 0, 1, 1])
    linhas = []
    for d in (1.0, 0.5):
        M, K, C = matrizes(d, d)
        Ke = np.zeros((20, 4)); Ke[3, 0] = Ke[4, 1] = Ke[5, 2] = Ke[6, 3] = doe.kt1
        Fest = -doe.kt1 * np.linalg.solve(K, peso())[3]
        H = np.array([np.linalg.solve(K - wi**2 * M + 1j * wi * C, Ke) for wi in w])
        for cn, cl in zip((1, 2, 3, 4), "ABCD"):
            for vk in (40, 80, 120):
                V = vk / 3.6; n = f / V
                Gf = np.where((n >= doe.nmin) & (n <= doe.nmax),
                              4 ** (cn + 1) * 1e-6 * (n / doe.n0) ** -doe.ww / V, 0.0)
                gam = ctf**2 / (ctf**2 + n**2)
                tau = np.array([0, 1, 0, 1]) * (doe.a + doe.b) / V
                s2F = s2S = s2A = 0.0
                for k in np.nonzero(Gf)[0]:
                    c = np.where(trk[:, None] == trk[None, :], 1.0, gam[k])
                    Suu = Gf[k] * c * np.exp(-1j * w[k] * (tau[:, None] - tau[None, :]))
                    hF = doe.kt1 * (e0 - H[k, 3, :])
                    hS = H[k, 3, :] - H[k, 0, :] - doe.w_veh * H[k, 1, :] + doe.a * H[k, 2, :]
                    hA = -w[k]**2 * H[k, 7, :]
                    s2F += np.real(hF @ Suu @ hF.conj()) * df
                    s2S += np.real(hS @ Suu @ hS.conj()) * df
                    s2A += np.real(hA @ Suu @ hA.conj()) * df
                dlc = np.sqrt(s2F) / Fest
                linhas.append(dict(saude=d, via=cl, vel_kmh=vk, carga_estatica_N=Fest, DLC=dlc,
                                   p_tracao_pct=100 * norm.cdf(-1 / dlc),
                                   curso_3sigma_mm=3e3 * np.sqrt(s2S), rms_assento=np.sqrt(s2A)))
    t = pd.DataFrame(linhas)
    t.to_csv(METR / "sabatina_dlc.csv", index=False, float_format="%.4f")
    print(t.round(3).to_string())


CASOS = [  # nome, saudes, k1(d), c1(d), ajuste do simulador
    ("base", (100, 75, 50), lambda d: d, lambda d: d, {}),
    ("so_k", (75, 50), lambda d: d, lambda d: 1.0, {}),
    ("so_c", (75, 50), lambda d: 1.0, lambda d: d, {}),
    ("ocup_60kg", (100, 75, 50), lambda d: d, lambda d: d, dict(occ_kg=60)),
    ("ocup_110kg", (100, 75, 50), lambda d: d, lambda d: d, dict(occ_kg=110)),
    ("pneu_-20pct", (100, 75, 50), lambda d: d, lambda d: d, dict(kt_fator=0.8)),
    ("carga_+150kg", (100, 75, 50), lambda d: d, lambda d: d, dict(carga_kg=150)),
    ("buraco", (100, 75, 50), lambda d: d, lambda d: d, {}),
]
MONT = [("montagem_6Hz_Q3", 6.0, 0.15), ("montagem_4Hz_Q2", 4.0, 0.25)]


def resumir(t, nome):
    t["erro"] = (t.pred - t.saude).abs()
    t["vies"] = t.pred - t.saude
    t.to_csv(METR / f"{nome}.csv", index=False, float_format="%.4f")
    r = t.groupby(["caso", "modelo", "saude"]).agg(pred=("pred", "mean"), vies=("vies", "mean"),
                                                   erro=("erro", "mean"), via_ok=("via_ok", "mean"),
                                                   rms=("rms", "mean"))
    r.round(3).to_csv(METR / f"{nome}_resumo.csv")
    print(r.round(2).to_string())


def bloco_sim(mods):
    linhas = []
    for via in VIAS:
        for sd in SEMENTES:
            for nome, saudes, kfn, cfn, aj in CASOS:
                ajustar(**aj)
                for s in saudes:
                    d = s / 100
                    a8 = simular("ABCD".index(via), VEL, kfn(d), cfn(d), sd, buraco=(nome == "buraco"))
                    sinais = [(nome, a8)]
                    if nome == "base":
                        sinais += [(mn, montagem(a8, fn, z)) for mn, fn, z in MONT]
                    for cn, x in sinais:
                        for mk, (pista, pred) in diagnosticar(x, VEL, mods).items():
                            linhas.append(dict(caso=cn, via=via, semente=sd, saude=s, modelo=mk,
                                               via_ok=int(pista == "ABCD".index(via) + 1), pred=pred,
                                               rms=np.sqrt(np.mean(x[5000:] ** 2))))
                print(via, sd, nome, flush=True)
    ajustar()
    resumir(pd.DataFrame(linhas), "sabatina_confundidores")


def bloco_extra(mods):
    linhas = []
    for via in VIAS:
        for sd in SEMENTES:
            for s in (100, 75, 50):
                a8 = simular("ABCD".index(via), VEL, s / 100, s / 100, sd)
                casos = [("ref", a8, VEL), ("ganho_+3pct", 1.03 * a8, VEL),
                         ("ganho_-3pct", 0.97 * a8, VEL), ("ganho_+5pct", 1.05 * a8, VEL),
                         ("ganho_-5pct", 0.95 * a8, VEL),
                         ("espuma_25Hz_zeta0.1", montagem(a8, 25.0, 0.10), VEL),
                         ("vel_informada_75", a8, 75.0), ("vel_informada_85", a8, 85.0)]
                for nome, x, v in casos:
                    for mk, (pista, pred) in diagnosticar(x, v, mods).items():
                        linhas.append(dict(caso=nome, via=via, semente=sd, saude=s, modelo=mk,
                                           via_ok=int(pista == "ABCD".index(via) + 1), pred=pred,
                                           rms=np.sqrt(np.mean(x[5000:] ** 2))))
            print(via, sd, "extra", flush=True)
    resumir(pd.DataFrame(linhas), "sabatina_extra")


def bloco_via(mods):
    linhas = []
    for cn in (2.25, 2.5, 2.75):
        for sd in SEMENTES:
            for s in (100, 75, 50):
                a8 = simular(0, VEL, s / 100, s / 100, sd, cn=cn)
                for mk, (pista, pred) in diagnosticar(a8, VEL, mods).items():
                    linhas.append(dict(caso=f"cn_{cn:g}", via="B/C", semente=sd, saude=s, modelo=mk,
                                       via_ok=np.nan, via_pred="ABCD"[pista - 1], pred=pred,
                                       rms=np.sqrt(np.mean(a8[5000:] ** 2))))
            print("via", cn, sd, flush=True)
    t = pd.DataFrame(linhas)
    t["erro"] = (t.pred - t.saude).abs()
    t["vies"] = t.pred - t.saude
    t.to_csv(METR / "sabatina_via_intermediaria.csv", index=False, float_format="%.4f")
    r = t.groupby(["caso", "modelo", "saude"]).agg(pred=("pred", "mean"), vies=("vies", "mean"),
                                                   erro=("erro", "mean"), rms=("rms", "mean"),
                                                   via_pred=("via_pred", lambda v: "".join(sorted(v))))
    r.round(3).to_csv(METR / "sabatina_via_intermediaria_resumo.csv")
    print(r.round(2).to_string())


def main():
    pedidos = set(sys.argv[1:]) or {"modal", "dlc", "sim", "extra", "via"}
    if "modal" in pedidos:
        bloco_modal()
    if "dlc" in pedidos:
        bloco_dlc()
    if pedidos & {"sim", "extra", "via"}:
        mods = {k: dg.carregar_modelo(k) for k in ("final", "generico")}
        if "sim" in pedidos:
            bloco_sim(mods)
        if "extra" in pedidos:
            bloco_extra(mods)
        if "via" in pedidos:
            bloco_via(mods)


if __name__ == "__main__":
    main()
