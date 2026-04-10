# Databricks notebook source
# TCC - Gabriel S. Mozel | UFRGS
# Utilitário: gerador de perfil de pista ISO 8608
# Nota: esta função já está inlined no DoE_Simulacoes.py do Databricks.
#       Este notebook existe como referência isolada da implementação.
# Importar: Workspace > Import > File (.py)

# COMMAND ----------

# =============================================================================
# CÉLULA 1 — Função perfilestrada (ISO 8608)
# =============================================================================

import numpy as np


def perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts, wmin, wmax, seed=0):
    """
    Gera os deslocamentos de entrada nos 4 pneus segundo ISO 8608
    por síntese espectral no domínio do tempo.

    Parâmetros
    ----------
    vel   : float  — velocidade do veículo [m/s]
    ww    : float  — expoente da PSD (tipicamente 2.0)
    no0   : float  — frequência espacial de referência [ciclo/m] (0.1)
    Gn0   : float  — PSD na frequência de referência [(m³/ciclo)]
                      Gn0 = (4^(cn+1)) * 1e-6  (cn: 1=A, 2=B, 3=C, 4=D)
    nls   : int    — número de linhas espectrais (500)
    tdef  : float  — defasagem temporal dianteiro→traseiro [s]
                      tdef = (a + b) / vel
    T     : float  — tempo total [s]
    n_pts : int    — número de pontos discretos
    wmin  : float  — frequência angular mínima [rad/s] = 2π·vel·nmin
    wmax  : float  — frequência angular máxima [rad/s] = 2π·vel·nmax
    seed  : int    — semente aleatória (deve ser único por simulação)

    Retorna
    -------
    Ub : ndarray (4, n_pts)
         Linha 0 — FL: dianteiro esquerdo
         Linha 1 — RL: traseiro  esquerdo
         Linha 2 — FR: dianteiro direito
         Linha 3 — RR: traseiro  direito

    Notas
    -----
    • Equivalente ao perfilestrada.m do MATLAB.
    • Usa numpy.random.default_rng(seed) — determinístico por seed.
    • Para reprodutibilidade, passar seed = seed_base + sim_id.
    """
    ctf = 0.2  # frequência de corte espacial [ciclo/m]

    w      = np.linspace(wmin, wmax, nls)
    deltaw = (wmax - wmin) / nls
    f      = np.linspace(wmin / (2 * np.pi), wmax / (2 * np.pi), nls)
    deltat = T / n_pts

    pontosextras = int(np.floor(tdef / deltat))

    Gw  = np.zeros(nls)
    Gwc = np.zeros(nls)

    for k in range(nls):
        no        = w[k] / (2 * np.pi * vel)
        Gn_val    = Gn0 * (no / no0) ** (-ww)
        gamma     = (ctf ** 2) / (ctf ** 2 + (f[k] / vel) ** 2)
        Gw[k]     = Gn_val / (2.0 * np.pi * vel)
        Gwc[k]    = gamma * Gw[k]

    # Fases aleatórias reprodutíveis
    rng_local = np.random.default_rng(seed)
    phase = 2.0 * np.pi * rng_local.random((nls, 2))

    n_total = n_pts + pontosextras
    t  = np.linspace(0, T, n_total)
    wt = np.outer(w, t)  # (nls, n_total)

    # Trilha lateral esquerda
    amp1    = np.sqrt(np.abs(Gw) * deltaw)
    trilha1 = np.sum(amp1[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0)

    # Trilha lateral direita (correlacionada com a esquerda)
    amp2a   = np.sqrt(np.abs(Gw - Gwc) * deltaw)
    amp2b   = np.sqrt(np.abs(Gwc) * deltaw)
    trilha2 = (np.sum(amp2a[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0) +
               np.sum(amp2b[:, np.newaxis] * np.sin(wt + phase[:, 1:2]), axis=0))

    Ub = np.zeros((4, n_pts))
    Ub[0, :] = trilha1[pontosextras: pontosextras + n_pts]  # FL dianteiro esq.
    Ub[1, :] = trilha1[:n_pts]                               # RL traseiro  esq.
    Ub[2, :] = trilha2[pontosextras: pontosextras + n_pts]  # FR dianteiro dir.
    Ub[3, :] = trilha2[:n_pts]                               # RR traseiro  dir.

    return Ub


print("perfilestrada definida")

# COMMAND ----------

# =============================================================================
# CÉLULA 2 — Teste rápido (opcional)
# =============================================================================

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

vel_test = 80 / 3.6   # 80 km/h
Gn0_B    = (4 ** 3) * 1e-6   # Pista B (cn=2)
nmin, nmax, nls_t = 0.01, 2.5, 500
T_t, n_pts_t = 10.0, 10000
dt_t = T_t / n_pts_t

wmin_t = 2 * np.pi * vel_test * nmin
wmax_t = 2 * np.pi * vel_test * nmax
tdef_t = 2.68 / vel_test  # (a+b) / vel

Ub_test = perfilestrada(vel_test, 2.0, 0.1, Gn0_B, nls_t,
                        tdef_t, T_t, n_pts_t, wmin_t, wmax_t, seed=42)

tempo_t = np.linspace(0, T_t, n_pts_t)
fig, ax = plt.subplots(figsize=(10, 3))
ax.plot(tempo_t, Ub_test[0] * 1000, label="FL (dianteiro esq.)")
ax.plot(tempo_t, Ub_test[2] * 1000, label="FR (dianteiro dir.)", alpha=0.7)
ax.set_xlabel("Tempo [s]")
ax.set_ylabel("Deslocamento [mm]")
ax.set_title("Perfil de Pista ISO 8608 — Classe B | 80 km/h | seed=42")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
display(fig)

rms_fl = np.sqrt(np.mean(Ub_test[0]**2)) * 1000
print(f"\nRMS perfil FL : {rms_fl:.3f} mm")
print(f"Shape Ub      : {Ub_test.shape}")
