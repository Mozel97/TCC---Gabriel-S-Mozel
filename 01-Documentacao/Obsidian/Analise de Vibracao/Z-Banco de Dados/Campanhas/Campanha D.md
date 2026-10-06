---
tipo: campanha
campanha: "D"
simulacoes: 7920
por_classe: "1980"
sementes: "5000 a 7900 (30 sementes)"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "grade de 5 p.p.: 11 níveis de 50 a 100 %"
pasta: "02-Scripts/Python/dados/mfcc_5pp"
uso: "estudo de resolução, não reportado no TCC"
aliases:
  - "Campanha D"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha D
> 7 920 simulações · 1980 por classe de via · uso: estudo de resolução, não reportado no TCC

## O que a define

Grade de saúde de 5 p.p., 30 sementes, quadro de 5 s.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | grade de 5 p.p.: 11 níveis de 50 a 100 % |
| Sementes | 5000 a 7900 (30 sementes) |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[4.2 Geracao dos dados e delineamento]]: entra na soma das 14 400 simulações, "em um estudo de resolução não reportado".

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc_5pp`
- Versionado: `mfcc_seed<N>.csv`.
- Recriar: `OMP_NUM_THREADS=1 python 02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 5000 100 5`.

## Observação

O item 35 de [[Apontamentos da banca]] pede reportar a D ou tirá-la da conta.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
