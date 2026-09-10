"""
=============================================================================
EXPERIMENTO CONTROLADO — de onde vem a divergencia?
=============================================================================
Reproduz a MESMA condicao (pista, velocidade, fator de saude, semente de via)
sob quatro parametrizacoes, para separar as causas possiveis:

  (a) TREINO      : dt = 0,001 s (fs 1000 Hz), Kv como esta no Python do TCC
  (b) Kv corrigido: dt = 0,001 s, Kv com k3*w/k4*w (como no MATLAB e no
                    codigo do professor)
  (c) dt do prof. : dt = 1/(10*v*nmax), Kv corrigido -> deve reproduzir o CSV
                    do professor
  (d) (c) reamostrado para 1000 Hz -> e o que o conversor entrega ao modelo

Se (c) reproduzir o CSV do professor, o entendimento do gerador dele esta
correto. A distancia entre (a) e (d) e o "domain gap" efetivo, e a comparacao
(a)x(b) versus (b)x(c) diz quanto vem do Kv e quanto vem do passo de tempo.
=============================================================================
"""
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
import DoE_Simulacoes as doe
from perfilestrada import perfilestrada
import gerar_dataset_mfcc as gm

ORIGEM = RAIZ / "HERBERT" / "VehicleSuspensionDamageClassification" / "dataset"


def build_matrices(k1, c1, corrigir_kv):
    """Igual a doe.build_matrices. O parametro `corrigir_kv` existia para
    aplicar k3*w/k4*w na linha 2 de Kv por fora; desde a correcao de
    DoE_Simulacoes.py (linha 141) a fonte ja esta certa e isto virou no-op,
    mantido apenas para nao quebrar chamadas existentes."""
    M, K, C = doe.build_matrices(k1, c1)
    if corrigir_kv:
        w = doe.w_veh
        K[1, 5] = doe.k3 * w
        K[1, 6] = doe.k4 * w
    return M, K, C


def simular(pista_cn, vel_kmh, saude_pct, dt, T, corrigir_kv, road_seed):
    vel = vel_kmh / 3.6
    degf = saude_pct / 100.0
    k1, c1 = doe.k1_nom * degf, doe.c1_nom * degf
    n_pts = int(round(T / dt))

    M, K, C = build_matrices(k1, c1, corrigir_kv)
    Fg = -doe.g * np.array([doe.mc, 0., 0., doe.m1, doe.m2, doe.m3, doe.m4, doe.ma,
                            doe.m9, doe.m10, doe.m11, doe.m12, doe.m13, doe.m14,
                            doe.m15, doe.m16, doe.m17, doe.m18, doe.m19, doe.m20])
    Ug = np.linalg.solve(K, Fg)
    Ke = np.zeros((doe.n_dof, 4))
    Ke[3, 0] = doe.kt1; Ke[4, 1] = doe.kt2; Ke[5, 2] = doe.kt3; Ke[6, 3] = doe.kt4

    Gn0 = (4 ** (pista_cn + 1)) * 1e-6
    tdef = (doe.a + doe.b) / vel
    Ub = perfilestrada(vel, doe.ww, doe.no0, Gn0, doe.nls, tdef, T, n_pts,
                       2*np.pi*vel*doe.nmin, 2*np.pi*vel*doe.nmax, seed=road_seed)

    alfa, beta = doe.alfa, doe.beta
    xt = np.zeros((doe.n_dof, n_pts)); vt = np.zeros_like(xt); at = np.zeros_like(xt)
    xt[:, 0] = Ug
    at[:, 0] = np.linalg.solve(M, Fg - C @ vt[:, 0] - K @ xt[:, 0])
    T1 = np.linalg.inv((1/(alfa*dt**2))*M + (beta/(alfa*dt))*C + K)

    for k in range(n_pts - 1):
        F = Fg + Ke @ Ub[:, k+1]
        xt[:, k+1] = T1 @ (F
            + M @ ((1/(alfa*dt**2))*xt[:, k] + (1/(alfa*dt))*vt[:, k]
                   + (1/(2*alfa)-1)*at[:, k])
            + C @ ((beta/(alfa*dt))*xt[:, k] + (beta/alfa-1)*vt[:, k]
                   + (beta/alfa-2)*(dt/2)*at[:, k]))
        at[:, k+1] = (1/(alfa*dt**2))*(xt[:, k+1]-xt[:, k]) - (1/(alfa*dt))*vt[:, k] \
                     - (1/(2*alfa)-1)*at[:, k]
        vt[:, k+1] = vt[:, k] + (1-beta)*dt*at[:, k] + beta*dt*at[:, k+1]
    return at[7, :]


def mfcc20(a8, fs):
    fp = int(round(gm.FRAME_S*fs)); hp = fp//2
    fb = gm.build_mel_filterbank(fp, fs)
    mf = gm.mfcc_frames(np.asarray(a8, float), fs, fb, fp, hp)
    return np.array([v for j in range(gm.N_MFCC)
                     for v in (mf[:, j].mean(), mf[:, j].std())])


def para_1000(sinal, fs):
    fr = Fraction(1000.0/fs).limit_denominator(5000)
    return resample_poly(sinal, fr.numerator, fr.denominator)


def rodar(pasta, arquivo, saude_pct):
    d = pd.read_csv(ORIGEM / pasta / arquivo)
    t = d["time_s"].to_numpy(float); a_prof = d["seat_vertical_acceleration_m_s2"].to_numpy(float)
    fs_prof = 1.0/np.diff(t).mean()
    pista = arquivo.split("road_")[1][0]
    cn = "ABCD".index(pista) + 1
    vel = float(arquivo.split("speed_")[1].replace("kmh.csv", ""))
    T_prof = 20.0
    dt_prof = 1.0/(10*(vel/3.6)*doe.nmax)

    print(f"\n{'='*74}\n  pista {pista} | {vel:.2f} km/h | saude {saude_pct:.2f} %")
    print(f"  professor: {len(a_prof)} amostras, fs={fs_prof:.1f} Hz, dt={1/fs_prof*1000:.3f} ms")
    print(f"  dt teorico 1/(10*v*nmax) = {dt_prof*1000:.3f} ms")
    print("="*74)

    a_c = simular(cn, vel, saude_pct, dt_prof, T_prof, True, road_seed=0)
    n = min(len(a_c), len(a_prof))
    num = np.linalg.norm(a_c[:n]-a_prof[:n]); den = np.linalg.norm(a_prof[:n])
    print(f"  (c) replica do professor (dt dele, Kv correto, semente 'default'):")
    print(f"      erro relativo contra o CSV dele: {100*num/den:.2f} %")
    print(f"      RMS  replica {a_c[:n].std():.4f}  |  professor {a_prof[:n].std():.4f}")

    a_a = simular(cn, vel, saude_pct, 0.001, T_prof, False, road_seed=0)
    a_b = simular(cn, vel, saude_pct, 0.001, T_prof, True, road_seed=0)
    a_d = para_1000(a_prof, fs_prof)

    m_a, m_b = mfcc20(a_a, 1000.), mfcc20(a_b, 1000.)
    m_d = mfcc20(a_d, 1000.)
    print(f"\n  RMS do sinal: (a) treino {a_a.std():.4f} | (b) Kv corrig {a_b.std():.4f} "
          f"| (d) professor reamostrado {a_d.std():.4f}")
    print(f"\n  distancia entre MFCC (norma L2 sobre os 20 atributos):")
    print(f"      (a) treino          x (b) so Kv corrigido : {np.linalg.norm(m_a-m_b):7.3f}")
    print(f"      (b) Kv corrigido    x (d) dt do professor : {np.linalg.norm(m_b-m_d):7.3f}")
    print(f"      (a) treino          x (d) professor       : {np.linalg.norm(m_a-m_d):7.3f}")
    print(f"\n  c0 (energia): treino {m_a[0]:7.2f} | Kv corrig {m_b[0]:7.2f} "
          f"| professor {m_d[0]:7.2f}")
    return dict(vel=vel, d_kv=np.linalg.norm(m_a-m_b), d_dt=np.linalg.norm(m_b-m_d),
                d_tot=np.linalg.norm(m_a-m_d))


if __name__ == "__main__":
    casos = [("damage_34pct_factor_0p66", 65.7803),
             ("damage_04pct_factor_0p96", 96.2066)]
    res = []
    for pasta, saude in casos:
        arqs = sorted((ORIGEM/pasta).glob("seat_accel_road_C_*.csv"))
        for a in [arqs[3], arqs[-1]]:      # uma baixa e uma alta velocidade
            res.append(rodar(pasta, a.name, saude))
    print("\n" + "="*74)
    print("  RESUMO — quanto cada causa contribui para a distancia no MFCC")
    print("="*74)
    print(f"  {'vel':>8} {'Kv':>9} {'passo dt':>10} {'total':>9}")
    for r in sorted(res, key=lambda x: x["vel"]):
        print(f"  {r['vel']:8.1f} {r['d_kv']:9.3f} {r['d_dt']:10.3f} {r['d_tot']:9.3f}")
