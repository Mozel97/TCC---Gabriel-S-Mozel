"""
=============================================================================
CAMPANHA COM VELOCIDADES CONTINUAS
=============================================================================
A campanha C do trabalho usa seis velocidades fixas — 20, 40, 60, 80, 100 e
120 km/h — no treino E no teste. A varredura de 10/09 mostrou que o modelo
ajustado sobre essa grade colapsa em velocidades intermediarias abaixo de
60 km/h: 179 p.p. de erro a 30 km/h e cerca de 50 p.p. entre 45 e 56, com o
Estagio 1 errando a classe da via junto. Acima de 60 km/h ele interpola bem.

O defeito nunca apareceu porque o conjunto de teste reutiliza as mesmas seis
velocidades do treino. Num veiculo real a velocidade e continua.

Esta campanha sorteia as velocidades por semente, de forma continua entre 20 e
120 km/h. Com 30 sementes sao 180 velocidades distintas em vez de seis, e o
particionamento por semente garante que as do teste nao aparecem no treino —
ou seja, passa a haver, tambem, teste de generalizacao em velocidade.

Nada mais muda: mesma fisica, mesmo dt de 0,001 s, mesma grade de degradacao,
mesmo agrupamento de semente de via que mantem o delineamento pareado.

Uso:  python gerar_campanha_vcont.py [n_sementes] [n_processos] [passo_pp]
      python gerar_campanha_vcont.py --offgrid          (campanha G)
=============================================================================
"""
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
PYDIR = RAIZ / "Python"
sys.path.insert(0, str(PYDIR))

VEL_FAIXA = (20.0, 120.0)
N_VEL = 6                      # mesmo numero de velocidades por semente
OFFGRID = "--offgrid" in sys.argv
DEG_OFFGRID = [95, 88, 81, 73, 63, 55]


def uma_semente(args):
    seed_base, seed_idx = args
    import DoE_Simulacoes as doe
    import gerar_dataset_mfcc as gm

    # velocidades sorteadas de forma reprodutivel a partir da propria semente
    rng = np.random.default_rng(seed_base)
    doe.velocidades_kmh = sorted(float(v) for v in rng.uniform(*VEL_FAIXA, size=N_VEL))
    if OFFGRID:
        doe.degradacoes = DEG_OFFGRID

    sub = "mfcc_offgrid_vcont" if OFFGRID else "mfcc_vcont"
    saida = Path(gm.__file__).resolve().parent / "dados" / sub
    saida.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    gm.gerar(seed_base, seed_idx, {gm.FRAME_S: saida}, [gm.FRAME_S])
    return seed_base, doe.velocidades_kmh, time.time() - t0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n_sem = int(args[0]) if args else (3 if OFFGRID else 30)
    n_proc = int(args[1]) if len(args) > 1 else 4

    base = 8000 if OFFGRID else 1000
    tarefas = [(base + i * 100, (900 if OFFGRID else 0) + i) for i in range(n_sem)]

    print(f"{'CAMPANHA G (graus fora da grade)' if OFFGRID else 'CAMPANHA C'} "
          f"— velocidades continuas")
    print(f"  {n_sem} sementes x 4 pistas x {N_VEL} velocidades x "
          f"{len(DEG_OFFGRID) if OFFGRID else 6} graus = "
          f"{n_sem*4*N_VEL*(len(DEG_OFFGRID) if OFFGRID else 6)} simulacoes")
    print(f"  velocidades sorteadas em {VEL_FAIXA[0]:.0f}-{VEL_FAIXA[1]:.0f} km/h, "
          f"{n_sem*N_VEL} valores distintos")
    print(f"  {n_proc} processos\n")

    t0 = time.time()
    todas = []
    with Pool(n_proc) as pool:
        for sb, vels, dur in pool.imap_unordered(uma_semente, tarefas):
            todas += vels
            print(f"  semente {sb}: {dur/60:5.1f} min | velocidades "
                  + " ".join(f"{v:.1f}" for v in vels), flush=True)
    todas = np.array(sorted(todas))
    print(f"\n  {len(todas)} velocidades distintas, de {todas.min():.1f} a "
          f"{todas.max():.1f} km/h")
    print(f"  maior intervalo sem cobertura: {np.diff(todas).max():.1f} km/h")
    print(f"concluido em {(time.time()-t0)/60:.1f} min")


if __name__ == "__main__":
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    main()
