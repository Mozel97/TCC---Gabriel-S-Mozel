---
tipo: agenda
fonte:
  - 01-Documentacao/Markdown/diario/00_linha_do_tempo.md
  - 01-Documentacao/Markdown/historico_de_versoes.md
aliases:
  - Cronograma
  - Fases do TCC
tags:
  - agenda
---

> [!info] Fora do LaTeX
> Resumo das seis fases do diário (`01-Documentacao/Markdown/diario/`) e das versões do texto. O texto integral de cada fase fica no arquivo indicado. Esta nota substitui a pasta "05 - Cronograma" do cofre antigo.

## Fases do trabalho

| Fase | Período | O que aconteceu | Arquivo do diário |
|---|---|---|---|
| 1 | abril de 2026 | NARX e LSTM sobre descritores estatísticos de janela: a via sai, a saúde não ($R^2 \approx 0$) | `01_abril_NARX_e_LSTM.md` |
| 2 | 26/08 a 03/09 | coeficientes cepstrais, PINN, delineamento pareado; a regressão de Ridge supera a classificação; primeiro teste fora da grade | `02_agosto_setembro_MFCC_PINN_e_regressao.md` |
| 3 | 10/09 | correção do simulador (`Kv` e `m13`), 14 400 simulações regeradas; a grade de seis velocidades escondia um colapso entre seus pontos; campanha com velocidades contínuas | `03_10-09_correcao_do_simulador_e_velocidades_continuas.md` |
| 4 | 14 e 15/09 | linhas de base, permutação, catálogo de testes, sabatina simulada, versão definitiva dos resultados (3,19 p.p.), validação 2 | `04_14-15-09_revisao_validacoes_e_resultados_definitivos.md` |
| 5 | 28/09 a 02/10 | escrita: de 85 para 20 e depois 15 páginas; apontamentos do orientador; LaTeX no template oficial | `05_28-09_a_02-10_escrita_do_texto.md` |
| 6 | 03/10 | reorganização do repositório em 01-Documentacao, 02-Scripts e 03-QA; reprodução conferida bit a bit | `06_03-10_reorganizacao_do_repositorio.md` |

## Depois da fase 6

| Data | Evento | Onde |
|---|---|---|
| 04/10 | slides da defesa e revisão de banca contra o modelo do DEMEC | `03-QA/apresentacao/`, [[Apontamentos da banca]] |
| 05/10 | criação deste cofre a partir do TCC em LaTeX | [[00-Inicio]] |
| 05/10 | correções no LaTeX: legendas abaixo das figuras, unidades nas equações, lista de siglas | [[Apontamentos da banca]] |

## Versões do texto

| Data | Versão | Onde está |
|---|---|---|
| 03/09 | primeira prévia do relatório longo | `Versoes-anteriores/2026-09-03_previa_relatorio/` |
| setembro | primeira versão em LaTeX (classe `article`) | `Versoes-anteriores/2026-09_latex_v1/` |
| 15/09 | relatório longo, 85 páginas | `Versoes-anteriores/2026-09-15_relatorio_85_paginas/` |
| 01/10 | versão de 20 páginas, pedida pelo orientador | `Versoes-anteriores/2026-10-01_versao_20_paginas/` |
| 02/10 | versão de 15 páginas no template oficial, a atual | `01-Documentacao/LaTeX/` |

As pastas de versões ficam em `01-Documentacao/`. Detalhes em `01-Documentacao/Markdown/historico_de_versoes.md`.

## Evolução dos números principais

| Data | Marco | Erro do sistema só assento |
|---|---|---|
| 03/09 | primeiro teste fora da grade | 3,98 p.p. fora da grade |
| 10/09 | simulador corrigido | 4,06 → 3,21 p.p. |
| 10/09 | velocidades contínuas | 3,21 → 3,19 p.p. |
| 15/09 | versão definitiva: uma só execução em todo o texto | 3,19 p.p. |

Fonte: `metodo/04_resultados.md`, Seção 4.9. Números de antes de 10/09 são registro histórico.

## Notas diárias

As notas diárias novas ficam nesta pasta, no formato `AAAA-MM-DD`, com o modelo [[Modelo Diario]].
