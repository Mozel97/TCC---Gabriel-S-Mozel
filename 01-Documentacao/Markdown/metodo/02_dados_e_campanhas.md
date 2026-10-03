# 02. Dados e campanhas de simulação

Condensa os antigos `03_metodologia_geracao_dados.md`, `08_catalogo_de_dados.md` e
`TCC_Final/02_DADOS/README.md`. Todos os dados ficam em `02-Scripts/Python/dados/`; o mapa
pasta → campanha também está no cabeçalho de `02-Scripts/Python/caminhos.py`.

## 2.1 Plano de experimentos

Fatorial completo por rodada (semente): 4 classes de via × 6 velocidades × 6 níveis de saúde
= **144 simulações**, cada uma com 30 s a 1 kHz. Os laços são aninhados na ordem
via → velocidade → saúde, de modo que as simulações consecutivas de um par (via, velocidade)
diferem só na saúde. Na grade de 5 p.p. são 11 níveis e 264 simulações por rodada.

## 2.2 Campanhas

| Campanha | Pasta em `dados/` | Sementes | Simulações | Grupo de semente | O que é versionado | Uso |
|---|---|---|---|---|---|---|
| A, fase variável | `resultados_10` … `resultados_60` | 10, 15, …, 60 | 1 584 | 1 | `dataset_ML.csv`, `doe_log.csv` (os `.npz`, 23 GB, não) | classificação da via; testes independentes |
| B, fase fixa | `resultados_fixedphase` | 700 | 144 | 6 | idem (`.npz`, 2,1 GB, não) | validação da correção; figuras de espectro; validação 2 (48 condições) |
| C, MFCC | `mfcc` | 1000, 1100, …, 3900 | 4 320 | 6 | CSV | comparação de modelos (grade de seis velocidades) |
| D, MFCC 5 p.p., quadro 5 s | `mfcc_5pp` | 5000, …, 7900 | 7 920 | 11 | CSV | estudo de resolução |
| E, F, quadros 10 e 15 s | `mfcc_5pp_f10`, `mfcc_5pp_f15` | as de D | (mesma passada de D) | 11 | CSV | estudo de comprimento de quadro |
| G, saúde fora da grade | `mfcc_offgrid` | 8000, 8100, 8200 | 432 | 6 | CSV | teste fora da grade (55, 63, 73, 81, 88 e 95 %) |
| **C contínua** | `mfcc_vcont` | 1000, …, 3900 | 4 320 | 6 | CSV | **sistema final e referência** |
| **G contínua** | `mfcc_offgrid_vcont` | 8000, 8100, 8200 | 432 | 6 | CSV | **teste fora da grade do sistema final** |
| genérica | `campanha_generica` | 1 a 12 | sorteada | n/a | CSV | modelo genérico (ruído, taxa e duração sorteados) |
| domínio do orientador | `campanha_herbertdom`, `_vprof` | 1 a 12 | sorteada | n/a | CSV | retreino na parametrização do orientador |
| dados do orientador | `orientador/` | n/a | 840 + 200 | n/a | nada (terceiros) | testes externos |

O "banco principal" citado no texto, de **14 400 simulações**, é A + B + C + D + G (as E e F
saem da mesma passada de D). As versões contínuas de C e G foram geradas depois, com as mesmas
condições, exceto as velocidades: seis por semente, sorteadas uniformemente entre 20 e
120 km/h (`gerar_campanha_vcont.py`). As 180 velocidades da C contínua são distintas, e como a
partição é por semente, nenhuma velocidade de teste aparece no treino.

Conjuntos simulados na hora, sem gravação de sinal:

| Estudo | Script | Tamanho |
|---|---|---|
| campanha fatorial (11 velocidades × 11 níveis × 4 vias) | `4_avaliacao/Erro_por_Condicao.py` | 484 |
| varredura de velocidade (15 velocidades × vias B, C × saúde 70, 90 %) | `5_figuras/figuras_fundamentacao.py` | 60 |
| sensibilidade ao passo | `4_avaliacao/Sensibilidade_Passo.py` | 10 casos × 2 passos |
| confundidores e montagem do sensor | `4_avaliacao/Sabatina_Confundidores.py` | 12 a 18 por caso |
| robustez à aquisição | `4_avaliacao/Robustez_Aquisicao.py` | 6 por condição |

## 2.3 Delineamento pareado

Com uma semente diferente por simulação, comparar dois níveis de saúde significa comparar duas
realizações diferentes da via. A variabilidade entre realizações encobre o efeito da
degradação: a correlação entre atributos de janela e saúde ficava abaixo de 0,13 dentro de
cada velocidade.

A partir da campanha B, `seed_group_size` igual ao número de níveis faz as simulações de um
par (via, velocidade) compartilharem a realização de via (Seção 1.5). Consequência: as
simulações de um grupo **não são independentes**, e toda partição em treino, validação e teste
é feita **por semente**, nunca por simulação.

## 2.4 Partição

- **Por semente** (todas as campanhas de MFCC): das 30 rodadas, 18 para treino, 6 para
  validação e 6 para teste. Na C contínua, validação = sementes 2800 a 3300 e teste = 3400 a
  3900, isto é, 2 592 / 864 / 864 simulações. Os índices estão em
  `modelos_treinados/*/resultados.json`.
- **Por simulação, estratificada por via × saúde** (só nos pipelines de abril e no
  classificador da campanha B): 96 / 24 / 24 simulações por campanha, sem compartilhar
  janelas de uma mesma série.

## 2.5 Formatos

**`sim_<id>_pista<A-D>_vel<km/h>_deg<saúde>.npz`** (um por simulação, ~15 MB). Escalares:
`sim_id`, `pista`, `cn`, `vel_kmh`, `vel`, `deg_pct`, `degf`, `k1`, `c1`, `k1_nom`, `c1_nom`,
`dt`, `fs`, `n_pts`, `T`, `rms_chassi`, `rms_assento`, `rms_cerebro`. Séries: `tempo`;
`xt`, `vt`, `at` (20 × 30 000); `Ub`, `Ubp` (4 × 30 000); `afloor`.

```python
import numpy as np
d = np.load("02-Scripts/Python/dados/resultados_fixedphase/sim_001_pistaA_vel020_deg100.npz")
a_chassi, a_assento, fs = d["at"][0], d["at"][7], float(d["fs"])
```

**`dataset_ML.csv`** (uma linha por janela de 1 s com passo de 0,5 s; 59 janelas por
simulação): `sim_id`, `pista_cn`, `vel_kmh`, `deg_pct`, `k1_Nm` e `c1_Nsm` (metadados; **não
usar como entrada**, pois são função do alvo), `rms_acc_chassi_win`, `rms_acc_assento_win`,
`rms_acc_cerebro_win` (não usar: sensor inexistente), `peak_acc_assento`, `kurtosis_assento`,
`crest_assento`, `transm_assento`, `peak_rel_chassi`.

**`mfcc_seed<N>.csv`** (uma linha por simulação): `sim_id` (= `seed_idx`·10 000 + id),
`seed_base`, `pista_cn`, `vel_kmh`, `deg_pct`, `n_frames`, e para *j* = 0…9:
`mfcc_assento_<j>_mean`, `mfcc_assento_<j>_std`, `mfcc_chassi_<j>_mean`,
`mfcc_chassi_<j>_std` (40 atributos).

**`doe_log.csv`** (uma linha por simulação): `sim_id`, `pista`, `cn`, `velocidade_kmh`,
`degradacao_pct`, `k1_Nm`, `c1_Nsm`, `Gn0`, `rms_acc_chassi`, `rms_acc_assento`,
`rms_acc_cerebro`, `n_pontos`, `dt`, `fs_efetiva`.

Campanhas genérica e do orientador: além das colunas de MFCC do assento, `semente`, `vista`,
`fs`, `duracao_s` e `ruido` (genérica) ou `fs_orig` (orientador).

## 2.6 Custo computacional

| Etapa | Tempo |
|---|---|
| uma simulação (30 s, 20 GL) | ~2,3 s, um núcleo |
| uma rodada de 144 com `.npz` | ~6 min (a compressão domina) |
| uma rodada de 144 só com MFCC | ~4 a 5 min |
| campanha C completa (30 rodadas, 4 processos) | ~35 min |
| regeração completa (`regerar_tudo.sh`) | ~2,5 h + ~40 min das contínuas |

Use `OMP_NUM_THREADS=1` por processo: as matrizes são 20 × 20, e o paralelismo interno do BLAS
só cria disputa entre processos. Os scripts de regeração já fazem isso.
