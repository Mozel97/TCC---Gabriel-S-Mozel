---
tipo: campanha
campanha: "A"
simulacoes: 1584
por_classe: "396"
sementes: "10, 15, 20, …, 60 (11 sementes)"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 %"
pasta: "02-Scripts/Python/dados/resultados_10 … resultados_60"
uso: "classificação da via"
aliases:
  - "Campanha A"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha A
> 1 584 simulações · 396 por classe de via · uso: classificação da via

## O que a define

Fase variável: cada simulação tem a sua própria realização de perfil (grupo de semente igual a 1). 11 sementes de 144 simulações.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 % |
| Sementes | 10, 15, 20, …, 60 (11 sementes) |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[4.2 Geracao dos dados e delineamento]]: "a campanha A, com 1 584 em onze realizações de via, usada na classificação da via".

## Arquivos

- Pasta: `02-Scripts/Python/dados/resultados_10 … resultados_60`
- Versionado: `dataset_ML.csv` (descritores de janela) e `doe_log.csv` de cada pasta.
- Fora do git: os sinais brutos `.npz`, cerca de 23 GB. Recriar com `bash 02-Scripts/Shell/regerar_tudo.sh A`.

## Observação

Também usada nos testes independentes do primeiro ciclo (abril). Sem o delineamento pareado, dois níveis de saúde vêm de realizações diferentes da via, e a variabilidade entre perfis encobre a degradação.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
