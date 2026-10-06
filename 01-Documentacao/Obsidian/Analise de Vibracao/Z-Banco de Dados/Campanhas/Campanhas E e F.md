---
tipo: campanha
campanha: "E e F"
simulacoes: 0
por_classe: "as da D"
sementes: "as da D"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "grade de 5 p.p."
pasta: "02-Scripts/Python/dados/mfcc_5pp_f10 e mfcc_5pp_f15"
uso: "estudo do comprimento de quadro"
aliases:
  - "Campanha E e F"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha E e F
> nenhuma simulação nova (reaproveita as 7 920 da D) · uso: estudo do comprimento de quadro

## O que a define

As mesmas simulações da [[Campanha D]], com os coeficientes extraídos em quadros de 10 s (E) e de 15 s (F). Não acrescentam simulações.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | grade de 5 p.p. |
| Sementes | as da D |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- Só na Tabela C.1, em [[C - Campanhas de simulacao]].

## Arquivos

- Pasta: `02-Scripts/Python/dados/mfcc_5pp_f10 e mfcc_5pp_f15`
- Versionado: `mfcc_seed<N>.csv` em cada pasta.
- Modelos atuais: `so_assento_mfcc_5pp_f10` e `regressao_mfcc_5pp_f10`.

## Observação

Do repositório (`metodo/04`, Seção 4.3): na grade de 5 p.p. com quadro de 10 s, a Ridge acerta 71,78 % das faixas, com erro contínuo de 2,10 p.p., e mantém a ordem de desempenho das outras formulações.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
