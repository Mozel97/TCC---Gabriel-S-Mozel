"""
=============================================================================
GERAÇÃO DE DATASET COM FEATURES MFCC — TCC Gabriel S. Mozel
=============================================================================
Roda o DoE (4 pistas × 6 velocidades × 6 graus de degradação = 144 sims) para
um seed_base dado e extrai **MFCCs (10 primeiros coeficientes)** direto do
sinal bruto de aceleração, sem salvar os .npz (10 rodadas salvariam ~21 GB).

Por que MFCC e não as features de janela já existentes:
    As features estatísticas de janela (RMS, kurtosis, crest) mostraram
    correlação |r|≈0.15 com deg_pct por janela — o efeito da degradação é
    espectral, não estatístico. Fisicamente, deg_pct escala k1 e c1 pelo
    MESMO fator degf, então a frequência natural do modo de corpo desloca
    por ωn ∝ √(k1/m) ∝ √degf (de ~1.5 Hz em deg=100 % para ~1.06 Hz em
    deg=50 %) e o amortecimento modal por ζ ∝ c1/√k1 ∝ √degf. MFCC é
    exatamente uma representação compacta do ENVELOPE espectral, então
    captura esse deslocamento/alargamento de ressonância.

Adaptação do MFCC para vibração veicular (documentada, não é MFCC de áudio
puro): a escala mel padrão é ~linear abaixo de 1 kHz, o que desperdiçaria
toda a resolução na banda 0-50 Hz onde vive a dinâmica do veículo. Então o
eixo de frequência é reescalado (F_MAX ↦ 8 kHz) antes de aplicar a fórmula
mel padrão — equivalente a um banco de filtros triangulares log-espaçado
sintonizado na banda de interesse. Resolução: quadros de 5 s (0,2 Hz),
necessária para resolver o deslocamento de ~0,44 Hz da ressonância de corpo.

Uso:
    python gerar_dataset_mfcc.py <seed_base> <seed_idx>
    (gera dados/mfcc/mfcc_seed<seed_base>.csv)

Cada rodada usa seed_group_size=6: as 6 simulações de um mesmo (pista, vel)
compartilham o perfil de via, isolando o efeito da degradação do ruído de
sortear vias diferentes (ver diario/2026-09-01_revisao_matlab_python.md).
=============================================================================
"""

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.fft import dct

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
import DoE_Simulacoes as doe
from perfilestrada import perfilestrada

# =============================================================================
# SEÇÃO 0 — Parâmetros do MFCC
# =============================================================================
N_MFCC     = 10     # coeficientes retidos (pedido: 10 primeiros)
N_MELS     = 24     # filtros triangulares no banco
F_MIN      = 0.5    # Hz — abaixo disso é deriva/offset, não dinâmica veicular
F_MAX      = 50.0   # Hz — cobre corpo (~1.5 Hz), roda (~10-12 Hz) e harmônicos
FRAME_S    = 5.0    # s  — 0.2 Hz de resolução espectral
HOP_S      = 2.5    # s  — 50 % de sobreposição

MEL_SCALE = 8000.0 / F_MAX   # reescala a banda de vibração para a banda de áudio


def hz_to_mel(f_hz):
    return 2595.0 * np.log10(1.0 + (f_hz * MEL_SCALE) / 700.0)


def mel_to_hz(m):
    return (700.0 * (10.0 ** (m / 2595.0) - 1.0)) / MEL_SCALE


def build_mel_filterbank(n_fft: int, fs: float) -> np.ndarray:
    """Banco de filtros triangulares espaçados em mel (na banda reescalada)."""
    mel_pts = np.linspace(hz_to_mel(F_MIN), hz_to_mel(F_MAX), N_MELS + 2)
    hz_pts  = mel_to_hz(mel_pts)
    freqs   = np.fft.rfftfreq(n_fft, d=1.0 / fs)

    fb = np.zeros((N_MELS, len(freqs)))
    for i in range(N_MELS):
        f_left, f_center, f_right = hz_pts[i], hz_pts[i + 1], hz_pts[i + 2]
        subida  = (freqs >= f_left) & (freqs <= f_center)
        descida = (freqs > f_center) & (freqs <= f_right)
        fb[i, subida]  = (freqs[subida] - f_left) / max(f_center - f_left, 1e-12)
        fb[i, descida] = (f_right - freqs[descida]) / max(f_right - f_center, 1e-12)
    return fb


def mfcc_frames(sinal: np.ndarray, fs: float, fb: np.ndarray,
                frame_pts: int, hop_pts: int) -> np.ndarray:
    """
    MFCC por quadro. Retorna (n_frames, N_MFCC).
    Pipeline padrão: janela de Hann → |FFT|² → banco mel → log → DCT-II.
    """
    janela = np.hanning(frame_pts)
    coeffs = []
    for inicio in range(0, len(sinal) - frame_pts + 1, hop_pts):
        seg = sinal[inicio: inicio + frame_pts]
        seg = seg - seg.mean()                      # remove offset (gravidade/estática)
        espectro = np.abs(np.fft.rfft(seg * janela)) ** 2
        energia_mel = fb @ espectro
        log_energia = np.log(energia_mel + 1e-12)
        coeffs.append(dct(log_energia, type=2, norm='ortho')[:N_MFCC])
    return np.array(coeffs)


# =============================================================================
# SEÇÃO 1 — Simulação (física idêntica a DoE_Simulacoes.run_doe, sem salvar .npz)
# =============================================================================
def simular(pista_idx: int, vel_kmh: float, deg_pct: int, road_seed: int):
    """Roda uma simulação e devolve (a_chassi, a_assento). Física: mesma de
    DoE_Simulacoes.run_doe — matrizes, Newmark-β e índices de DOF idênticos."""
    cn   = doe.pista_cn[pista_idx]
    vel  = vel_kmh / 3.6
    degf = deg_pct / 100.0

    k1 = doe.k1_nom * degf
    c1 = doe.c1_nom * degf

    wmin_p = 2 * np.pi * vel * doe.nmin
    wmax_p = 2 * np.pi * vel * doe.nmax
    Gn0    = (4 ** (cn + 1)) * 1e-6
    tdef   = (doe.a + doe.b) / vel

    M_mat, K_mat, C_mat = doe.build_matrices(k1, c1)

    Fg = -doe.g * np.array([doe.mc, 0.0, 0.0, doe.m1, doe.m2, doe.m3, doe.m4, doe.ma,
                            doe.m9, doe.m10, doe.m11, doe.m12, doe.m13, doe.m14,
                            doe.m15, doe.m16, doe.m17, doe.m18, doe.m19, doe.m20])
    Ug = np.linalg.solve(K_mat, Fg)

    Ke = np.zeros((doe.n_dof, 4))
    Ke[3, 0] = doe.kt1; Ke[4, 1] = doe.kt2; Ke[5, 2] = doe.kt3; Ke[6, 3] = doe.kt4

    Ub = perfilestrada(vel, doe.ww, doe.no0, Gn0, doe.nls, tdef, doe.T,
                       doe.n_pts, wmin_p, wmax_p, seed=road_seed)

    n_pts = doe.n_pts
    dt, alfa, beta = doe.dt, doe.alfa, doe.beta

    xt = np.zeros((doe.n_dof, n_pts))
    vt = np.zeros((doe.n_dof, n_pts))
    at = np.zeros((doe.n_dof, n_pts))
    F  = np.zeros((doe.n_dof, n_pts))

    xt[:, 0] = Ug
    F[:, 0]  = Fg
    at[:, 0] = np.linalg.solve(M_mat, F[:, 0] - C_mat @ vt[:, 0] - K_mat @ xt[:, 0])

    K_eff = (1.0 / (alfa * dt**2)) * M_mat + (beta / (alfa * dt)) * C_mat + K_mat
    T1    = np.linalg.inv(K_eff)

    cm1 = 1.0 / (alfa * dt**2); cm2 = 1.0 / (alfa * dt); cm3 = 1.0 / (2.0 * alfa) - 1.0
    cc1 = beta / (alfa * dt);   cc2 = beta / alfa - 1.0; cc3 = (beta / alfa - 2.0) * (dt / 2.0)

    for i in range(n_pts - 1):
        xi = xt[:, i]; vi = vt[:, i]; ai = at[:, i]
        F[:, i + 1] = Fg + Ke @ Ub[:, i + 1]
        rhs = (F[:, i + 1]
               + M_mat @ (cm1 * xi + cm2 * vi + cm3 * ai)
               + C_mat @ (cc1 * xi + cc2 * vi + cc3 * ai))
        xt[:, i + 1] = T1 @ rhs
        at[:, i + 1] = cm1 * (xt[:, i + 1] - xi) - cm2 * vi - cm3 * ai
        vt[:, i + 1] = vi + (1 - beta) * dt * ai + beta * dt * at[:, i + 1]

    return at[0, :], at[7, :]   # chassi (DOF 1), assento (DOF 8) — mesmos índices do .m


# =============================================================================
# SEÇÃO 2 — Loop principal
# =============================================================================
def gerar(seed_base: int, seed_idx: int, out_dirs: dict, frames_s: list):
    """
    Simula o DoE uma única vez e extrai MFCCs para VÁRIOS comprimentos de quadro.

    O custo dominante é a integração de Newmark (~1,7 s por simulação); a FFT e o
    banco de filtros custam milissegundos. Extrair vários comprimentos na mesma
    passada permite mapear o trade-off resolução espectral × número de quadros
    sem re-simular:

        quadro   resolução   quadros por simulação (sinal de 30 s, 50 % overlap)
         5 s      0,200 Hz    11
        10 s      0,100 Hz     5
        15 s      0,067 Hz     3

    out_dirs : {duração_do_quadro_em_s: Path de saída}
    """
    fs = doe.fs
    # um banco de filtros e um par (frame_pts, hop_pts) por comprimento de quadro
    cfgs = {}
    for f_s in frames_s:
        frame_pts = int(round(f_s / doe.dt))
        hop_pts   = int(round((f_s / 2.0) / doe.dt))     # 50 % de sobreposição
        cfgs[f_s] = (frame_pts, hop_pts, build_mel_filterbank(frame_pts, fs))

    linhas = {f_s: [] for f_s in frames_s}
    sim_id = 0
    t0 = time.time()
    total = len(doe.pista_classes) * len(doe.velocidades_kmh) * len(doe.degradacoes)

    for ip, pista in enumerate(doe.pista_classes):
        for vel_kmh in doe.velocidades_kmh:
            for deg_pct in doe.degradacoes:
                sim_id += 1
                # as degradações de um mesmo (pista,vel) compartilham a via
                road_seed = seed_base + 1 + (sim_id - 1) // len(doe.degradacoes)

                a_chassi, a_assento = simular(ip, vel_kmh, deg_pct, road_seed)

                for f_s, (frame_pts, hop_pts, fb) in cfgs.items():
                    mf_assento = mfcc_frames(a_assento, fs, fb, frame_pts, hop_pts)
                    mf_chassi  = mfcc_frames(a_chassi,  fs, fb, frame_pts, hop_pts)

                    linha = {
                        "sim_id":   seed_idx * 10000 + sim_id,   # único entre rodadas
                        "seed_base": seed_base,
                        "pista_cn": doe.pista_cn[ip],
                        "vel_kmh":  vel_kmh,
                        "deg_pct":  deg_pct,
                        "n_frames": len(mf_assento),
                    }
                    # agregação por simulação (média e desvio entre quadros) — o sinal
                    # de degradação só emerge integrando dezenas de segundos
                    for j in range(N_MFCC):
                        linha[f"mfcc_assento_{j}_mean"] = mf_assento[:, j].mean()
                        linha[f"mfcc_assento_{j}_std"]  = mf_assento[:, j].std()
                        linha[f"mfcc_chassi_{j}_mean"]  = mf_chassi[:, j].mean()
                        linha[f"mfcc_chassi_{j}_std"]   = mf_chassi[:, j].std()
                    linhas[f_s].append(linha)

                if sim_id % 24 == 0:
                    print(f"[seed {seed_base}] {sim_id}/{total} "
                          f"({time.time()-t0:.0f}s)", flush=True)

    dfs = {}
    for f_s, out_dir in out_dirs.items():
        df = pd.DataFrame(linhas[f_s])
        out_dir.mkdir(parents=True, exist_ok=True)
        out_csv = out_dir / f"mfcc_seed{seed_base}.csv"
        df.to_csv(out_csv, index=False)
        dfs[f_s] = df
        print(f"[seed {seed_base}] quadro {f_s:g}s: {len(df)} sims -> {out_csv}", flush=True)
    print(f"[seed {seed_base}] CONCLUÍDO em {(time.time()-t0)/60:.1f} min", flush=True)
    return dfs


if __name__ == "__main__":
    # Uso: python gerar_dataset_mfcc.py <seed_base> <seed_idx> [passo_degradacao]
    #   passo_degradacao (opcional, default 10) — resolução da grade de degradação.
    #   10 -> [100, 90, ..., 50]      (6 níveis, 144 sims/rodada)
    #    5 -> [100, 95, ..., 50]     (11 níveis, 264 sims/rodada)
    #   O laço de degradação é o mais interno, e o seed do perfil de via agrupa por
    #   len(doe.degradacoes) (ver `gerar`), então o delineamento pareado — todas as
    #   degradações de um mesmo (pista, vel) sobre a MESMA via — é preservado
    #   automaticamente para qualquer passo.
    #   4º arg (opcional): comprimentos de quadro do MFCC, em segundos, separados
    #   por vírgula (default 5). Vários comprimentos são extraídos na MESMA passada
    #   de simulação — o custo é a integração de Newmark, não a FFT. Ex.: "5,10,15"
    #   grava em dados/mfcc_5pp_f5/, _f10/ e _f15/.
    seed_base = int(sys.argv[1])
    seed_idx  = int(sys.argv[2])
    passo     = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    frames_s  = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [FRAME_S]

    if passo != 10:
        doe.degradacoes = list(range(100, 50 - 1, -passo))
        sufixo = f"_{passo}pp"
    else:
        sufixo = ""
    print(f"[seed {seed_base}] níveis de degradação: {doe.degradacoes}", flush=True)
    print(f"[seed {seed_base}] quadros MFCC (s): {frames_s}", flush=True)

    raiz = C.DADOS
    if frames_s == [FRAME_S]:
        # comportamento original: um único diretório, sem sufixo de quadro
        out_dirs = {FRAME_S: raiz / f"mfcc{sufixo}"}
    else:
        out_dirs = {f_s: raiz / f"mfcc{sufixo}_f{f_s:g}" for f_s in frames_s}

    gerar(seed_base, seed_idx, out_dirs, frames_s)
