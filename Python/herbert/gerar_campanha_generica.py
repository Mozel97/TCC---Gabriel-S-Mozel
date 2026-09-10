"""
=============================================================================
CAMPANHA GENERICA — SO COM A PARAMETRIZACAO DO PROPRIO TCC
=============================================================================
Nenhum dado do professor entra aqui. A simulacao usa a parametrizacao deste
trabalho — T = 30 s, dt = 0,001 s, grade de 6 niveis de saude — com duas
mudancas, ambas voltadas a operar em veiculo real:

  1. `Kv` CORRIGIDO. A linha 2 da submatriz de rigidez passa a usar k3*w e
     k4*w, como no MATLAB de referencia. O Python deste projeto usava c3*w e
     c4*w, o que reduz o acoplamento arfagem/rolagem do eixo traseiro por um
     fator de 26 a 45 e altera a amplitude no assento em ~15 %. Um modelo que
     va para um veiculo real precisa ser ajustado sobre a dinamica correta.

  2. ALEATORIZACAO DE DOMINIO na aquisicao. De cada simulacao saem varias
     "leituras" com taxa de amostragem, duracao e ruido de sensor sorteados,
     imitando hardware desconhecido:

        taxa      150 a 1000 Hz   (celular, aquisicao automotiva, bancada)
        duracao   12 a 30 s       (janela util nem sempre completa)
        ruido     100 a 400 ug/raiz(Hz)  (faixa de acelerometro MEMS)

     A simulacao continua sendo feita a 1000 Hz, que resolve todos os modos do
     modelo; a taxa sorteada e aplicada por reamostragem, que e o que um
     hardware faz. Isto NAO reproduz erro de integracao — esse e defeito de
     quem gera os dados, nao condicao de campo.

Os atributos saem do extrator invariante `mfcc_generico`, cuja FFT esta
escalada para PSD.

Uso:  python gerar_campanha_generica.py [n_sementes] [n_processos]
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
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
import DoE_Simulacoes as doe
from experimento_controlado import simular
import mfcc_generico as mg

SAIDA = RAIZ / "Python" / "herbert" / "campanha_generica"
T_SIM = 30.0
DT_SIM = 0.001
# A velocidade e sorteada por semente, nao fixada numa grade: um veiculo real
# trafega em qualquer velocidade, e a grade de 6 valores deixava o modelo com
# apenas 6 pontos de apoio para uma variavel que modula tudo.
N_VELOCIDADES = 6
VEL_FAIXA = (20.0, 120.0)
SAUDES = [100, 90, 80, 70, 60, 50]
PISTAS = [1, 2, 3, 4]

N_VISTAS = 5                       # leituras aleatorias por simulacao
FS_FAIXA = (150.0, 1000.0)
DUR_FAIXA = (12.0, 30.0)
# A faixa comeca em zero de proposito. Com o piso anterior de 100 ug/raizHz o
# modelo so via sinal ruidoso em baixa velocidade, onde o sinal e fraco
# (RMS ~0,17 m/s2 contra sigma ~0,05), e aprendia a encolher a predicao ali.
RUIDO_UG = (0.0, 400.0)            # densidade em ug/raiz(Hz)
G = 9.81


def vista(a8, rng, primeira):
    """Uma leitura: ruido de sensor, reamostragem e recorte de duracao.
    A primeira vista e sempre a condicao limpa de 1000 Hz e 30 s, para que o
    conjunto de treino contenha o caso nominal."""
    if primeira:
        return np.asarray(a8, float), DT_SIM and 1.0 / DT_SIM, T_SIM, 0.0

    dens = rng.uniform(*RUIDO_UG) * 1e-6 * G          # m/s^2 por raiz(Hz)
    sigma = dens * np.sqrt((1.0 / DT_SIM) / 2.0)
    x = np.asarray(a8, float) + rng.normal(0.0, sigma, size=len(a8))

    fs_alvo = rng.uniform(*FS_FAIXA)
    fr = Fraction(fs_alvo / (1.0 / DT_SIM)).limit_denominator(500)
    x = resample_poly(x, fr.numerator, fr.denominator)
    fs = (1.0 / DT_SIM) * fr.numerator / fr.denominator

    dur = rng.uniform(*DUR_FAIXA)
    n = int(round(dur * fs))
    if n < len(x):
        ini = rng.integers(0, len(x) - n + 1)
        x = x[ini:ini + n]
    return x, fs, len(x) / fs, dens


def uma_semente(semente):
    rng = np.random.default_rng(10_000 + semente)
    velocidades = np.sort(rng.uniform(*VEL_FAIXA, size=N_VELOCIDADES))
    linhas, t0 = [], time.time()
    for cn in PISTAS:
        for iv, vel in enumerate(velocidades):
            vel = float(vel)
            road_seed = int(semente * 1000 + cn * 10 + iv)
            for saude in SAUDES:
                a8 = simular(cn, vel, saude, DT_SIM, T_SIM,
                             corrigir_kv=True, road_seed=road_seed)
                for v in range(N_VISTAS):
                    x, fs, dur, dens = vista(a8, rng, primeira=(v == 0))
                    try:
                        f20, nq = mg.atributos20(x, fs)
                    except ValueError:
                        continue
                    linhas.append(dict(semente=semente, vista=v, pista_cn=cn,
                                       vel_kmh=vel, deg_pct=saude, fs=fs,
                                       duracao_s=dur, ruido=dens, n_quadros=nq,
                                       **dict(zip(mg.NOMES20, f20))))
    df = pd.DataFrame(linhas)
    SAIDA.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAIDA / f"generica_seed{semente:04d}.csv", index=False)
    return semente, len(df), time.time() - t0


def main():
    n_sem = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    n_proc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    n_sims = n_sem * len(PISTAS) * N_VELOCIDADES * len(SAUDES)
    print(f"{n_sim_txt(n_sims)} simulacoes x {N_VISTAS} leituras = "
          f"{n_sims*N_VISTAS} amostras de treino")
    print(f"T = {T_SIM} s, dt = {DT_SIM} s (parametrizacao do TCC), Kv corrigido")
    print(f"velocidades sorteadas por semente: {N_VELOCIDADES} em "
          f"{VEL_FAIXA[0]:.0f}-{VEL_FAIXA[1]:.0f} km/h "
          f"({n_sem*N_VELOCIDADES} valores distintos na campanha)")
    print(f"leituras sorteadas: {FS_FAIXA[0]:.0f}-{FS_FAIXA[1]:.0f} Hz | "
          f"{DUR_FAIXA[0]:.0f}-{DUR_FAIXA[1]:.0f} s | "
          f"{RUIDO_UG[0]:.0f}-{RUIDO_UG[1]:.0f} ug/raizHz")
    print(f"{n_proc} processos -> {SAIDA}\n")
    t0 = time.time()
    with Pool(n_proc) as pool:
        for sem, n, dur in pool.imap_unordered(uma_semente, range(1, n_sem + 1)):
            print(f"  semente {sem:3d}: {n:5d} amostras em {dur/60:5.1f} min "
                  f"(decorrido {(time.time()-t0)/60:.1f} min)")
    print(f"\nconcluido em {(time.time()-t0)/60:.1f} min")


def n_sim_txt(n):
    return f"{n}"


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main()
