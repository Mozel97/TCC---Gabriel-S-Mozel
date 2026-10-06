---
tipo: campanha
campanha: "C"
simulacoes: 4320
por_classe: "1080"
sementes: "1000, 1100, …, 3900 (30 sementes)"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 %"
pasta: "02-Scripts/Python/dados/mfcc"
uso: "comparação entre modelos"
aliases:
  - "Campanha C"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha C
> 4 320 simulações · 1080 por classe de via · uso: comparação entre modelos

## O que a define

Coeficientes cepstrais sem gravação do sinal bruto; 30 sementes; delineamento pareado (grupo de semente igual a 6).

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 % |
| Sementes | 1000, 1100, …, 3900 (30 sementes) |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[5.4 Comparacao entre modelos]]: Tabela 5, cinco formulações com a mesma partição.
- [[4.3 Atributos, particao e validacao]]: partição por semente, 18 para treino, 6 para validação e 6 para teste (2 592, 864 e 864 simulações).

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc`
- Versionado: `mfcc_seed<N>.csv`, uma linha por simulação.
- Recriar uma semente: `OMP_NUM_THREADS=1 python 02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 1000 0`.

## Observação

Na grade fixa de velocidades, o modelo erra 76,44 p.p. entre os pontos da grade ([[6.3 Implicacoes do delineamento]]). Por isso a campanha foi refeita com velocidades contínuas: [[Campanha C vcont]].

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
