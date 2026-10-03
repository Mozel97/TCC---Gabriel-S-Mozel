"""
PLANO DE EXPERIMENTOS (DoE) - 144 SIMULAÇÕES
TCC - Análises de Vibrações com Machine Learning e Big Data
Dinâmica Vertical Veicular com Biodinâmica (20 GL)

Variáveis do DoE:
  - Classe da Pista ISO 8608 : A, B, C, D            (4 níveis)
  - Velocidade do Veículo    : 20..120 km/h           (6 níveis)
  - Degradação (K e C)       : 100, 90, 80, 70, 60, 50 %  (6 níveis)
  TOTAL: 4 × 6 × 6 = 144 simulações

Saída principal (rng_seed_base=1):
  - resultados/          — dados de treino/val/teste dos modelos
Saída de testes extras (seeds 10, 20, 30, 40, 50):
  - dados/resultados_10/ — conjunto de teste independente com seed 10
  - dados/resultados_20/ — ...
  - dados/resultados_30/
  - dados/resultados_40/
  - dados/resultados_50/
"""

import os
import time
import numpy as np
import pandas as pd
from scipy.io import savemat, loadmat
from scipy.stats import kurtosis as scipy_kurtosis

from perfilestrada import perfilestrada

# =============================================================================
# 0. CONFIGURAÇÕES DO DoE
# =============================================================================

# --- Níveis do DoE ---
pista_classes   = ["A", "B", "C", "D"]
pista_cn        = [1, 2, 3, 4]              # 1=A, 2=B, 3=C, 4=D
velocidades_kmh = [20, 40, 60, 80, 100, 120]
degradacoes     = [100, 90, 80, 70, 60, 50]  # % de saúde

# --- Parâmetros fixos da simulação ---
T    = 30.0    # Tempo de simulação [s]
dt   = 0.001   # Passo de tempo fixo [s]  =>  fs = 1000 Hz
fs   = 1.0 / dt
n_pts = round(T / dt)   # 30 000 pontos
alfa  = 0.25   # Newmark beta (α)
beta  = 0.5    # Newmark gamma (β)

# Seed base padrão (dados de treinamento)
rng_seed_base = 1

# Parâmetros da pista ISO 8608
n0   = 0.1    # Frequência espacial de referência [ciclo/m]
no0  = n0
ww   = 2.0    # Expoente da PSD
nmin = 0.01   # Frequência espacial mínima [ciclo/m]
nmax = 2.5    # Frequência espacial máxima [ciclo/m]
nls  = 500    # Número de linhas espectrais

# Janelamento para dataset ML
win_s    = 1.0    # duração da janela [s]
stride_s = 0.5   # passo do janelamento [s]
win_pts    = round(win_s / dt)
stride_pts = round(stride_s / dt)

feature_names = [
    "sim_id", "pista_cn", "vel_kmh", "deg_pct", "k1_Nm", "c1_Nsm",
    "rms_acc_chassi_win", "rms_acc_assento_win", "rms_acc_cerebro_win",
    "peak_acc_assento", "kurtosis_assento", "crest_assento",
    "transm_assento",
    "peak_rel_chassi",   # peak_assento / rms_chassi — adimensional
]

# =============================================================================
# 1. PARÂMETROS FIXOS DO VEÍCULO (Fedatto, 2019)
# =============================================================================
n_dof = 20

# --- Massas ---
mc = 2160.0
ma =   25.0
m1 =   85.0
m2 =   60.0
m3 =   85.0
m4 =   60.0

# --- Inércias e Geometria ---
Ix =  946.0
Iy = 4140.0
a  =  1.524
b  =  1.156
l  =  1.450
w_veh = l / 2
xa =  0.234
ya =  0.375
g  =  9.810

# --- Rigidez nominal ---
ka     = 105000.0
k1_nom =  87500.0
k2     =  51000.0
k3     =  87500.0
k4     =  51000.0
kt1 = kt2 = kt3 = kt4 = 200000.0

# --- Amortecimento nominal ---
ca     =    50.0
c1_nom =  1937.5
c2 = c3 = c4 = 1937.5
ct1 = ct2 = ct3 = ct4 = 0.0

# --- Modelo Biodinâmico (13 GL, DOFs 9–20) ---
m9=27.230; m10=5.906;  m11=0.454;  m12=1.362; m13=32.697
m14=5.470; m15=5.2970; m16=2.002;  m17=4.806; m18=1.084
m19=3.500; m20=1.500

k9=25016;  k10=877;    k11=877;    k12=877;   k13=877;    k1317=52621
k14=67542; k15=67542;  k16=52621;  k17=52621; k18=52621
k19=1800000; k20=156000

c9=370.8;  c10=292.3;  c11=292.3;  c12=292.3; c13=292.3;  c1317=3581.6
c14=3581.6; c15=3581.6; c16=3581.6; c17=3581.6; c18=3581.6
c19=450.0; c20=340.0


# =============================================================================
# Funções auxiliares
# =============================================================================
def rms(x):
    return np.sqrt(np.mean(x ** 2))


def build_matrices(k1, c1):
    """Monta M, K e C para os parâmetros de suspensão fornecidos."""
    M_mat = np.diag([mc, Ix, Iy, m1, m2, m3, m4, ma,
                     m9, m10, m11, m12, m13, m14, m15,
                     m16, m17, m18, m19, m20])

    Kv = np.array([
        [k1+k2+k3+k4+ka,           k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya,   -k1*a+k2*b-k3*a+k4*b-ka*xa,  -k1,     -k2,     -k3,     -k4,     -ka    ],
        [k1*w_veh+k2*w_veh-k3*w_veh-k4*w_veh+ka*ya, k1*w_veh**2+k2*w_veh**2+k3*w_veh**2+k4*w_veh**2+ka*ya**2, -k1*w_veh*a+k2*w_veh*b+k3*w_veh*a-k4*w_veh*b-ka*ya*xa, -k1*w_veh, -k2*w_veh,  k3*w_veh,  k4*w_veh, -ka*ya ],
        [-k1*a+k2*b-k3*a+k4*b-ka*xa, -k1*w_veh*a+k2*w_veh*b+k3*w_veh*a-k4*w_veh*b-ka*ya*xa, k1*a**2+k2*b**2+k3*a**2+k4*b**2+ka*xa**2,  k1*a, -k2*b,  k3*a, -k4*b,  ka*xa ],
        [-k1, -k1*w_veh,  k1*a,   k1+kt1, 0,       0,       0,       0     ],
        [-k2, -k2*w_veh, -k2*b,   0,       k2+kt2,  0,       0,       0     ],
        [-k3,  k3*w_veh,  k3*a,   0,       0,       k3+kt3,  0,       0     ],
        [-k4,  k4*w_veh, -k4*b,   0,       0,       0,       k4+kt4,  0     ],
        [-ka, -ka*ya,     ka*xa,   0,       0,       0,       0,       ka+k9 ],
    ])

    Kb = np.array([
        [ k16+k9+k10, -k10,      0,         0,              0,                0,      0,    -k16,      0,               0,         0,      0    ],
        [-k10,         k10+k11,  -k11,       0,              0,                0,      0,     0,        0,               0,         0,      0    ],
        [ 0,          -k11,       k11+k12,  -k12,            0,                0,      0,     0,        0,               0,         0,      0    ],
        [ 0,           0,        -k12,       k12+k13,       -k13,              0,      0,     0,        0,               0,         0,      0    ],
        [ 0,           0,         0,        -k13,            k14+k13+k1317,   -k14,   0,     0,       -k1317,            0,         0,      0    ],
        [ 0,           0,         0,         0,             -k14,              k14+k15,-k15,  0,        0,               0,         0,      0    ],
        [ 0,           0,         0,         0,              0,               -k15,   k15,   0,         0,               0,         0,      0    ],
        [-k16,         0,         0,         0,              0,                0,      0,     k16+k17, -k17,             0,         0,      0    ],
        [ 0,           0,         0,         0,             -k1317,            0,      0,    -k17,      k1317+k17+k18,  -k18,      0,      0    ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,        -k18,            k18+k19,  -k19,   0    ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,             -k19,       k19+k20,-k20 ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,              0,         -k20,   k20  ],
    ])

    K_mat = np.block([[Kv, np.zeros((8, 12))],
                      [np.zeros((12, 8)), Kb]])
    K_mat[7, 8] = -k9
    K_mat[8, 7] = -k9

    Cv = np.array([
        [c1+c2+c3+c4+ca,           c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya,   -c1*a+c2*b-c3*a+c4*b-ca*xa,  -c1,     -c2,     -c3,     -c4,     -ca    ],
        [c1*w_veh+c2*w_veh-c3*w_veh-c4*w_veh+ca*ya, c1*w_veh**2+c2*w_veh**2+c3*w_veh**2+c4*w_veh**2+ca*ya**2, -c1*w_veh*a+c2*w_veh*b+c3*w_veh*a-c4*w_veh*b-ca*ya*xa, -c1*w_veh, -c2*w_veh,  c3*w_veh,  c4*w_veh, -ca*ya ],
        [-c1*a+c2*b-c3*a+c4*b-ca*xa, -c1*w_veh*a+c2*w_veh*b+c3*w_veh*a-c4*w_veh*b-ca*ya*xa, c1*a**2+c2*b**2+c3*a**2+c4*b**2+ca*xa**2,  c1*a, -c2*b,  c3*a, -c4*b,  ca*xa ],
        [-c1, -c1*w_veh,  c1*a,   c1+ct1, 0,       0,       0,       0     ],
        [-c2, -c2*w_veh, -c2*b,   0,       c2+ct2,  0,       0,       0     ],
        [-c3,  c3*w_veh,  c3*a,   0,       0,       c3+ct3,  0,       0     ],
        [-c4,  c4*w_veh, -c4*b,   0,       0,       0,       c4+ct4,  0     ],
        [-ca, -ca*ya,     ca*xa,   0,       0,       0,       0,       ca+c9 ],
    ])

    Cb = np.array([
        [ c16+c9+c10, -c10,      0,         0,              0,                0,      0,    -c16,      0,               0,         0,      0    ],
        [-c10,         c10+c11,  -c11,       0,              0,                0,      0,     0,        0,               0,         0,      0    ],
        [ 0,          -c11,       c11+c12,  -c12,            0,                0,      0,     0,        0,               0,         0,      0    ],
        [ 0,           0,        -c12,       c12+c13,       -c13,              0,      0,     0,        0,               0,         0,      0    ],
        [ 0,           0,         0,        -c13,            c14+c13+c1317,   -c14,   0,     0,       -c1317,            0,         0,      0    ],
        [ 0,           0,         0,         0,             -c14,              c14+c15,-c15,  0,        0,               0,         0,      0    ],
        [ 0,           0,         0,         0,              0,               -c15,   c15,   0,         0,               0,         0,      0    ],
        [-c16,         0,         0,         0,              0,                0,      0,     c16+c17, -c17,             0,         0,      0    ],
        [ 0,           0,         0,         0,             -c1317,            0,      0,    -c17,      c1317+c17+c18,  -c18,      0,      0    ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,        -c18,            c18+c19,  -c19,   0    ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,             -c19,       c19+c20,-c20 ],
        [ 0,           0,         0,         0,              0,                0,      0,     0,         0,              0,         -c20,   c20  ],
    ])

    C_mat = np.block([[Cv, np.zeros((8, 12))],
                      [np.zeros((12, 8)), Cb]])
    C_mat[7, 8] = -c9
    C_mat[8, 7] = -c9

    return M_mat, K_mat, C_mat


# =============================================================================
# 2. FUNÇÃO PRINCIPAL DoE
# =============================================================================
def run_doe(output_dir, seed_base, max_sims=None, sim_id_offset=0, seed_group_size=1):
    """
    Executa o DoE salvando resultados em output_dir.
    seed_base     : inteiro base para seed de cada sim (seed = seed_base + sim_id).
    max_sims      : limite de simulações a rodar (None = todas as 144).
    sim_id_offset : deslocamento aplicado ao sim_id salvo no CSV, para evitar
                    colisão ao concatenar datasets de seeds diferentes.
    seed_group_size : quantas sim_id consecutivas compartilham o mesmo seed de
                    perfil de pista (default 1 = uma semente por simulação).
                    degradacoes é o laço mais interno (ver Seção 2), logo
                    seed_group_size=len(degradacoes) faz as 6 simulações de
                    um mesmo (pista, vel) — uma por grau de degradação —
                    usarem o MESMO perfil de via, isolando o efeito da
                    degradação do ruído de sortear perfis diferentes.
                    Reproduz o comportamento real do perfilestrada.m original,
                    onde `rng('default')` no início da função sempre reseta
                    para o mesmo estado antes de sortear a fase — ver diário
                    2026-09-01 (revisão MATLAB→Python).
    Retorna o DataFrame consolidado de features ML.
    """
    os.makedirs(output_dir, exist_ok=True)

    sim_id   = 0
    log_rows = []
    total_sims = len(pista_classes) * len(velocidades_kmh) * len(degradacoes)
    limite = max_sims if max_sims is not None else total_sims
    print(f"\n=== DoE: {limite}/{total_sims} sims | output={output_dir} | seed_base={seed_base} ===")
    t_inicio_total = time.time()

    done = False
    for ip, pista in enumerate(pista_classes):
        if done: break
        for iv, vel_kmh in enumerate(velocidades_kmh):
            if done: break
            for id_, deg_pct in enumerate(degradacoes):

                sim_id += 1
                if sim_id > limite:
                    done = True
                    break
                cn      = pista_cn[ip]
                vel     = vel_kmh / 3.6
                degf    = deg_pct / 100.0

                print(f"[{sim_id:3d}/{total_sims}] Pista={pista} | vel={vel_kmh:3d} km/h | "
                      f"Degr={deg_pct:3d}%  ... ", end="", flush=True)
                t_sim = time.time()

                k1 = k1_nom * degf
                c1 = c1_nom * degf

                tempo  = np.linspace(0, T, n_pts)
                wmin_p = 2 * np.pi * vel * nmin
                wmax_p = 2 * np.pi * vel * nmax
                Gn0    = (4 ** (cn + 1)) * 1e-6
                tdef   = (a + b) / vel

                fmax_pista = vel * nmax
                if dt > 1.0 / (10 * fmax_pista):
                    print(f"\n[AVISO] dt={dt:.4f}s pode ser insuficiente para vel={vel_kmh} km/h "
                          f"(fmax_pista={fmax_pista:.1f} Hz).")

                M_mat, K_mat, C_mat = build_matrices(k1, c1)

                Fg = -g * np.array([mc, 0.0, 0.0, m1, m2, m3, m4, ma,
                                    m9, m10, m11, m12, m13, m14, m15,
                                    m16, m17, m18, m19, m20])
                Ug = np.linalg.solve(K_mat, Fg)

                Ke = np.zeros((n_dof, 4))
                Ke[3, 0] = kt1; Ke[4, 1] = kt2; Ke[5, 2] = kt3; Ke[6, 3] = kt4

                # Seed por simulação (ou por grupo de seed_group_size sims —
                # ver docstring) — passado diretamente para perfilestrada
                road_seed = seed_base + 1 + (sim_id - 1) // seed_group_size
                Ub  = perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts,
                                    wmin_p, wmax_p, seed=road_seed)
                Ubp = np.gradient(Ub, dt, axis=1)

                xt = np.zeros((n_dof, n_pts))
                vt = np.zeros((n_dof, n_pts))
                at = np.zeros((n_dof, n_pts))
                F  = np.zeros((n_dof, n_pts))

                xt[:, 0] = Ug
                F[:, 0]  = Fg
                at[:, 0] = np.linalg.solve(M_mat,
                               F[:, 0] - C_mat @ vt[:, 0] - K_mat @ xt[:, 0])

                K_eff = (1.0 / (alfa * dt**2)) * M_mat + (beta / (alfa * dt)) * C_mat + K_mat
                T1    = np.linalg.inv(K_eff)

                cm1 = 1.0 / (alfa * dt**2)
                cm2 = 1.0 / (alfa * dt)
                cm3 = 1.0 / (2.0 * alfa) - 1.0
                cc1 = beta / (alfa * dt)
                cc2 = beta / alfa - 1.0
                cc3 = (beta / alfa - 2.0) * (dt / 2.0)

                for i in range(n_pts - 1):
                    xi = xt[:, i]; vi = vt[:, i]; ai = at[:, i]
                    F[:, i + 1] = Fg + Ke @ Ub[:, i + 1]
                    rhs = (F[:, i + 1]
                           + M_mat @ (cm1 * xi + cm2 * vi + cm3 * ai)
                           + C_mat @ (cc1 * xi + cc2 * vi + cc3 * ai))
                    xt[:, i + 1] = T1 @ rhs
                    at[:, i + 1] = cm1 * (xt[:, i + 1] - xi) - cm2 * vi - cm3 * ai
                    vt[:, i + 1] = vi + (1 - beta) * dt * ai + beta * dt * at[:, i + 1]

                xfloor = xt[0, :] + ya * xt[2, :] - xa * xt[1, :]
                afloor = np.gradient(np.gradient(xfloor, dt), dt)

                rms_chassi  = rms(at[0, :])
                rms_assento = rms(at[7, :])
                rms_cerebro = rms(at[19, :])

                fname = os.path.join(output_dir,
                    f"sim_{sim_id:03d}_pista{pista}_vel{vel_kmh:03d}_deg{deg_pct:03d}.npz")
                np.savez_compressed(
                    fname,
                    sim_id=sim_id, pista=pista, cn=cn, vel_kmh=vel_kmh,
                    deg_pct=deg_pct, degf=degf,
                    k1=k1, c1=c1, k1_nom=k1_nom, c1_nom=c1_nom, vel=vel,
                    tempo=tempo, dt=dt, fs=fs, n_pts=n_pts, T=T,
                    at=at, vt=vt, xt=xt, Ub=Ub, Ubp=Ubp, afloor=afloor,
                    rms_chassi=rms_chassi, rms_assento=rms_assento, rms_cerebro=rms_cerebro,
                )

                log_rows.append({
                    "sim_id":          sim_id + sim_id_offset,
                    "pista":           pista,
                    "velocidade_kmh":  vel_kmh,
                    "degradacao_pct":  deg_pct,
                    "k1_Nm":           k1,
                    "c1_Nsm":          c1,
                    "cn":              cn,
                    "Gn0":             Gn0,
                    "rms_acc_chassi":  rms_chassi,
                    "rms_acc_assento": rms_assento,
                    "rms_acc_cerebro": rms_cerebro,
                    "n_pontos":        n_pts,
                    "dt":              dt,
                    "fs_efetiva":      fs,
                })

                elapsed = time.time() - t_sim
                print(f"OK ({elapsed:.1f}s) | rms_chass={rms_chassi:.4f} | rms_seat={rms_assento:.4f}")

    # --- Salvar log CSV ---
    df_log = pd.DataFrame(log_rows)
    df_log.to_csv(os.path.join(output_dir, "doe_log.csv"), index=False)

    # --- Dataset janelado para ML ---
    print("Consolidando dataset ML...")
    all_rows_ml = []

    for row in log_rows:
        sid   = row["sim_id"]
        pit   = row["cn"]
        vel_k = row["velocidade_kmh"]
        dgp   = row["degradacao_pct"]
        k1v   = row["k1_Nm"]
        c1v   = row["c1_Nsm"]
        pit_l = row["pista"]

        fname = os.path.join(output_dir,
            f"sim_{sid:03d}_pista{pit_l}_vel{vel_k:03d}_deg{dgp:03d}.npz")
        d = np.load(fname)

        a_chass = d["at"][0, :]
        a_seat  = d["at"][7, :]
        a_brain = d["at"][19, :]
        npts    = a_seat.shape[0]

        idx = 0
        while (idx + win_pts) <= npts:
            seg_c = a_chass[idx: idx + win_pts]
            seg_s = a_seat[idx: idx + win_pts]
            seg_b = a_brain[idx: idx + win_pts]

            rms_c   = rms(seg_c)
            rms_s   = rms(seg_s)
            rms_b   = rms(seg_b)
            pk_s    = np.max(np.abs(seg_s))
            kurt_s  = float(scipy_kurtosis(seg_s, fisher=False))
            crest_s    = pk_s / (rms_s + 1e-12)
            transm     = rms_s / (rms_c + 1e-12)
            peak_rel_c = pk_s / (rms_c + 1e-12)   # peak_assento / rms_chassi

            all_rows_ml.append([sid, pit, vel_k, dgp, k1v, c1v,
                                 rms_c, rms_s, rms_b, pk_s, kurt_s, crest_s, transm,
                                 peak_rel_c])
            idx += stride_pts

    df_ml = pd.DataFrame(all_rows_ml, columns=feature_names)
    df_ml.to_csv(os.path.join(output_dir, "dataset_ML.csv"), index=False)

    t_total = time.time() - t_inicio_total
    print(f"=== CONCLUÍDO: {sim_id} sims | {len(df_ml)} janelas | {t_total/60:.1f} min ===")
    return df_ml


# =============================================================================
# 3. EXECUÇÃO
# =============================================================================
if __name__ == "__main__":
    # --- Dados de treino: 3 seeds (1, 15, 35) → concatenados pelos pipelines ---
    # sim_id offset: seed=1 → ids 1-144, seed=15 → ids 1001-1144, seed=35 → ids 2001-2144
    # run_doe("resultados",    seed_base=1,  sim_id_offset=0)
    # run_doe("resultados_15", seed_base=15, sim_id_offset=1000)
    # run_doe("resultados_35", seed_base=35, sim_id_offset=2000)
    # run_doe("resultados_35", seed_base=35, sim_id_offset=2000)
    # run_doe("resultados_35", seed_base=35, sim_id_offset=2000)

    # --- 5 conjuntos de teste independentes com seeds diferentes ---
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
    import caminhos as C
    test_seeds = [35, 45, 55]
    for seed in test_seeds:
        run_doe(str(C.DADOS / f"resultados_{seed}"), seed_base=seed)
