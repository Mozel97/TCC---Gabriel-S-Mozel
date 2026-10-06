---
tipo: campanha
campanha: "G, velocidades contínuas"
simulacoes: 432
por_classe: "108"
sementes: "as da G: 8000, 8100 e 8200"
velocidades: "sorteadas entre 20 e 120 km/h"
saude: "55, 63, 73, 81, 88 e 95 %"
pasta: "02-Scripts/Python/dados/mfcc_offgrid_vcont"
uso: "teste fora da grade do sistema final"
aliases:
  - "Campanha G, velocidades contínuas"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha G, velocidades contínuas
> 432 simulações · 108 por classe de via · uso: teste fora da grade do sistema final

## O que a define

A campanha G refeita com velocidades sorteadas.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | sorteadas entre 20 e 120 km/h |
| Saúde | 55, 63, 73, 81, 88 e 95 % |
| Sementes | as da G: 8000, 8100 e 8200 |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[5.7 Saude fora da grade]]: 3,00 p.p. com sensor único e 2,38 na referência, ambos com a classe predita.

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc_offgrid_vcont`
- Versionado: `mfcc_seed<N>.csv`.
- Métricas: `03-QA/metricas/teste_fora_da_grade_vcont.csv`.
- Gerada por `python 02-Scripts/Python/1_simulacao/gerar_campanha_vcont.py --offgrid`.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
