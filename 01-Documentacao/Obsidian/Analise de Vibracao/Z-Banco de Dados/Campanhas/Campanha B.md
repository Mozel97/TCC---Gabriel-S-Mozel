---
tipo: campanha
campanha: "B"
simulacoes: 144
por_classe: "36"
sementes: "700 (1 semente)"
velocidades: "seis fixas: 20, 40, 60, 80, 100 e 120 km/h"
saude: "grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 %"
pasta: "02-Scripts/Python/dados/resultados_fixedphase"
uso: "validação da correção do simulador"
aliases:
  - "Campanha B"
tags:
  - dados/campanha
---

> [!abstract] Tabela C.1, campanha B
> 144 simulações · 36 por classe de via · uso: validação da correção do simulador

## O que a define

Fase fixa: os seis níveis de saúde de um mesmo par de via e velocidade compartilham a realização de perfil (grupo de semente igual a 6). É a primeira campanha com o delineamento pareado.

| Fator | Valores |
|---|---|
| Classes de via | A, B, C e D, em partes iguais |
| Velocidades | seis fixas: 20, 40, 60, 80, 100 e 120 km/h |
| Saúde | grade de 10 p.p.: 50, 60, 70, 80, 90 e 100 % |
| Sementes | 700 (1 semente) |
| Duração | 30 s a 1 kHz por simulação |

## Uso no TCC

- [[4.2 Geracao dos dados e delineamento]]: validação da correção do simulador.
- [[5.1 Assinatura espectral]] e [[3.5 MFCC]]: as Figuras 3 e 2 são calculadas sobre os sinais desta campanha (`Figuras_LaTeX.py`).
- [[6.4 Cadeia completa]]: as 48 condições da validação 2 vêm desta campanha, com perfis ausentes de qualquer treino.

## Arquivos

- Pasta: `02-Scripts/Python/dados/resultados_fixedphase`
- Versionado: `dataset_ML.csv` e `doe_log.csv`.
- Fora do git: os `.npz`, cerca de 2,1 GB. Recriar com `bash 02-Scripts/Shell/regerar_tudo.sh B`.

Todas as campanhas: [[C - Campanhas de simulacao]] · descrição completa em `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.
