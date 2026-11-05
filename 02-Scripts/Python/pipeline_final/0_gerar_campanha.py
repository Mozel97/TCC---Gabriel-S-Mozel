"""
=============================================================================
PASSO 0 — GERACAO DA CAMPANHA DE TREINO — TCC Gabriel S. Mozel
=============================================================================
Simula a campanha C com velocidades continuas e grava os atributos que o
1_treinar.py usa: dados/mfcc_vcont/mfcc_seed<semente>.csv, um por rodada.

Cada rodada (semente de via 1000, 1100, ..., 3900) cobre
      4 classes de via (A a D)
    x 6 velocidades sorteadas entre 20 e 120 km/h a partir da propria semente
    x 6 niveis de saude (100, 90, ..., 50 %)
    = 144 simulacoes de 30 s a 1000 Hz no modelo de 20 graus de liberdade.
As 6 saudes de um mesmo par (via, velocidade) rodam sobre o MESMO perfil de
via, o que isola o efeito da degradacao (delineamento pareado). As 30
rodadas somam 4.320 simulacoes e 180 velocidades distintas.

Copia de 1_simulacao/gerar_campanha_vcont.py (campanha principal, sem a
opcao --offgrid) com a gravacao de 2_atributos/gerar_dataset_mfcc.gerar. A
fisica vem do simulador.py desta pasta (modelo de 20 GL e perfil de via) e
os atributos do mfcc.py, o mesmo extrator do 2_classificar.py. As colunas do
chassi sao gravadas como no original; o sistema final usa so as do assento.

Custo: ~1,7 s por simulacao, cerca de 2 h de CPU para as 30 rodadas,
divididas entre os processos (~30 min com 4).

A pasta dados/ ja traz os 30 CSVs, copia dos versionados em
02-Scripts/Python/dados/mfcc_vcont. Rodadas cujo CSV ja existe sao puladas,
para nao sobrescreve-los por engano; --refazer regera mesmo assim. Para gerar
em outra pasta, defina TCC_DADOS: o 1_treinar.py le da mesma variavel.

Uso:  python 0_gerar_campanha.py [n_rodadas] [n_processos] [--refazer]
      (padrao: 30 rodadas, 4 processos)
=============================================================================
"""
import os                                             # variáveis de ambiente (TCC_DADOS e OMP_NUM_THREADS)
import sys                                            # argumentos da linha de comando
import time                                           # cronômetro das rodadas
from multiprocessing import Pool                      # roda várias rodadas em paralelo
from pathlib import Path                              # caminhos de arquivos

import numpy as np                                    # sorteio das velocidades e vetores
import pandas as pd                                   # monta e grava o CSV

import mfcc                                           # extrator de atributos desta pasta
import simulador as sim                               # modelo de 20 GL desta pasta

AQUI = Path(__file__).resolve().parent                # pasta deste script (pipeline_final)
DADOS = Path(os.environ.get("TCC_DADOS", AQUI / "dados"))  # pipeline_final/dados, ou a pasta indicada em TCC_DADOS
CAMPANHA = "mfcc_vcont"                               # subpasta da campanha final
VEL_FAIXA = (20.0, 120.0)                             # faixa das velocidades sorteadas [km/h]
N_VEL = 6                                             # velocidades por rodada
SEMENTE_0, PASSO_SEMENTE = 1000, 100                  # primeira semente e passo: rodadas 1000, 1100, ..., 3900


def uma_rodada(tarefa):                               # simula e grava uma rodada; roda dentro de um processo do Pool
    """Simula as 144 condicoes de uma rodada e grava o CSV de atributos."""
    seed_base, seed_idx, saida = tarefa               # semente da rodada, posição dela (0 a 29) e pasta de saída
    # velocidades sorteadas de forma reprodutivel a partir da propria semente
    rng = np.random.default_rng(seed_base)            # gerador semeado pela rodada: sempre as mesmas velocidades
    velocidades = sorted(float(v) for v in rng.uniform(*VEL_FAIXA, size=N_VEL))  # 6 velocidades uniformes entre 20 e 120 km/h, em ordem

    frame_pts = int(round(mfcc.FRAME_S / sim.dt))     # quadro de 5 s = 5000 amostras
    hop_pts = int(round(mfcc.HOP_S / sim.dt))         # avanço de 2,5 s = 2500 amostras (50 % de sobreposição)
    fb = mfcc.build_mel_filterbank(frame_pts, sim.fs) # banco mel, montado uma vez por rodada

    linhas, sim_id, t0 = [], 0, time.time()           # linhas do CSV, contador de simulações e início do cronômetro
    for ip in range(len(sim.pista_classes)):          # cada classe de via (0=A ... 3=D)
        for vel_kmh in velocidades:                   # cada velocidade sorteada
            for deg_pct in sim.degradacoes:           # cada nível de saúde (laço mais interno)
                sim_id += 1                           # numera a simulação dentro da rodada (1 a 144)
                # as saúdes de um mesmo (via, velocidade) compartilham o perfil de via
                road_seed = seed_base + 1 + (sim_id - 1) // len(sim.degradacoes)  # mesma semente de via para as 6 saúdes do par
                a_chassi, a_assento = sim.simular(ip, vel_kmh, deg_pct, road_seed)  # 30 s de aceleração do chassi e do assento

                mf_assento = mfcc.mfcc_frames(a_assento, sim.fs, fb, frame_pts, hop_pts)  # coeficientes de cada quadro do assento (11 x 10)
                mf_chassi = mfcc.mfcc_frames(a_chassi, sim.fs, fb, frame_pts, hop_pts)    # coeficientes de cada quadro do chassi
                linha = {                                                  # uma linha do CSV
                    "sim_id":    seed_idx * 10000 + sim_id,                # identificador único: posição da rodada x 10000 + nº da simulação
                    "seed_base": seed_base,                                # semente da rodada, que define a partição treino/val/teste
                    "pista_cn":  sim.pista_cn[ip],                         # classe da via (1 a 4): alvo do estágio 1
                    "vel_kmh":   vel_kmh,                                  # velocidade [km/h]: entrada dos dois estágios
                    "deg_pct":   deg_pct,                                  # saúde [%]: alvo do estágio 2
                    "n_frames":  len(mf_assento),                          # quantos quadros entraram na agregação
                }                                                          # fim do dicionário da linha
                # agregação por simulação: média e desvio de cada coeficiente entre quadros
                for j in range(mfcc.N_MFCC):                               # cada um dos 10 coeficientes
                    linha[f"mfcc_assento_{j}_mean"] = mf_assento[:, j].mean()  # média no assento
                    linha[f"mfcc_assento_{j}_std"]  = mf_assento[:, j].std()   # desvio no assento
                    linha[f"mfcc_chassi_{j}_mean"]  = mf_chassi[:, j].mean()   # média no chassi (não usada pelo sistema final)
                    linha[f"mfcc_chassi_{j}_std"]   = mf_chassi[:, j].std()    # desvio no chassi (não usado pelo sistema final)
                linhas.append(linha)                                       # acumula a linha

    pd.DataFrame(linhas).to_csv(saida / f"mfcc_seed{seed_base}.csv", index=False)  # grava as 144 linhas da rodada
    return seed_base, velocidades, time.time() - t0   # para o resumo: semente, velocidades e duração [s]


def main():                                           # programa principal
    args = [a for a in sys.argv[1:] if not a.startswith("--")]  # argumentos posicionais, sem as opções --
    n_rodadas = int(args[0]) if args else 30          # quantas rodadas (padrão: as 30)
    n_proc = int(args[1]) if len(args) > 1 else 4     # quantos processos em paralelo (padrão: 4)
    refazer = "--refazer" in sys.argv                 # regerar também as rodadas que já têm CSV?

    saida = DADOS / CAMPANHA                          # pasta de saída: dados/mfcc_vcont
    saida.mkdir(parents=True, exist_ok=True)          # cria a pasta se não existir
    tarefas = [(SEMENTE_0 + i * PASSO_SEMENTE, i, saida) for i in range(n_rodadas)]  # (semente, posição, pasta) de cada rodada

    print("PASSO 0 — campanha C, velocidades contínuas")  # título
    print(f"  {n_rodadas} rodadas x 4 vias x {N_VEL} velocidades x {len(sim.degradacoes)} saúdes "  # tamanho da campanha
          f"= {n_rodadas * 4 * N_VEL * len(sim.degradacoes)} simulações")                          #   em simulações
    print(f"  saída: {saida}")                        # onde os CSVs serão gravados
    if not refazer:                                   # proteção contra sobrescrever
        existentes = [t for t in tarefas if (saida / f"mfcc_seed{t[0]}.csv").exists()]  # rodadas que já têm CSV
        if existentes:                                # se houver alguma
            print(f"  {len(existentes)} rodadas já têm CSV e foram puladas "  # avisa quantas foram puladas
                  f"(use --refazer para regerar)")    #   e como forçar
        tarefas = [t for t in tarefas if t not in existentes]  # fica só com as que faltam
    if not tarefas:                                   # nada a fazer
        print("nada a gerar: todas as rodadas já existem")  # avisa
        return                                        # e termina
    print(f"  {len(tarefas)} rodadas a simular, {n_proc} processos\n")  # o que vai rodar

    t0 = time.time()                                  # início do cronômetro geral
    todas = []                                        # velocidades de todas as rodadas, para o resumo
    with Pool(n_proc) as pool:                        # abre os processos paralelos
        for sb, vels, dur in pool.imap_unordered(uma_rodada, tarefas):  # recebe cada rodada assim que ela termina
            todas += vels                             # acumula as velocidades
            print(f"  rodada {sb}: {dur/60:5.1f} min | velocidades "    # informa a rodada e a duração
                  + " ".join(f"{v:.1f}" for v in vels), flush=True)     #   e as velocidades, sem esperar o buffer
    todas = np.array(sorted(todas))                   # velocidades em ordem crescente
    print(f"\n  {len(todas)} velocidades distintas, de {todas.min():.1f} a "  # cobertura de velocidades:
          f"{todas.max():.1f} km/h")                  #   da menor à maior
    if len(todas) > 1:                                # com mais de uma velocidade
        print(f"  maior intervalo sem cobertura: {np.diff(todas).max():.1f} km/h")  # maior buraco entre velocidades vizinhas
    print(f"concluído em {(time.time() - t0)/60:.1f} min")  # tempo total
    print("próximo passo: python 1_treinar.py")       # o que rodar depois


if __name__ == "__main__":                            # só roda quando chamado como script (os processos do Pool importam o arquivo sem rodar isto)
    os.environ.setdefault("OMP_NUM_THREADS", "1")     # uma thread de álgebra linear por processo, para os processos não disputarem núcleos
    main()                                            # executa o programa
