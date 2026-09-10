"""
=============================================================================
MFCC INVARIANTE A TAXA DE AMOSTRAGEM E A DURACAO
=============================================================================
O extrator do TCC (`gerar_dataset_mfcc.mfcc_frames`) usa a FFT crua:

    P[k] = |FFT(x*w)|^2

cuja magnitude escala com o numero de amostras do quadro. Como o quadro tem
duracao fixa de 5 s, esse numero e `5*fs` — logo P depende da taxa de
amostragem. Depois do log e da DCT, isso vira um deslocamento quase constante
no coeficiente c0, da ordem de 16 unidades entre 160 e 832 Hz. O coeficiente
da regressao sobre c0 vale ~+261, entao o mesmo sinal adquirido a outra taxa
produz erro de centenas de pontos percentuais.

Aqui a FFT e escalada para DENSIDADE ESPECTRAL DE POTENCIA e a energia de cada
banda mel e integrada em df:

    P[k] = |FFT(x*w)|^2 * 2/(fs*U),   U = soma(w^2)      [(m/s^2)^2/Hz]
    E_m  = soma_k H_m[k]*P[k] * df,   df = fs/N          [(m/s^2)^2]

`E_m` e uma potencia de banda em unidade fisica: nao depende de fs nem do
comprimento do quadro em amostras. Verificado entre 160 e 832 Hz — c0 varia
0,04 unidade contra 16 do extrator atual.

Isto e o que permite um unico modelo servir a qualquer hardware de aquisicao,
que e a premissa do TCC para uso em veiculo real. O extrator antigo continua
onde esta, intocado; os modelos ja treinados seguem validos com ele.
=============================================================================
"""
import sys
from pathlib import Path

import numpy as np
from scipy.fft import dct

_RAIZ = Path(__file__).resolve().parents[2]
# `gerar_dataset_mfcc` importa `DoE_Simulacoes`, que vive na pasta ao lado
sys.path.insert(0, str(_RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
sys.path.insert(0, str(_RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
import gerar_dataset_mfcc as gm

# reaproveita a banda, o banco mel reescalado e o numero de coeficientes do TCC
N_MFCC = gm.N_MFCC
FRAME_S = gm.FRAME_S
HOP_S = gm.HOP_S


def mfcc_frames_psd(sinal, fs, fb, frame_pts, hop_pts):
    """MFCC por quadro sobre a PSD. Retorna (n_quadros, N_MFCC)."""
    x = np.asarray(sinal, dtype=float)
    jan = np.hanning(frame_pts)
    U = float((jan ** 2).sum())
    df = fs / frame_pts
    escala = 2.0 / (fs * U)
    co = []
    for i in range(0, len(x) - frame_pts + 1, hop_pts):
        seg = x[i:i + frame_pts]
        seg = seg - seg.mean()                        # tira offset estatico
        P = np.abs(np.fft.rfft(seg * jan)) ** 2 * escala
        E = (fb @ P) * df
        co.append(dct(np.log(E + 1e-20), type=2, norm="ortho")[:N_MFCC])
    return np.array(co)


def atributos20(a8, fs):
    """Os 20 atributos do assento — media e desvio de cada coeficiente ao
    longo dos quadros — na ordem usada pelo Pipeline_SoAssento."""
    fp = int(round(FRAME_S * fs))
    hp = max(1, int(round(HOP_S * fs)))
    if len(a8) < fp:
        raise ValueError(f"sinal com menos de {FRAME_S:g} s a {fs:g} Hz")
    fb = gm.build_mel_filterbank(fp, fs)
    mf = mfcc_frames_psd(a8, fs, fb, fp, hp)
    return np.array([v for j in range(N_MFCC)
                     for v in (mf[:, j].mean(), mf[:, j].std())]), len(mf)


NOMES20 = [f"mfcc_assento_{j}_{s}" for j in range(N_MFCC) for s in ("mean", "std")]
