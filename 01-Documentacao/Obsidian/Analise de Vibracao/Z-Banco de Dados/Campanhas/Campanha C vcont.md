---
tipo: campanha
campanha: "C, velocidades contínuas"
simulacoes: 4320
por_classe: "1080"
sementes: "as da C: 1000 a 3900"
velocidades: "seis por semente, sorteadas entre 20 e 120 km/h (180 valores distintos)"
saude: "grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 %"
pasta: "02-Scripts/Python/dados/mfcc_vcont"
uso: "base do sistema final e da referência"
aliases:
  - "Campanha C, velocidades contínuas"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha C, velocidades contínuas
> 4 320 simulações · 1080 por classe de via · uso: base do sistema final e da referência

## O que a define

A campanha C refeita só com outra regra de velocidade. Como a partição é por semente, nenhuma velocidade de teste aparece no treino.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis por semente, sorteadas entre 20 e 120 km/h (180 valores distintos) |
| Saúde | grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 % |
| Sementes | as da C: 1000 a 3900 |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[5.2 Estagio 1 - classe de via]], [[5.5 Sistema final]] e [[5.6 Linhas de base e validacao cruzada]]: Tabelas 3, 7 e 8.
- [[Regressao de Ridge]]: o exemplo calculado do começo ao fim usa a simulação 250094 desta campanha (semente 3500, teste).

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc_vcont`
- Versionado: `mfcc_seed<N>.csv`.
- Partição: treino nas sementes 1000 a 2700, validação de 2800 a 3300, teste de 3400 a 3900.
- Gerada por `python 02-Scripts/Python/1_simulacao/gerar_campanha_vcont.py 30 4`.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
