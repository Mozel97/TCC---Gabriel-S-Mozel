"""
Gerador de perfil de pista ISO 8608 por síntese espectral.
Equivalente ao perfilestrada.m do MATLAB.
"""

import numpy as np


def perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts, wmin, wmax, seed=0):
    """
    Gera deslocamentos de entrada nos 4 pneus segundo ISO 8608.

    Parâmetros
    ----------
    vel   : velocidade do veículo [m/s]
    ww    : expoente da PSD (tipicamente 2.0)
    no0   : frequência espacial de referência [ciclo/m]
    Gn0   : PSD na frequência de referência — Gn0 = (4^(cn+1)) * 1e-6
    nls   : número de linhas espectrais
    tdef  : defasagem temporal dianteiro→traseiro [s] = (a+b)/vel
    T     : tempo total [s]
    n_pts : número de pontos
    wmin  : frequência angular mínima [rad/s]
    wmax  : frequência angular máxima [rad/s]
    seed  : semente aleatória (passar seed_base + sim_id para reprodutibilidade)

    Retorna
    -------
    Ub : ndarray (4, n_pts)
         [0] FL dianteiro esq.  [1] RL traseiro esq.
         [2] FR dianteiro dir.  [3] RR traseiro dir.
    """
    ctf    = 0.2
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

    rng_local = np.random.default_rng(seed)
    phase     = 2.0 * np.pi * rng_local.random((nls, 2))

    n_total = n_pts + pontosextras
    t       = np.linspace(0, T, n_total)
    wt      = np.outer(w, t)

    amp1    = np.sqrt(np.abs(Gw) * deltaw)
    trilha1 = np.sum(amp1[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0)

    amp2a   = np.sqrt(np.abs(Gw - Gwc) * deltaw)
    amp2b   = np.sqrt(np.abs(Gwc) * deltaw)
    trilha2 = (np.sum(amp2a[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0) +
               np.sum(amp2b[:, np.newaxis] * np.sin(wt + phase[:, 1:2]), axis=0))

    Ub      = np.zeros((4, n_pts))
    Ub[0, :] = trilha1[pontosextras: pontosextras + n_pts]
    Ub[1, :] = trilha1[:n_pts]
    Ub[2, :] = trilha2[pontosextras: pontosextras + n_pts]
    Ub[3, :] = trilha2[:n_pts]

    return Ub
