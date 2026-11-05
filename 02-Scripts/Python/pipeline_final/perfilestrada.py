"""
Geração do sinal de deslocamentos no tempo para o perfil de pista (ISO 8608).
Conversão do perfilestrada.m (MATLAB) para Python/NumPy.

Cópia de 1_simulacao/perfilestrada.py, para a pipeline final rodar sozinha.
O código é o mesmo; só os comentários foram acrescentados.
"""

import numpy as np                                                    # vetores, sorteio das fases e somas de senoides


def perfilestrada(vel, ww, no0, Gn0, nls, tdef, T, n_pts, wmin, wmax, seed=0):  # deslocamento vertical da via sob os 4 pneus ao longo do tempo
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
    ctf = 0.2                                                         # frequência espacial de corte da função γ entre as trilhas [ciclo/m]

    w      = np.linspace(wmin, wmax, nls)                             # nls frequências angulares igualmente espaçadas [rad/s]
    deltaw = (wmax - wmin) / nls                                      # largura de cada faixa [rad/s]; divide por nls como no .m (o linspace espaça por nls-1)
    f      = np.linspace(wmin / (2 * np.pi), wmax / (2 * np.pi), nls) # as mesmas frequências em Hz
    deltat = T / n_pts                                                # passo de tempo da simulação [s]

    pontosextras = int(np.floor(tdef / deltat))                       # atraso entre os eixos em amostras: o traseiro passa pelo mesmo ponto tdef depois

    Gw  = np.zeros(nls)                                               # PSD da trilha por frequência angular [m²/(rad/s)]
    Gwc = np.zeros(nls)                                               # a mesma PSD multiplicada por γ

    for k in range(nls):                                              # para cada frequência
        no        = w[k] / (2 * np.pi * vel)                          # frequência espacial n = ω/(2πv) [ciclo/m]
        Gn_val    = Gn0 * (no / no0) ** (-ww)                         # PSD da norma, G_d(n) = G_d(n0)·(n/n0)^-w [m³]
        gamma     = (ctf ** 2) / (ctf ** 2 + (f[k] / vel) ** 2)       # γ(n) = ctf²/(ctf² + n²), com n = f/v: perto de 1 em ondas longas, cai nas curtas
        Gw[k]     = Gn_val / (2.0 * np.pi * vel)                      # passa para frequência angular no tempo: G(ω) = G_d(n)/(2πv), preservando a variância
        Gwc[k]    = gamma * Gw[k]                                     # γ·G(ω)

    # Fases aleatórias — seed fixo ≡ rng('default') do MATLAB dentro da função
    rng_local = np.random.default_rng(seed)                           # gerador próprio com a semente da via: mesma semente, mesmo perfil
    phase = 2.0 * np.pi * rng_local.random((nls, 2))                  # duas fases uniformes em [0, 2π) por frequência (colunas 0 e 1)

    n_total = n_pts + pontosextras                                    # amostras a gerar: as da simulação mais o atraso do eixo traseiro
    t = np.linspace(0, T, n_total)                                    # instantes de 0 a T; com os pontos extras o espaçamento fica um pouco menor que deltat (como no .m)

    # Produto externo w × t → (nls, n_total)
    wt = np.outer(w, t)                                               # matriz ω·t: uma linha por frequência, uma coluna por instante

    # Trilha lateral esquerda
    amp1    = np.sqrt(np.abs(Gw) * deltaw)                            # amplitude de cada senoide, √(G·Δω): convenção do .m de Fedatto (2019); a PSD unilateral gerada fica na metade da nominal (Apêndice D)
    trilha1 = np.sum(amp1[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0)  # soma das nls senoides com as fases da coluna 0: perfil da trilha esquerda

    # Trilha lateral direita (correlacionada com a esquerda)
    amp2a   = np.sqrt(np.abs(Gw - Gwc) * deltaw)                      # amplitude da parte com as MESMAS fases da esquerda: potência (1-γ)·G
    amp2b   = np.sqrt(np.abs(Gwc) * deltaw)                           # amplitude da parte com fases independentes: potência γ·G
    trilha2 = (np.sum(amp2a[:, np.newaxis] * np.sin(wt + phase[:, 0:1]), axis=0) +  # parte comum com a trilha esquerda (fases da coluna 0)
               np.sum(amp2b[:, np.newaxis] * np.sin(wt + phase[:, 1:2]), axis=0))   # mais a parte independente (coluna 1); a coerência entre as trilhas resulta em 1-γ

    Ub = np.zeros((4, n_pts))                                         # deslocamento sob os 4 pneus, uma linha por pneu [m]
    Ub[0, :] = trilha1[pontosextras: pontosextras + n_pts]            # dianteiro esquerdo: trilha esquerda adiantada do atraso entre eixos
    Ub[1, :] = trilha1[:n_pts]                                        # traseiro esquerdo: a mesma trilha, que ele percorre tdef depois
    Ub[2, :] = trilha2[pontosextras: pontosextras + n_pts]            # dianteiro direito: trilha direita adiantada
    Ub[3, :] = trilha2[:n_pts]                                        # traseiro direito: trilha direita

    return Ub                                                         # matriz (4 x n_pts) na ordem DE, TE, DD, TD
