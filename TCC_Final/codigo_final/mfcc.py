"""
=============================================================================
EXTRATOR DE ATRIBUTOS — MFCC adaptado a vibracao veicular
=============================================================================
Transforma o sinal de aceleracao vertical do assento nos 20 atributos que
alimentam o sistema. Copia fiel da extracao usada no treinamento do modelo
final do TCC (01_CODIGO/features/gerar_dataset_mfcc.py, Secoes 0 e 1); as
constantes e as funcoes sao identicas, para que os numeros sejam os mesmos.

Por que MFCC e nao descritores de amplitude. A degradacao escala rigidez e
amortecimento da suspensao pelo MESMO fator, entao a frequencia natural do
modo de corpo desloca com a raiz do fator (de ~1,5 Hz com saude 100 % para
~1,06 Hz com saude 50 %) e o amortecimento modal tambem. O efeito e
espectral, nao estatistico: RMS, curtose e fator de crista por janela
mostraram correlacao |r| ~ 0,15 com a saude. O MFCC e uma representacao
compacta do ENVELOPE espectral, e por isso captura esse deslocamento.

Adaptacao a banda veicular. A escala mel padrao e quase linear abaixo de
1 kHz, o que desperdicaria toda a resolucao na faixa de 0,5 a 50 Hz onde vive
a dinamica do veiculo. O eixo de frequencia e reescalado (50 Hz passa a
corresponder a 8 kHz) antes da formula mel padrao, o que equivale a um banco
de filtros triangulares log-espacado sintonizado na banda de interesse.
=============================================================================
"""

import numpy as np
from scipy.fft import dct

# ---------------------------------------------------------------------------
# Parametros do extrator. Nao alterar: o modelo foi treinado com estes valores.
# ---------------------------------------------------------------------------
N_MFCC = 10      # coeficientes cepstrais retidos por quadro
N_MELS = 24      # filtros triangulares no banco
F_MIN = 0.5      # Hz — abaixo disso e deriva/offset, nao dinamica veicular
F_MAX = 50.0     # Hz — cobre corpo (~1,5 Hz), roda (~10-12 Hz) e harmonicos
FRAME_S = 5.0    # s  — 0,2 Hz de resolucao espectral
HOP_S = 2.5      # s  — 50 % de sobreposicao entre quadros
FS_TREINO = 1000.0   # Hz — taxa de amostragem do treinamento

MEL_SCALE = 8000.0 / F_MAX   # reescala a banda de vibracao para a banda de audio


def hz_to_mel(f_hz):
    return 2595.0 * np.log10(1.0 + (f_hz * MEL_SCALE) / 700.0)


def mel_to_hz(m):
    return (700.0 * (10.0 ** (m / 2595.0) - 1.0)) / MEL_SCALE


def build_mel_filterbank(n_fft, fs):
    """Banco de filtros triangulares espacados em mel, na banda reescalada."""
    mel_pts = np.linspace(hz_to_mel(F_MIN), hz_to_mel(F_MAX), N_MELS + 2)
    hz_pts = mel_to_hz(mel_pts)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / fs)

    fb = np.zeros((N_MELS, len(freqs)))
    for i in range(N_MELS):
        f_left, f_center, f_right = hz_pts[i], hz_pts[i + 1], hz_pts[i + 2]
        subida = (freqs >= f_left) & (freqs <= f_center)
        descida = (freqs > f_center) & (freqs <= f_right)
        fb[i, subida] = (freqs[subida] - f_left) / max(f_center - f_left, 1e-12)
        fb[i, descida] = (f_right - freqs[descida]) / max(f_right - f_center, 1e-12)
    return fb


def mfcc_frames(sinal, fs, fb, frame_pts, hop_pts):
    """MFCC por quadro. Hann -> |FFT|^2 -> banco mel -> log -> DCT-II ortonormal."""
    janela = np.hanning(frame_pts)
    coeffs = []
    for inicio in range(0, len(sinal) - frame_pts + 1, hop_pts):
        seg = sinal[inicio: inicio + frame_pts]
        seg = seg - seg.mean()                   # remove offset estatico/gravidade
        espectro = np.abs(np.fft.rfft(seg * janela)) ** 2
        energia_mel = fb @ espectro
        log_energia = np.log(energia_mel + 1e-12)
        coeffs.append(dct(log_energia, type=2, norm="ortho")[:N_MFCC])
    return np.array(coeffs)


def atributos(sinal, fs=FS_TREINO):
    """
    Os 20 atributos do sistema: media e desvio, ao longo dos quadros, de cada
    um dos 10 coeficientes cepstrais. Ordem: coef0_media, coef0_desvio,
    coef1_media, coef1_desvio, ... — a mesma do treinamento.

    O sinal deve estar a 1000 Hz. Reamostragem, quando necessaria, e feita por
    quem chama (ver leitura.py).
    """
    sinal = np.asarray(sinal, dtype=float)
    frame_pts = int(round(FRAME_S * fs))
    hop_pts = int(round(HOP_S * fs))
    if len(sinal) < frame_pts:
        raise ValueError(
            f"registro curto: {len(sinal) / fs:.1f} s para quadros de {FRAME_S:g} s")
    fb = build_mel_filterbank(frame_pts, fs)
    mf = mfcc_frames(sinal, fs, fb, frame_pts, hop_pts)
    return np.array([v for j in range(N_MFCC)
                     for v in (mf[:, j].mean(), mf[:, j].std())])
