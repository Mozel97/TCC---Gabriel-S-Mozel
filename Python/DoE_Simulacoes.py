"""
PLANO DE EXPERIMENTOS (DoE) - 144 SIMULAÇÕES
TCC - Análises de Vibrações com Machine Learning e Big Data
Dinâmica Vertical Veicular com Biodinâmica (20 GL)

Variáveis do DoE:
  - Classe da Pista ISO 8608 : A, B, C, D            (4 níveis)
  - Velocidade do Veículo    : 20..120 km/h           (6 níveis)
  - Degradação (K e C)       : 100, 90, 80, 70, 60, 50 %  (6 níveis)
  TOTAL: 4 × 6 × 6 = 144 simulações

Saída:
  - Um arquivo .npz por simulação em resultados/
  - Um arquivo dataset_ML.csv consolidado para ML
  - Um arquivo doe_log.csv com metadados de todas as simulações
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
output_dir = "resultados"
os.makedirs(output_dir, exist_ok=True)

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

rng_seed_base = 1

# Parâmetros da pista ISO 8608
n0   = 0.1    # Frequência espacial de referência [ciclo/m]
no0  = n0
ww   = 2.0    # Expoente da PSD
nmin = 0.01   # Frequência espacial mínima [ciclo/m]
nmax = 2.5    # Frequência espacial máxima [ciclo/m]
nls  = 500    # Número de linhas espectrais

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
w_veh = l / 2        # w é reservado para frequências, usar w_veh
xa =  0.234
ya =  0.375
g  =  9.810

# --- Rigidez nominal ---
ka     = 105000.0
k1_nom =  87500.0   # Dianteira esquerda (varia no DoE)
k2     =  51000.0
k3     =  87500.0
k4     =  51000.0
kt1 = kt2 = kt3 = kt4 = 200000.0

# --- Amortecimento nominal ---
ca     =    50.0
c1_nom =  1937.5    # Dianteira esquerda (varia no DoE)
c2 = c3 = c4 = 1937.5
ct1 = ct2 = ct3 = ct4 = 0.0

# --- Modelo Biodinâmico (13 GL, DOFs 9–20) ---
m9=27.230; m10=5.906;  m11=0.454;  m12=1.362; m13=62.697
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

    # --- Submatriz veicular K (8×8) ---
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

    # --- Submatriz biodinâmica K (12×12) ---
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

    # --- Submatriz veicular C (8×8) ---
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

    # --- Submatriz biodinâmica C (12×12) ---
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
# 2. LOOP DoE
# =============================================================================
sim_id   = 0
log_rows = []

total_sims = len(pista_classes) * len(velocidades_kmh) * len(degradacoes)
print(f"=== DoE: {total_sims} simulações programadas ===")
t_inicio_total = time.time()

for ip, pista in enumerate(pista_classes):
    for iv, vel_kmh in enumerate(velocidades_kmh):
        for id_, deg_pct in enumerate(degradacoes):

            sim_id  += 1
            cn       = pista_cn[ip]
            vel      = vel_kmh / 3.6       # m/s
            degf     = deg_pct / 100.0

            print(f"[{sim_id:3d}/{total_sims}] Pista={pista} | vel={vel_kmh:3d} km/h | "
                  f"Degr={deg_pct:3d}%  ... ", end="", flush=True)
            t_sim = time.time()

            # ------------------------------------------------------------------
            # 2a. Parâmetros degradados (suspensão dianteira esquerda – FL)
            # ------------------------------------------------------------------
            k1 = k1_nom * degf
            c1 = c1_nom * degf

            # ------------------------------------------------------------------
            # 2b. Parâmetros de tempo
            # ------------------------------------------------------------------
            tempo  = np.linspace(0, T, n_pts)

            wmin_p = 2 * np.pi * vel * nmin
            wmax_p = 2 * np.pi * vel * nmax
            Gn0    = (4 ** (cn + 1)) * 1e-6
            tdef   = (a + b) / vel

            fmax_pista = vel * nmax
            if dt > 1.0 / (10 * fmax_pista):
                print(f"\n[AVISO] dt={dt:.4f}s pode ser insuficiente para vel={vel_kmh} km/h "
                      f"(fmax_pista={fmax_pista:.1f} Hz).")

            # ------------------------------------------------------------------
            # 2c. Matrizes M, K, C
            # ------------------------------------------------------------------
            M_mat, K_mat, C_mat = build_matrices(k1, c1)

            # ------------------------------------------------------------------
            # 2d. Condições iniciais (equilíbrio estático)
            # ------------------------------------------------------------------
            Fg = -g * np.array([mc, 0.0, 0.0, m1, m2, m3, m4, ma,
                                 m9, m10, m11, m12, m13, m14, m15,
                                 m16, m17, m18, m19, m20])
            Ug = np.linalg.solve(K_mat, Fg)

            # ------------------------------------------------------------------
            # 2e. Matrizes de excitação dos pneus
            # ------------------------------------------------------------------
            Ke = np.zeros((n_dof, 4))
            Ke[3, 0] = kt1; Ke[4, 1] = kt2; Ke[5, 2] = kt3; Ke[6, 3] = kt4
            # Ce é nulo (ct1=ct2=ct3=ct4=0)

            # ------------------------------------------------------------------
            # 2f. Perfil de pista
            # ------------------------------------------------------------------
            # seed único por simulação (seed fixo dentro de perfilestrada ≡ comportamento MATLAB)
            np.random.seed(rng_seed_base + sim_id)
            Ub  = perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts,
                                wmin_p, wmax_p, seed=0)
            Ubp = np.gradient(Ub, dt, axis=1)   # derivadas temporais (4 × n_pts)

            # ------------------------------------------------------------------
            # 2g. Integração de Newmark
            # ------------------------------------------------------------------
            xt = np.zeros((n_dof, n_pts))
            vt = np.zeros((n_dof, n_pts))
            at = np.zeros((n_dof, n_pts))
            F  = np.zeros((n_dof, n_pts))

            xt[:, 0] = Ug
            F[:, 0]  = Fg
            at[:, 0] = np.linalg.solve(M_mat,
                           F[:, 0] - C_mat @ vt[:, 0] - K_mat @ xt[:, 0])

            # Inversa da matriz de rigidez efetiva (constante por simulação)
            K_eff = (1.0 / (alfa * dt**2)) * M_mat + (beta / (alfa * dt)) * C_mat + K_mat
            T1    = np.linalg.inv(K_eff)

            # Coeficientes de Newmark pré-calculados
            cm1 = 1.0 / (alfa * dt**2)
            cm2 = 1.0 / (alfa * dt)
            cm3 = 1.0 / (2.0 * alfa) - 1.0
            cc1 = beta / (alfa * dt)
            cc2 = beta / alfa - 1.0
            cc3 = (beta / alfa - 2.0) * (dt / 2.0)

            for i in range(n_pts - 1):
                xi = xt[:, i]; vi = vt[:, i]; ai = at[:, i]

                F[:, i + 1] = Fg + Ke @ Ub[:, i + 1]   # Ce = 0

                rhs = (F[:, i + 1]
                       + M_mat @ (cm1 * xi + cm2 * vi + cm3 * ai)
                       + C_mat @ (cc1 * xi + cc2 * vi + cc3 * ai))

                xt[:, i + 1] = T1 @ rhs
                at[:, i + 1] = cm1 * (xt[:, i + 1] - xi) - cm2 * vi - cm3 * ai
                vt[:, i + 1] = vi + (1 - beta) * dt * ai + beta * dt * at[:, i + 1]

            # ------------------------------------------------------------------
            # 2h. Aceleração no piso do passageiro
            # ------------------------------------------------------------------
            xfloor = xt[0, :] + ya * xt[2, :] - xa * xt[1, :]
            afloor = np.gradient(np.gradient(xfloor, dt), dt)

            # ------------------------------------------------------------------
            # 2i. Métricas RMS
            # ------------------------------------------------------------------
            rms_chassi  = rms(at[0, :])
            rms_assento = rms(at[7, :])
            rms_cerebro = rms(at[19, :])

            # ------------------------------------------------------------------
            # 2j. Salvar resultados em .npz
            # ------------------------------------------------------------------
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

            # ------------------------------------------------------------------
            # 2k. Log
            # ------------------------------------------------------------------
            log_rows.append({
                "sim_id":          sim_id,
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

# =============================================================================
# 3. SALVAR LOG CSV
# =============================================================================
df_log = pd.DataFrame(log_rows)
log_file = os.path.join(output_dir, "doe_log.csv")
df_log.to_csv(log_file, index=False)
print(f"\nLog salvo em: {log_file}")

# =============================================================================
# 4. DATASET CONSOLIDADO PARA ML (janelamento)
# =============================================================================
print("\nConsolidando dataset para exportação...")

win_s    = 1.0    # duração da janela [s]
stride_s = 0.5   # passo do janelamento [s]

win_pts    = round(win_s / dt)
stride_pts = round(stride_s / dt)

feature_names = [
    "sim_id", "pista_cn", "vel_kmh", "deg_pct", "k1_Nm", "c1_Nsm",
    "rms_acc_chassi_win", "rms_acc_assento_win", "rms_acc_cerebro_win",
    "peak_acc_assento", "kurtosis_assento", "crest_assento",
    "transm_assento",   # rms_assento / rms_chassi — razão de transmissibilidade
]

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
        kurt_s  = float(scipy_kurtosis(seg_s, fisher=False))   # kurtosis regular (≡ MATLAB)
        crest_s = pk_s / (rms_s + 1e-12)
        transm  = rms_s / (rms_c + 1e-12)  # razão de transmissibilidade (↓ se suspensão degrada)

        all_rows_ml.append([sid, pit, vel_k, dgp, k1v, c1v,
                             rms_c, rms_s, rms_b, pk_s, kurt_s, crest_s, transm])
        idx += stride_pts

df_ml = pd.DataFrame(all_rows_ml, columns=feature_names)
ml_csv = os.path.join(output_dir, "dataset_ML.csv")
df_ml.to_csv(ml_csv, index=False)

t_total = time.time() - t_inicio_total
print("\n=== CONCLUÍDO ===")
print(f"Total de simulações: {sim_id}")
print(f"Total de janelas (amostras ML): {len(df_ml)}")
print(f"Tempo total: {t_total/60:.1f} min")
print(f"Arquivos salvos em: {output_dir}/")
print("  -> doe_log.csv        (metadados de cada simulação)")
print("  -> dataset_ML.csv     (features janeladas para ML)")
print("  -> sim_XXX_*.npz      (séries temporais completas – 20 DOFs)")
print(f"\nParâmetros fixos: dt={dt:.3f}s | fs={round(fs)} Hz | n_pts={n_pts} pts/sim")
