"""
=============================================================================
EXTRATOR DE ATRIBUTOS DO SISTEMA FINAL
=============================================================================
Os 20 atributos do assento que o sistema final usa. O sinal e cortado em
quadros de 5 s com 50 % de sobreposicao; cada quadro da 10 coeficientes
cepstrais em escala mel adaptada a banda de 0,5 a 50 Hz; o registro fica
descrito pela media e pelo desvio de cada coeficiente ao longo dos quadros.

Usado nos passos 0 (atributos de treino, sobre as simulacoes) e 2
(atributos de registros novos), de modo que treino e classificacao saem do
mesmo extrator.

Copia fiel da secao 0 e de mfcc_frames de 2_atributos/gerar_dataset_mfcc.py,
o extrator que gerou os dados de treino (dados/mfcc_vcont). O modelo foi
treinado a 1000 Hz; registros em outra taxa sao reamostrados para 1000 Hz
antes da extracao, como no 6_diagnostico/exemplos/diagnosticar.py.
=============================================================================
"""
from fractions import Fraction                        # frações exatas, para a razão de reamostragem

import numpy as np                                    # vetores e FFT
from scipy.fft import dct                             # transformada discreta de cosseno (DCT-II)
from scipy.signal import resample_poly                # reamostragem por filtro polifásico

N_MFCC     = 10       # coeficientes cepstrais retidos por quadro: os 10 primeiros da DCT
N_MELS     = 24       # filtros triangulares no banco mel
F_MIN      = 0.5      # borda inferior da banda [Hz]: abaixo disso é deriva ou offset, não dinâmica veicular
F_MAX      = 50.0     # borda superior [Hz]: cobre corpo (~1,5 Hz), rodas (~10 Hz) e harmônicos
FRAME_S    = 5.0      # duração do quadro [s]: resolução espectral de 1/5 = 0,2 Hz
HOP_S      = 2.5      # avanço entre quadros [s]: 50 % de sobreposição
FS_TREINO  = 1000.0   # taxa das simulações de treino [Hz] (dt = 1 ms)

MEL_SCALE = 8000.0 / F_MAX   # fator que estica 0–50 Hz para 0–8 kHz, a faixa em que a escala mel de áudio foi definida

NOMES20 = [f"mfcc_assento_{j}_{s}" for j in range(N_MFCC) for s in ("mean", "std")]  # nomes das 20 colunas, na ordem do CSV de treino


def hz_to_mel(f_hz):                                  # converte frequência da banda de vibração [Hz] em mel
    return 2595.0 * np.log10(1.0 + (f_hz * MEL_SCALE) / 700.0)  # fórmula mel padrão aplicada à frequência reescalada


def mel_to_hz(m):                                     # inversa: mel em frequência da banda de vibração [Hz]
    return (700.0 * (10.0 ** (m / 2595.0) - 1.0)) / MEL_SCALE  # inverte a fórmula mel e desfaz a reescala


def build_mel_filterbank(n_fft: int, fs: float) -> np.ndarray:  # matriz (N_MELS x n_fft/2+1) com os pesos dos filtros
    """Banco de filtros triangulares espaçados em mel (na banda reescalada)."""
    mel_pts = np.linspace(hz_to_mel(F_MIN), hz_to_mel(F_MAX), N_MELS + 2)  # N_MELS+2 pontos igualmente espaçados em mel: bordas e centros
    hz_pts  = mel_to_hz(mel_pts)                      # os mesmos pontos em Hz: ficam cada vez mais afastados (quase log)
    freqs   = np.fft.rfftfreq(n_fft, d=1.0 / fs)      # frequência de cada raia da FFT real de n_fft pontos [Hz]

    fb = np.zeros((N_MELS, len(freqs)))               # um filtro por linha, um peso por raia
    for i in range(N_MELS):                           # para cada filtro triangular
        f_left, f_center, f_right = hz_pts[i], hz_pts[i + 1], hz_pts[i + 2]  # borda esquerda, pico e borda direita do filtro
        subida  = (freqs >= f_left) & (freqs <= f_center)    # raias na rampa de subida
        descida = (freqs > f_center) & (freqs <= f_right)    # raias na rampa de descida
        fb[i, subida]  = (freqs[subida] - f_left) / max(f_center - f_left, 1e-12)     # peso cresce de 0 a 1 até o pico
        fb[i, descida] = (f_right - freqs[descida]) / max(f_right - f_center, 1e-12)  # peso cai de 1 a 0 depois do pico
    return fb                                         # matriz de pesos do banco


def mfcc_frames(sinal: np.ndarray, fs: float, fb: np.ndarray,   # coeficientes cepstrais de cada quadro do sinal
                frame_pts: int, hop_pts: int) -> np.ndarray:    # frame_pts e hop_pts em amostras
    """
    MFCC por quadro. Retorna (n_frames, N_MFCC).
    Pipeline padrão: janela de Hann → |FFT|² → banco mel → log → DCT-II.
    """
    janela = np.hanning(frame_pts)                    # janela de Hann do tamanho do quadro
    coeffs = []                                       # um vetor de coeficientes por quadro
    for inicio in range(0, len(sinal) - frame_pts + 1, hop_pts):  # início de cada quadro completo, avançando hop_pts
        seg = sinal[inicio: inicio + frame_pts]       # recorta o quadro
        seg = seg - seg.mean()                        # tira a média do quadro (offset estático, como a gravidade)
        espectro = np.abs(np.fft.rfft(seg * janela)) ** 2   # espectro de potência do quadro janelado; FFT sem escala, que cresce com o nº de amostras
        energia_mel = fb @ espectro                   # energia em cada uma das 24 bandas mel
        log_energia = np.log(energia_mel + 1e-12)     # log da energia; o 1e-12 evita log(0)
        coeffs.append(dct(log_energia, type=2, norm='ortho')[:N_MFCC])  # DCT-II ortonormal; guarda os 10 primeiros coeficientes
    return np.array(coeffs)                           # matriz (n_quadros x 10)


def atributos20(a8, fs):                              # os 20 atributos de um registro do assento
    """Os 20 atributos de um registro do assento, na ordem das colunas
    mfcc_assento_{j}_mean e _std do treino (NOMES20)."""
    a8 = np.asarray(a8, dtype=float)                  # garante vetor numpy de floats
    if abs(fs - FS_TREINO) > 0.5:                     # taxa diferente da do treino (o modelo só conhece 1000 Hz)
        fr = Fraction(FS_TREINO / fs).limit_denominator(5000)  # razão 1000/fs como fração p/q (ex.: 500 Hz -> 2/1)
        a8 = resample_poly(a8, fr.numerator, fr.denominator)   # reamostra para 1000 Hz: sobe por p, filtra e desce por q
    frame_pts = int(round(FRAME_S * FS_TREINO))       # 5 s a 1000 Hz = 5000 amostras por quadro
    hop_pts = int(round(HOP_S * FS_TREINO))           # 2,5 s = 2500 amostras de avanço
    fb = build_mel_filterbank(frame_pts, FS_TREINO)   # banco mel para quadros de 5000 amostras a 1000 Hz
    mf = mfcc_frames(a8, FS_TREINO, fb, frame_pts, hop_pts)  # coeficientes de cada quadro (n_quadros x 10)
    return np.array([v for j in range(N_MFCC) for v in (mf[:, j].mean(), mf[:, j].std())])  # média e desvio de cada coeficiente, intercalados
