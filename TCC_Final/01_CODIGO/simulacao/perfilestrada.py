"""
Geração do sinal de deslocamentos no tempo para o perfil de pista (ISO 8608).
Conversão do perfilestrada.m (MATLAB) para Python/NumPy.
"""

import numpy as np


def perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts, wmin, wmax, seed=0):
    """
    Gera os deslocamentos de entrada nos 4 pneus segundo ISO 8608.

    Parameters
    ----------
    vel   : float  – velocidade do veículo [m/s]
    ww    : float  – expoente da PSD
    no0   : float  – frequência espacial de referência [ciclo/m]
    Gn0   : float  – valor da PSD na frequência de referência
    nls   : int    – número de linhas espectrais
    tdef  : float  – defasagem temporal eixo dianteiro → traseiro [s]
    T     : float  – tempo total da simulação [s]
    n_pts : int    – número de pontos de tempo
    wmin  : float  – frequência angular mínima [rad/s]
    wmax  : float  – frequência angular máxima [rad/s]
    seed  : int    – semente aleatória (padrão 0 ≡ rng('default') do MATLAB)

    Returns
    -------
    Ub : ndarray, shape (4, n_pts)
         Linhas: [0] FL dianteiro esq., [1] RL traseiro esq.,
                 [2] FR dianteiro dir., [3] RR traseiro dir.
    """
    ctf = 0.2  # Cut-off frequency [1/m]

    w      = np.linspace(wmin, wmax, nls)                         # freq. angulares [rad/s]
    deltaw = (wmax - wmin) / nls
    f      = np.linspace(wmin / (2 * np.pi), wmax / (2 * np.pi), nls)  # freq. [Hz]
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

    # Fases aleatórias — seed fixo ≡ rng('default') do MATLAB dentro da função
    rng_local = np.random.default_rng(seed)
    phase = 2.0 * np.pi * rng_local.random((nls, 2))

    n_total = n_pts + pontosextras
    t = np.linspace(0, T, n_total)

    # Produto externo w × t → (nls, n_total)
    wt = np.outer(w, t)

    # Trilha lateral esquerda
    amp1    = np.sqrt(np.abs(Gw) * deltaw)
    trilha1 = np.sum(amp1[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0)

    # Trilha lateral direita (correlacionada com a esquerda)
    amp2a   = np.sqrt(np.abs(Gw - Gwc) * deltaw)
    amp2b   = np.sqrt(np.abs(Gwc) * deltaw)
    trilha2 = (np.sum(amp2a[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0) +
               np.sum(amp2b[:, np.newaxis] * np.sin(wt + phase[:, 1:2]), axis=0))

    Ub = np.zeros((4, n_pts))
    Ub[0, :] = trilha1[pontosextras: pontosextras + n_pts]  # FL – dianteiro esquerdo
    Ub[1, :] = trilha1[:n_pts]                               # RL – traseiro esquerdo
    Ub[2, :] = trilha2[pontosextras: pontosextras + n_pts]  # FR – dianteiro direito
    Ub[3, :] = trilha2[:n_pts]                               # RR – traseiro direito

    return Ub
