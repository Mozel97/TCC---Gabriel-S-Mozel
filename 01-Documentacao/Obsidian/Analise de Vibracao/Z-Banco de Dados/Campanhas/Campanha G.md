---
tipo: campanha
campanha: "G (teste fora da grade)"
simulacoes: 432
por_classe: "108"
sementes: "8000, 8100 e 8200 (3 sementes)"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "55, 63, 73, 81, 88 e 95 %, níveis ausentes do treino"
pasta: "02-Scripts/Python/dados/mfcc_offgrid"
uso: "resposta a níveis de saúde não vistos"
aliases:
  - "Campanha G (teste fora da grade)"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha G (teste fora da grade)
> 432 simulações · 108 por classe de via · uso: resposta a níveis de saúde não vistos

## O que a define

Seis níveis de saúde fora da grade de treino, com as velocidades da grade fixa.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | 55, 63, 73, 81, 88 e 95 %, níveis ausentes do treino |
| Sementes | 8000, 8100 e 8200 (3 sementes) |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[5.7 Saude fora da grade]]: Figura 6, regressão com 432 valores distintos contra 6 rótulos da classificação.

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc_offgrid`
- Versionado: `mfcc_seed<N>.csv`.
- Métricas: `03-QA/metricas/teste_fora_da_grade.csv`.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
