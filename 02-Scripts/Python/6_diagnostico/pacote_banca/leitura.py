"""
=============================================================================
LEITURA DO CSV DE SIMULACAO
=============================================================================
Formato esperado, uma linha por amostra:

    a1, a8, vel_kmh, pista, deg_pct, fs

  a8       aceleracao vertical do assento, em m/s^2   [OBRIGATORIA]
  vel_kmh  velocidade do veiculo, em km/h             [OBRIGATORIA]
  fs       taxa de amostragem, em Hz                  [OBRIGATORIA]
  a1       aceleracao do chassi                       [ignorada pelo modelo
           final, que usa um unico acelerometro; fica no arquivo por
           compatibilidade com o formato de intercambio do relatorio]
  pista    classe de via A a D, gabarito              [opcional, so para erro]
  deg_pct  SAUDE da suspensao em %, gabarito          [opcional, so para erro]

Atencao ao nome da coluna `deg_pct`: ela guarda a SAUDE (50 a 100 %), nao a
degradacao. A degradacao e 100 menos esse valor. O nome vem do formato de
intercambio original e foi preservado para nao quebrar arquivos existentes.

O registro deve ter no minimo 5 s, que e um quadro do extrator; o treinamento
usou registros de 30 s, e e a duracao recomendada. Sinais em outra taxa de
amostragem sao reamostrados para 1000 Hz, a taxa do treinamento.
=============================================================================
"""

from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

import mfcc

DURACAO_MINIMA_S = mfcc.FRAME_S


def _coluna(colunas, nome):
    for c in colunas:
        if c.strip().lower() == nome:
            return c
    return None


def ler_csv(caminho):
    """Devolve dict com sinal do assento, taxa, velocidade e gabaritos."""
    caminho = Path(caminho)
    d = pd.read_csv(caminho)
    cols = list(d.columns)

    c_a8 = _coluna(cols, "a8")
    if c_a8 is None:
        raise ValueError("coluna 'a8' (aceleracao do assento) ausente")
    a = d[c_a8].to_numpy(dtype=float)

    c_fs = _coluna(cols, "fs")
    c_vel = _coluna(cols, "vel_kmh")
    if c_fs is None:
        raise ValueError("coluna 'fs' (taxa de amostragem) ausente")
    if c_vel is None:
        raise ValueError("coluna 'vel_kmh' (velocidade) ausente")
    fs = float(d[c_fs].iloc[0])
    vel = float(d[c_vel].iloc[0])

    saude_gabarito = None
    c_deg = _coluna(cols, "deg_pct")
    if c_deg is not None:
        v = pd.to_numeric(d[c_deg], errors="coerce").iloc[0]
        if not pd.isna(v):
            saude_gabarito = float(v)

    pista_gabarito = None
    c_pista = _coluna(cols, "pista")
    if c_pista is not None:
        v = d[c_pista].iloc[0]
        if isinstance(v, str) and v.strip():
            pista_gabarito = v.strip().upper()

    duracao = len(a) / fs
    if duracao < DURACAO_MINIMA_S:
        raise ValueError(f"registro de {duracao:.1f} s; o minimo e "
                         f"{DURACAO_MINIMA_S:g} s")

    return dict(sinal=a, fs=fs, vel_kmh=vel, duracao_s=duracao,
                saude_gabarito=saude_gabarito, pista_gabarito=pista_gabarito,
                arquivo=caminho.name)


def para_taxa_do_treino(sinal, fs):
    """Reamostra para 1000 Hz quando o arquivo vier em outra taxa."""
    if abs(fs - mfcc.FS_TREINO) <= 0.5:
        return np.asarray(sinal, dtype=float), mfcc.FS_TREINO
    fr = Fraction(mfcc.FS_TREINO / fs).limit_denominator(5000)
    return resample_poly(sinal, fr.numerator, fr.denominator), mfcc.FS_TREINO
