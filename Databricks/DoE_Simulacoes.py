"""
DoE — 144 Simulações por seed
TCC Gabriel S. Mozel | UFRGS

Gera dataset_ML.csv para cada seed de treino e teste.
Uso: python DoE_Simulacoes.py
"""

import os
import sys
import time
import numpy as np
import pandas as pd
from scipy.stats import kurtosis as scipy_kurtosis

# Garante que perfilestrada.py é encontrado mesmo quando o CWD não é o diretório do script
sys.path.insert(0, "/Workspace/Users/gabriel.silva.mozel@gmail.com/TCC---Gabriel-S-Mozel/Databricks")
from perfilestrada import perfilestrada

# =============================================================================
# Configurações
# =============================================================================
WORKSPACE  = "/Workspace/Users/gabriel.silva.mozel@gmail.com/TCC---Gabriel-S-Mozel/Databricks"
SIM_DIR    = f"{WORKSPACE}/dados/simulation"   # datasets gerados pelo DoE
LOG_DIR    = f"{WORKSPACE}/dados/log"           # doe_log.csv por seed
SAVE_NPZ   = False   # True = salva séries temporais brutas (~15 MB/sim)

os.makedirs(SIM_DIR, exist_ok=True)
os.makedirs(LOG_DIR,  exist_ok=True)

# =============================================================================
# Parâmetros da simulação
# =============================================================================
T_SIM      = 30.0
dt         = 0.001
fs         = 1.0 / dt
n_pts      = round(T_SIM / dt)
alfa       = 0.25
beta_nwm   = 0.5

n0    = 0.1
no0   = n0
ww    = 2.0
nmin  = 0.01
nmax  = 2.5
nls   = 500

win_s      = 1.0
stride_s   = 0.5
win_pts    = round(win_s / dt)
stride_pts = round(stride_s / dt)

pista_classes   = ["A", "B", "C", "D"]
pista_cn_map    = [1, 2, 3, 4]
velocidades_kmh = [20, 40, 60, 80, 100, 120]
degradacoes     = [100, 90, 80, 70, 60, 50]

feature_names = [
    "sim_id", "pista_cn", "vel_kmh", "deg_pct", "k1_Nm", "c1_Nsm",
    "rms_acc_chassi_win", "rms_acc_assento_win", "rms_acc_cerebro_win",
    "peak_acc_assento", "kurtosis_assento", "crest_assento",
    "transm_assento", "peak_rel_chassi",
]

# =============================================================================
# Parâmetros do veículo (Fedatto, 2019) — 20 GL
# =============================================================================
mc=2160.0; ma=25.0; m1=85.0; m2=60.0; m3=85.0; m4=60.0
Ix=946.0;  Iy=4140.0
a_geo=1.524; b_geo=1.156; l_geo=1.450
w_veh = l_geo / 2
xa=0.234; ya=0.375; g=9.810

ka=105000.0; k1_nom=87500.0; k2=51000.0; k3=87500.0; k4=51000.0
kt1=kt2=kt3=kt4=200000.0

ca=50.0; c1_nom=1937.5; c2=c3=c4=1937.5
ct1=ct2=ct3=ct4=0.0

m9=27.230; m10=5.906;  m11=0.454;  m12=1.362; m13=62.697
m14=5.470; m15=5.2970; m16=2.002;  m17=4.806; m18=1.084
m19=3.500; m20=1.500

k9=25016;  k10=877;   k11=877;   k12=877;  k13=877;   k1317=52621
k14=67542; k15=67542; k16=52621; k17=52621; k18=52621
k19=1800000; k20=156000

c9=370.8;  c10=292.3; c11=292.3; c12=292.3; c13=292.3; c1317=3581.6
c14=3581.6; c15=3581.6; c16=3581.6; c17=3581.6; c18=3581.6
c19=450.0; c20=340.0

n_dof = 20


# =============================================================================
# Funções auxiliares
# =============================================================================
def rms(x):
    return np.sqrt(np.mean(x ** 2))


def build_matrices(k1, c1):
    M_mat = np.diag([mc, Ix, Iy, m1, m2, m3, m4, ma,
                     m9, m10, m11, m12, m13, m14, m15,
                     m16, m17, m18, m19, m20])

    Kv = np.array([
        [k1+k2+k3+k4+ka, k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya, -k1*a_geo+k2*b_geo-k3*a_geo+k4*b_geo-ka*xa, -k1, -k2, -k3, -k4, -ka],
        [k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya, k1*w_veh**2+k2*w_veh**2+k3*w_veh**2+k4*w_veh**2+ka*ya**2, -k1*w_veh*a_geo+k2*w_veh*b_geo+k3*w_veh*a_geo-k4*w_veh*b_geo-ka*ya*xa, -k1*w_veh, -k2*w_veh, c3*w_veh, c4*w_veh, -ka*ya],
        [-k1*a_geo+k2*b_geo-k3*a_geo+k4*b_geo-ka*xa, -k1*w_veh*a_geo+k2*w_veh*b_geo+k3*w_veh*a_geo-k4*w_veh*b_geo-ka*ya*xa, k1*a_geo**2+k2*b_geo**2+k3*a_geo**2+k4*b_geo**2+ka*xa**2, k1*a_geo, -k2*b_geo, k3*a_geo, -k4*b_geo, ka*xa],
        [-k1, -k1*w_veh,  k1*a_geo, k1+kt1, 0,      0,      0,      0    ],
        [-k2, -k2*w_veh, -k2*b_geo, 0,      k2+kt2, 0,      0,      0    ],
        [-k3,  k3*w_veh,  k3*a_geo, 0,      0,      k3+kt3, 0,      0    ],
        [-k4,  k4*w_veh, -k4*b_geo, 0,      0,      0,      k4+kt4, 0    ],
        [-ka, -ka*ya,     ka*xa,    0,      0,      0,      0,      ka+k9],
    ])

    Kb = np.array([
        [ k16+k9+k10, -k10,     0,        0,             0,              0,     0,    -k16,     0,             0,        0,     0   ],
        [-k10,         k10+k11, -k11,      0,             0,              0,     0,     0,       0,             0,        0,     0   ],
        [ 0,          -k11,      k11+k12, -k12,           0,              0,     0,     0,       0,             0,        0,     0   ],
        [ 0,           0,       -k12,      k12+k13,      -k13,            0,     0,     0,       0,             0,        0,     0   ],
        [ 0,           0,        0,       -k13,           k14+k13+k1317, -k14,   0,     0,      -k1317,         0,        0,     0   ],
        [ 0,           0,        0,        0,            -k14,            k14+k15,-k15,  0,       0,             0,        0,     0   ],
        [ 0,           0,        0,        0,             0,             -k15,   k15,   0,        0,             0,        0,     0   ],
        [-k16,         0,        0,        0,             0,              0,     0,     k16+k17, -k17,           0,        0,     0   ],
        [ 0,           0,        0,        0,            -k1317,          0,     0,    -k17,     k1317+k17+k18, -k18,     0,     0   ],
        [ 0,           0,        0,        0,             0,              0,     0,     0,       -k18,           k18+k19, -k19,  0   ],
        [ 0,           0,        0,        0,             0,              0,     0,     0,        0,            -k19,     k19+k20,-k20],
        [ 0,           0,        0,        0,             0,              0,     0,     0,        0,             0,       -k20,  k20 ],
    ])

    K_mat = np.block([[Kv, np.zeros((8, 12))], [np.zeros((12, 8)), Kb]])
    K_mat[7, 8] = -k9
    K_mat[8, 7] = -k9

    Cv = np.array([
        [c1+c2+c3+c4+ca, c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya, -c1*a_geo+c2*b_geo-c3*a_geo+c4*b_geo-ca*xa, -c1, -c2, -c3, -c4, -ca],
        [c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya, c1*w_veh**2+c2*w_veh**2+c3*w_veh**2+c4*w_veh**2+ca*ya**2, -c1*w_veh*a_geo+c2*w_veh*b_geo+c3*w_veh*a_geo-c4*w_veh*b_geo-ca*ya*xa, -c1*w_veh, -c2*w_veh, c3*w_veh, c4*w_veh, -ca*ya],
        [-c1*a_geo+c2*b_geo-c3*a_geo+c4*b_geo-ca*xa, -c1*w_veh*a_geo+c2*w_veh*b_geo+c3*w_veh*a_geo-c4*w_veh*b_geo-ca*ya*xa, c1*a_geo**2+c2*b_geo**2+c3*a_geo**2+c4*b_geo**2+ca*xa**2, c1*a_geo, -c2*b_geo, c3*a_geo, -c4*b_geo, ca*xa],
        [-c1, -c1*w_veh,  c1*a_geo, c1+ct1, 0,      0,      0,      0    ],
        [-c2, -c2*w_veh, -c2*b_geo, 0,      c2+ct2, 0,      0,      0    ],
        [-c3,  c3*w_veh,  c3*a_geo, 0,      0,      c3+ct3, 0,      0    ],
        [-c4,  c4*w_veh, -c4*b_geo, 0,      0,      0,      c4+ct4, 0    ],
        [-ca, -ca*ya,     ca*xa,    0,      0,      0,      0,      ca+c9],
    ])

    Cb = np.array([
        [ c16+c9+c10, -c10,     0,        0,             0,              0,     0,    -c16,     0,             0,        0,     0   ],
        [-c10,         c10+c11, -c11,      0,             0,              0,     0,     0,       0,             0,        0,     0   ],
        [ 0,          -c11,      c11+c12, -c12,           0,              0,     0,     0,       0,             0,        0,     0   ],
        [ 0,           0,       -c12,      c12+c13,      -c13,            0,     0,     0,       0,             0,        0,     0   ],
        [ 0,           0,        0,       -c13,           c14+c13+c1317, -c14,   0,     0,      -c1317,         0,        0,     0   ],
        [ 0,           0,        0,        0,            -c14,            c14+c15,-c15,  0,       0,             0,        0,     0   ],
        [ 0,           0,        0,        0,             0,             -c15,   c15,   0,        0,             0,        0,     0   ],
        [-c16,         0,        0,        0,             0,              0,     0,     c16+c17, -c17,           0,        0,     0   ],
        [ 0,           0,        0,        0,            -c1317,          0,     0,    -c17,     c1317+c17+c18, -c18,     0,     0   ],
        [ 0,           0,        0,        0,             0,              0,     0,     0,       -c18,           c18+c19, -c19,  0   ],
        [ 0,           0,        0,        0,             0,              0,     0,     0,        0,            -c19,     c19+c20,-c20],
        [ 0,           0,        0,        0,             0,              0,     0,     0,        0,             0,       -c20,  c20 ],
    ])

    C_mat = np.block([[Cv, np.zeros((8, 12))], [np.zeros((12, 8)), Cb]])
    C_mat[7, 8] = -c9
    C_mat[8, 7] = -c9

    return M_mat, K_mat, C_mat


# =============================================================================
# Função principal do DoE
# =============================================================================
def run_doe(output_dir, seed_base, max_sims=None, sim_id_offset=0, save_npz=SAVE_NPZ):
    """
    Executa o DoE e salva dataset_ML.csv em output_dir.

    Parâmetros
    ----------
    output_dir    : caminho de saída (ex: '/tmp/tcc-mozel/resultados')
    seed_base     : seed base — cada sim usa seed = seed_base + sim_id
    max_sims      : limitar número de sims (None = todas as 144)
    sim_id_offset : deslocamento de sim_id para evitar colisão ao concatenar CSVs
    save_npz      : salvar séries temporais brutas em .npz (~15 MB por sim)
    """
    os.makedirs(output_dir, exist_ok=True)

    total_sims = len(pista_classes) * len(velocidades_kmh) * len(degradacoes)
    limite     = max_sims if max_sims is not None else total_sims

    print(f"\n{'='*65}")
    print(f"  DoE | output={output_dir}")
    print(f"  seed_base={seed_base} | {limite}/{total_sims} sims | save_npz={save_npz}")
    print(f"{'='*65}")

    t_inicio    = time.time()
    sim_id      = 0
    log_rows    = []
    all_rows_ml = []
    done        = False

    for ip, pista in enumerate(pista_classes):
        if done:
            break
        for iv, vel_kmh in enumerate(velocidades_kmh):
            if done:
                break
            for id_, deg_pct in enumerate(degradacoes):
                sim_id += 1
                if sim_id > limite:
                    done = True
                    break

                cn   = pista_cn_map[ip]
                vel  = vel_kmh / 3.6
                degf = deg_pct / 100.0
                k1   = k1_nom * degf
                c1   = c1_nom * degf
                sid  = sim_id + sim_id_offset

                print(f"  [{sim_id:3d}/{total_sims}] Pista={pista} | {vel_kmh:3d} km/h | "
                      f"deg={deg_pct:3d}%  ...", end="", flush=True)
                t0 = time.time()

                wmin_p = 2 * np.pi * vel * nmin
                wmax_p = 2 * np.pi * vel * nmax
                Gn0    = (4 ** (cn + 1)) * 1e-6
                tdef   = (a_geo + b_geo) / vel

                Ub  = perfilestrada(vel, ww, no0, Gn0, nls, tdef, T_SIM, n_pts,
                                    wmin_p, wmax_p, seed=seed_base + sim_id)
                Ubp = np.gradient(Ub, dt, axis=1)

                M_mat, K_mat, C_mat = build_matrices(k1, c1)

                Fg = -g * np.array([mc, 0., 0., m1, m2, m3, m4, ma,
                                    m9, m10, m11, m12, m13, m14, m15,
                                    m16, m17, m18, m19, m20])
                Ug = np.linalg.solve(K_mat, Fg)

                Ke = np.zeros((n_dof, 4))
                Ke[3, 0] = kt1; Ke[4, 1] = kt2; Ke[5, 2] = kt3; Ke[6, 3] = kt4

                xt = np.zeros((n_dof, n_pts))
                vt = np.zeros((n_dof, n_pts))
                at = np.zeros((n_dof, n_pts))
                F  = np.zeros((n_dof, n_pts))

                xt[:, 0] = Ug
                F[:, 0]  = Fg
                at[:, 0] = np.linalg.solve(M_mat,
                               F[:, 0] - C_mat @ vt[:, 0] - K_mat @ xt[:, 0])

                K_eff = (1.0/(alfa*dt**2))*M_mat + (beta_nwm/(alfa*dt))*C_mat + K_mat
                T1    = np.linalg.inv(K_eff)

                cm1 = 1.0 / (alfa * dt**2)
                cm2 = 1.0 / (alfa * dt)
                cm3 = 1.0 / (2.0 * alfa) - 1.0
                cc1 = beta_nwm / (alfa * dt)
                cc2 = beta_nwm / alfa - 1.0
                cc3 = (beta_nwm / alfa - 2.0) * (dt / 2.0)

                for i in range(n_pts - 1):
                    xi = xt[:, i]; vi = vt[:, i]; ai = at[:, i]
                    F[:, i+1] = Fg + Ke @ Ub[:, i+1]
                    rhs = (F[:, i+1]
                           + M_mat @ (cm1*xi + cm2*vi + cm3*ai)
                           + C_mat @ (cc1*xi + cc2*vi + cc3*ai))
                    xt[:, i+1] = T1 @ rhs
                    at[:, i+1] = cm1*(xt[:, i+1] - xi) - cm2*vi - cm3*ai
                    vt[:, i+1] = vi + (1 - beta_nwm)*dt*ai + beta_nwm*dt*at[:, i+1]

                a_chass = at[0, :]
                a_seat  = at[7, :]
                a_brain = at[19, :]

                idx = 0
                while (idx + win_pts) <= n_pts:
                    seg_c = a_chass[idx: idx + win_pts]
                    seg_s = a_seat[idx: idx + win_pts]
                    seg_b = a_brain[idx: idx + win_pts]

                    rms_c   = rms(seg_c)
                    rms_s   = rms(seg_s)
                    rms_b   = rms(seg_b)
                    pk_s    = float(np.max(np.abs(seg_s)))
                    kurt_s  = float(scipy_kurtosis(seg_s, fisher=False))
                    crest_s = pk_s / (rms_s + 1e-12)
                    transm  = rms_s / (rms_c + 1e-12)
                    pk_rel  = pk_s / (rms_c + 1e-12)

                    all_rows_ml.append([sid, cn, vel_kmh, deg_pct, k1, c1,
                                        rms_c, rms_s, rms_b, pk_s,
                                        kurt_s, crest_s, transm, pk_rel])
                    idx += stride_pts

                if save_npz:
                    xfloor = xt[0, :] + ya*xt[2, :] - xa*xt[1, :]
                    afloor = np.gradient(np.gradient(xfloor, dt), dt)
                    fname  = os.path.join(output_dir,
                        f"sim_{sim_id:03d}_pista{pista}_vel{vel_kmh:03d}_deg{deg_pct:03d}.npz")
                    np.savez_compressed(fname,
                        sim_id=sim_id, pista=pista, cn=cn, vel_kmh=vel_kmh,
                        deg_pct=deg_pct, degf=degf, k1=k1, c1=c1,
                        k1_nom=k1_nom, c1_nom=c1_nom, vel=vel,
                        dt=dt, fs=fs, n_pts=n_pts, T=T_SIM,
                        at=at, vt=vt, xt=xt, Ub=Ub, Ubp=Ubp, afloor=afloor)

                log_rows.append({
                    "sim_id": sid, "pista": pista,
                    "velocidade_kmh": vel_kmh, "degradacao_pct": deg_pct,
                    "k1_Nm": k1, "c1_Nsm": c1, "cn": cn,
                    "rms_acc_chassi": rms(a_chass),
                    "rms_acc_assento": rms(a_seat),
                    "rms_acc_cerebro": rms(a_brain),
                })

                print(f"  OK ({time.time()-t0:.1f}s)")

    log_fname = f"doe_log_seed{seed_base}.csv"
    pd.DataFrame(log_rows).to_csv(os.path.join(LOG_DIR, log_fname), index=False)

    df_ml = pd.DataFrame(all_rows_ml, columns=feature_names)
    df_ml.to_csv(os.path.join(output_dir, "dataset_ML.csv"), index=False)

    t_total = time.time() - t_inicio
    print(f"\n{'='*65}")
    print(f"  CONCLUÍDO: {sim_id} sims | {len(df_ml)} janelas | {t_total/60:.1f} min")
    print(f"  {output_dir}/dataset_ML.csv")
    print(f"  {LOG_DIR}/{log_fname}")
    print(f"{'='*65}\n")
    return df_ml


# =============================================================================
# Execução
# =============================================================================
if __name__ == "__main__":
    # Treino: 3 seeds com sim_id offsets para evitar colisão ao concatenar
    run_doe(f"{SIM_DIR}/resultados",    seed_base=1,  sim_id_offset=0)
    run_doe(f"{SIM_DIR}/resultados_15", seed_base=15, sim_id_offset=1000)
    run_doe(f"{SIM_DIR}/resultados_35", seed_base=35, sim_id_offset=2000)

    # Teste independente: 5 seeds sem offset (datasets avaliados separadamente)
    for seed in [10, 20, 30, 40, 50]:
        run_doe(f"{SIM_DIR}/resultados_{seed}", seed_base=seed)
