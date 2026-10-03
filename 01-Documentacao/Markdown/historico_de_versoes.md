# Histórico de versões

Datas de 2026. O processo de cada etapa está no diário (`diario/`); aqui fica o que existe de
cada versão e onde está.

## Texto do TCC

| Data | Versão | Onde está |
|---|---|---|
| 03/09 | Primeira prévia do relatório longo | `Versoes-anteriores/2026-09-03_previa_relatorio/TCC_preview.pdf` |
| setembro | Primeira versão em LaTeX (classe `article`), com seções, imagens e anexos MATLAB | `Versoes-anteriores/2026-09_latex_v1/` (`main.tex`, `sections/`, `images/`, `referencias.bib`) |
| 14/09 | Apêndice A.7, versão paralela | `Versoes-anteriores/2026-09-15_relatorio_85_paginas/apendice_A7_versao_paralela_2026-09-14.html` |
| 15/09 | **Relatório longo (85 páginas)**, versão final em HTML, PDF e DOCX | `Versoes-anteriores/2026-09-15_relatorio_85_paginas/` |
| 01/10 | **Versão de 20 páginas** (DOCX), pedida pelo orientador | `Versoes-anteriores/2026-10-01_versao_20_paginas/` |
| 02/10 | **Versão de 15 páginas** em LaTeX no template oficial (atual) | `LaTeX/` (prévia compilada em `LaTeX/PREVIA_compilada_XeLaTeX.pdf`) |

Modelos oficiais: `Versoes-anteriores/modelo_DEMEC_relatorio_2026-1.docx` (relatório do
DEMEC) e `Versoes-anteriores/template_UFRGS_original.tar.gz` (template LaTeX da disciplina,
intacto). As ferramentas do relatório longo (prévia HTML, exportação para PDF e DOCX,
conversão de fórmulas) estão em `02-Scripts/Python/7_documento/`.

Os oito backups intermediários do HTML do relatório longo (`bak-antes-teoria`, `-revisao`,
`-v10`, `-v11`, `-validacao2`, `-formulas-inline`, `-matlab-python`, `-atualizacao`) e a prévia
em HTML estão em `99-Lixo/` e no histórico do git.

## Código

| Data | Versão | Onde está |
|---|---|---|
| abril | DoE, NARX, LSTM e inferência no Databricks | `02-Scripts/Python/versoes_antigas/databricks/` |
| abril | DoE em MATLAB do autor; base de Fedatto (2019) | `02-Scripts/MATLAB/simulacao/`, `02-Scripts/MATLAB/base_Fedatto/` |
| 26/08 a 09/09 | Python local: campanhas A a G, MFCC, PINN, Ridge, cascata | `02-Scripts/Python/` (estado atual) |
| até 10/09 | Simulador com `Kv` e `m13` divergentes | `02-Scripts/Python/versoes_antigas/DoE_Simulacoes_antes_da_correcao_2026-09-10.py` |
| 10/09 | Simulador corrigido; velocidades contínuas; modelo genérico | `1_simulacao/DoE_Simulacoes.py`, `gerar_campanha_vcont.py`, `gerar_campanha_generica.py` |
| 14 e 15/09 | Validações (linhas de base, fatorial, robustez, confundidores, validação 2) | `02-Scripts/Python/4_avaliacao/` |
| 01 e 02/10 | Análise modal, sensibilidade ao passo, viés por nível, figuras do LaTeX | `4_avaliacao/`, `5_figuras/Figuras_LaTeX.py` |
| 03/10 | Reorganização: caminhos unificados (`caminhos.py`), `reproduzir.sh` | toda a pasta `02-Scripts/` |

## Modelos treinados

Em `02-Scripts/Python/modelos_treinados/`. "Antes da correção" quer dizer treinado com dados
do simulador anterior a 10/09: são registro histórico. Para refazê-los com o simulador atual,
rode o script indicado.

| Modelo | Treinado em | Estado | Script |
|---|---|---|---|
| `so_assento_mfcc_vcont` (**sistema final**) | 10/09 13:05 | atual | `Pipeline_SoAssento.py mfcc_vcont` |
| `regressao_mfcc_vcont` (**referência**) | 10/09 13:05 | atual | `Regressao_Degradacao_Pipeline.py mfcc_vcont` |
| `so_assento_mfcc`, `regressao_mfcc` | 10/09 | atual, grade de seis velocidades | idem, com `mfcc` |
| `so_assento_mfcc_5pp_f10`, `regressao_mfcc_5pp_f10` | 10/09 | atual, grade de 5 p.p. | idem, com `mfcc_5pp_f10` |
| `regressao_mfcc_5pp`, `regressao_mfcc_5pp_f15` | 02/09 | antes da correção | `Regressao_Degradacao_Pipeline.py mfcc_5pp` (ou `mfcc_5pp_f15`) |
| `pinn_degradacao_mfcc`, `pinn_degradacao_mfcc_vcont` | 10/09 | atual | `PINN_Degradacao_Pipeline.py mfcc` (ou `mfcc_vcont`) |
| `pinn_degradacao_mfcc_5pp`, `_5pp_f10`, `_5pp_f15` | 02/09 | antes da correção | `PINN_Degradacao_Pipeline.py mfcc_5pp` (etc.) |
| `pinn_degradacao` | 01 e 02/09 | antes da correção (atributos de janela) | `PINN_Degradacao_Pipeline.py` |
| `modelo_generico` | 10/09 | atual | `treinar_generico.py` |
| `modelo_dominio_herbert` | 09 e 10/09 | atual | `dados_orientador/treinar_dominio_herbert.py` |
| `degradacao` | 02/09 | antes da correção | `Degradacao_Classificador_Pipeline.py` |
| `physics_aux` | 01/09 | antes da correção | `LSTM_PhysicsAux_Pipeline.py` |
| `lstm_*`, `narx_*`, `scaler_*` | 08/04 | antes da correção | `LSTM_Pipeline.py`, `NARX_Pipeline.py` (sementes 1, 15 e 35) |

As datas vêm dos `resultados.json` (`gerado_em`) e dos nomes dos logs em `03-QA/logs/`.

## Repositório

Até 03/10 o trabalho ficou em `TCC---Gabriel-S-Mozel/`, com pastas `Python/`, `TCC_Final/`,
`HERBERT/`, `MATLAB/`, `Revisor/` e outras. Em 03/10 foi reorganizado nesta estrutura, no mesmo
repositório do GitHub e com o histórico preservado. A correspondência arquivo a arquivo está em
`mapa_antigo_novo.md`.
