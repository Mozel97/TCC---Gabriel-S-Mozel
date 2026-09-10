"""
=============================================================================
CAMPANHA DE TREINO NA PARAMETRIZACAO DO PROFESSOR
=============================================================================
O modelo do TCC foi treinado com dt = 0,001 s e Kv com a anomalia do
`c3*w`/`c4*w`. Os dados do professor usam dt = 1/(10*v*nmax) e Kv correto.
A distancia entre os dois dominios cresce quando a velocidade cai, porque o
passo dele deixa de resolver o modo de 114 Hz do modelo biodinamico.

Em vez de tentar corrigir os dados dele, esta campanha gera dados de TREINO na
MESMA parametrizacao — mesmo passo de tempo, mesma duracao, mesmo Kv — e
reamostra para 1000 Hz exatamente como o conversor faz na inferencia. O modelo
passa a ver a mesma distorcao numerica no treino e no teste.

As sementes de via aqui vem do gerador do numpy; as do professor vem do
`rng(1,'twister')` do MATLAB. Sao fluxos distintos, entao nenhum perfil de via
e compartilhado entre treino e teste.

Uso:  python gerar_campanha_herbert.py [n_sementes] [n_processos]
=============================================================================
"""
import os
import sys
import time
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
import DoE_Simulacoes as doe
import gerar_dataset_mfcc as gm
from experimento_controlado import simular

SAIDA = Path(os.environ.get("SAIDA_CAMP", RAIZ / "Python" / "herbert" / "campanha"))
T_SIM = 20.0                                   # igual ao professor
# Por padrao, uma grade regular. Com VELOCIDADES_PROF=1 usa as 15 velocidades
# exatas do professor: como fs = 6,944*v, cada velocidade tem seu proprio passo
# de tempo e sua propria distorcao numerica, que o modelo so aprende se a vir.
VELOCIDADES = ([21.79433, 34.80063, 41.20200, 44.20045, 45.46000, 50.72317,
                52.12600, 53.86418, 57.41000, 68.97000, 85.05748, 96.94500,
                105.31080, 108.98480, 119.86700]
               if os.environ.get("VELOCIDADES_PROF") else
               [25.0, 40.0, 55.0, 70.0, 85.0, 100.0, 115.0])
SAUDES = [100, 90, 80, 70, 60, 50]             # grade do TCC
PISTAS = [1, 2, 3, 4]


def mfcc20_1000(a8, fs):
    """Reamostra para 1000 Hz e extrai os 20 atributos, exatamente como o
    conversor faz na inferencia."""
    if abs(fs - 1000.0) > 1e-6:
        fr = Fraction(1000.0 / fs).limit_denominator(5000)
        a8 = resample_poly(a8, fr.numerator, fr.denominator)
    fp = int(round(gm.FRAME_S * 1000.0)); hp = fp // 2
    fb = gm.build_mel_filterbank(fp, 1000.0)
    mf = gm.mfcc_frames(np.asarray(a8, float), 1000.0, fb, fp, hp)
    return [v for j in range(gm.N_MFCC) for v in (mf[:, j].mean(), mf[:, j].std())]


def uma_semente(semente):
    linhas = []
    t0 = time.time()
    for cn in PISTAS:
        for vel in VELOCIDADES:
            dt = 1.0 / (10 * (vel / 3.6) * doe.nmax)
            # as saudes de um mesmo (pista, velocidade) compartilham a via
            road_seed = int(semente * 1000 + cn * 10 + VELOCIDADES.index(vel))
            for saude in SAUDES:
                a8 = simular(cn, vel, saude, dt, T_SIM, corrigir_kv=True,
                             road_seed=road_seed)
                f20 = mfcc20_1000(a8, 1.0 / dt)
                linhas.append(dict(semente=semente, pista_cn=cn, vel_kmh=vel,
                                   deg_pct=saude, fs_orig=1.0 / dt,
                                   **{f"mfcc_assento_{j//2}_{'mean' if j%2==0 else 'std'}": v
                                      for j, v in enumerate(f20)}))
    df = pd.DataFrame(linhas)
    SAIDA.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAIDA / f"herbertdom_seed{semente:04d}.csv", index=False)
    return semente, len(df), time.time() - t0


def main():
    n_sem = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    sementes = list(range(1, n_sem + 1))
    total = n_sem * len(PISTAS) * len(VELOCIDADES) * len(SAUDES)
    print(f"{n_sem} sementes x {len(PISTAS)} pistas x {len(VELOCIDADES)} velocidades "
          f"x {len(SAUDES)} saudes = {total} simulacoes")
    print(f"T = {T_SIM} s, dt = 1/(10*v*nmax) (o do professor), Kv corrigido")
    print(f"{n_proc} processos -> {SAIDA}\n")
    t0 = time.time()
    with Pool(n_proc) as pool:
        for sem, n, dur in pool.imap_unordered(uma_semente, sementes):
            print(f"  semente {sem:3d}: {n:4d} sims em {dur/60:5.1f} min "
                  f"(decorrido {(time.time()-t0)/60:.1f} min)")
    print(f"\nconcluido em {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main()
