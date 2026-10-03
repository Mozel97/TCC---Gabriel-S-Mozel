# Mapa da estrutura antiga para a nova (03/10/2026)

A estrutura antiga ocupava esta mesma pasta (`TCC---Gabriel-S-Mozel/`), e o conteúdo antigo
inteiro, como estava em 03/10/2026, está em `99-Lixo/pasta_antiga_ate_2026-10-03/`. Os arquivos
rastreados mudaram de lugar por
`git mv`, e o histórico de cada um continua acessível com `git log --follow <caminho novo>`.
"Lixo" significa `99-Lixo/<subpasta>`, fora do git e só na cópia local; o índice está em
`99-Lixo/LEIA-ME.md`.

## Raiz

| Antigo | Novo |
|---|---|
| `README.md`, `.gitignore` | reescritos na raiz; os antigos estão em lixo `documentacao_original/` |
| `Template_Monografia_TCC____Eng__MEC_UFRGS/` | `01-Documentacao/LaTeX/` (sem `build/`, que foi para lixo `regeraveis/latex_build`) |
| `Template_Monografia_..._ORIGINAL.tar.gz` | `01-Documentacao/Versoes-anteriores/template_UFRGS_original.tar.gz` |
| `TCC_Gabriel_Mozel_LaTeX_UFRGS.zip` | lixo `regeraveis/` (refazer a partir de `01-Documentacao/LaTeX/`) |
| `TCC___Gabriel_S__Mozel.pdf` | lixo `inuteis/` (PDF corrompido desde abril) |
| `Mozel/ObservacoesManiais.txt` | lixo `inuteis/` (vazio) |
| `diario/` | lixo `duplicatas/diario_da_raiz` (cópia idêntica de `TCC_Final/04_DIARIO`) |
| `Databricks/` (fora do git) | `02-Scripts/Python/versoes_antigas/databricks/` (e-mail trocado por `<usuario>`); original em lixo `originais_com_dados_pessoais/` |
| `.vscode/settings.json` | mantido (caminho do LaTeX atualizado) |

## Código

| Antigo | Novo |
|---|---|
| `Python/DoE_Simulacoes.py`, `perfilestrada.py` | `02-Scripts/Python/1_simulacao/` |
| `Python/herbert/{regerar_tudo, _driver_doe, _driver_offgrid, gerar_campanha_vcont, gerar_campanha_generica}.py` | `02-Scripts/Python/1_simulacao/` |
| `Python/gerar_dataset_mfcc.py`; `TCC_Final/01_CODIGO/features/mfcc_generico.py` | `02-Scripts/Python/2_atributos/` |
| `Python/{Comparacao_Modelos, Degradacao_Classificador_Pipeline, LSTM_Pipeline, LSTM_PhysicsAux_Pipeline, NARX_Pipeline, PINN_Degradacao_Pipeline, Pipeline_SoAssento, Regressao_Degradacao_Pipeline}.py` | `02-Scripts/Python/3_modelos/` |
| `Python/herbert/{comparacao_so_assento, treinar_generico, reconstruir_chassi}.py` | `02-Scripts/Python/3_modelos/` |
| `Python/{Inferencia_Dados, Teste_ForaDaGrade}.py`, `Python/Teste_Final2.py` | `02-Scripts/Python/4_avaliacao/` (o `Teste_Final2.py` passou a se chamar `Teste_Final.py`) |
| `Python/Teste_Final.py` | lixo `superados/` (quebrava com graus fora da grade) |
| `Python/herbert/{convergencia_dt, testar_todos_modelos}.py` | `02-Scripts/Python/4_avaliacao/` |
| `TCC_Final/01_CODIGO/analise/{Analise_Modal, Erro_por_Condicao, Robustez_Aquisicao, Sabatina_Confundidores, Sensibilidade_Passo, Teste_ForaDaGrade_vcont, Validacao2_Reexecucao, Vies_por_Nivel, linhas_de_base}.py` | `02-Scripts/Python/4_avaliacao/` |
| `Python/{Figura_ModeloFinal_SoAssento, Figuras_Espectro_MFCC, Figuras_Esquemas, Figuras_LaTeX}.py`, `Python/herbert/figuras_fundamentacao.py` | `02-Scripts/Python/5_figuras/` |
| `TCC_Final/01_CODIGO/analise/{Figura_FFT_Degradacao, Figura_Fluxograma_Campo, Figura_Graus_Liberdade, Figuras_Erro_por_Condicao}.py` | `02-Scripts/Python/5_figuras/` |
| `TCC_Final/codigo_final/` | `02-Scripts/Python/6_diagnostico/pacote_banca/` |
| `TCC_Final/06_EXEMPLOS/` | `02-Scripts/Python/6_diagnostico/exemplos/` (o `rodar_exemplos.sh` foi para `02-Scripts/Shell/`) |
| `Python/{exportar_csv_intercambio, interop_csv}.py`, `TCC_Final/05_INTERCAMBIO/README.md` | `02-Scripts/Python/6_diagnostico/intercambio/` |
| `TCC_Final/05_INTERCAMBIO/exemplos/` (fora do git) | lixo `dados_desatualizados/intercambio_exemplos` (anteriores à correção) |
| `Python/herbert/responder_pasta.py` | `02-Scripts/Python/6_diagnostico/` |
| `Python/herbert/exportar_documento.py`; `TCC_Final/LATEX_TCC/{gerar_preview.py, formulas_inline_para_texto.py, mathjax.js}` | `02-Scripts/Python/7_documento/` |
| `Python/herbert/{avaliar_herbert, converter_herbert, experimento_controlado, replicar_rf_professor, gerar_campanha_herbert, treinar_dominio_herbert}.py`, `Python/herbert/README.md` | `02-Scripts/Python/dados_orientador/` |
| `Python/script_manual/conversao_herbert.py` | `02-Scripts/Python/dados_orientador/conversao_manual.py` |
| `Python/DoE_Simulacoes.py.bak-antes-correcao` | `02-Scripts/Python/versoes_antigas/DoE_Simulacoes_antes_da_correcao_2026-09-10.py` |
| `Python/notebook.ipynb`; `MATLAB/resultados/_csv_to_parquet.py` | `02-Scripts/Python/versoes_antigas/` (`leitura_npz.ipynb`, `csv_para_parquet.py`) |
| `Python/herbert/{mfcc_generico, linhas_de_base}.py` | lixo `duplicatas/` (iguais às de `TCC_Final/01_CODIGO`, menos o caminho) |
| `Python/requirements.txt`, `TCC_Final/01_CODIGO/requirements.txt` | `requirements.txt` da raiz (versões fixadas); os antigos no lixo |
| `TCC_Final/01_CODIGO/` (cópias de `Python/`, `.bak`, `.m` repetidos, README) | lixo `duplicatas/01_CODIGO/` |
| `Python/herbert/regerar_tudo.sh` | `02-Scripts/Shell/regerar_tudo.sh` (reescrito sobre o `regerar_tudo.py`) |
| novo | `02-Scripts/Python/caminhos.py`, `02-Scripts/Shell/reproduzir.sh` |
| `MATLAB/{DoE_Simulacoes, perfilestrada}.m` | `02-Scripts/MATLAB/simulacao/` |
| `Referencias/Redes Neurais artificiais/*.m`, `redeNARX_treinada.mat` | `02-Scripts/MATLAB/base_Fedatto/` |
| `HERBERT/VehicleSuspensionDamageClassification/` (sem o dataset) | `02-Scripts/MATLAB/projeto_orientador/` (o `rbf.m` vazio foi para lixo `inuteis/`) |
| `Python/herbert/conferir_base.py` | `03-QA/verificacao/` |

## Modelos

| Antigo | Novo |
|---|---|
| `Python/models/` | `02-Scripts/Python/modelos_treinados/` |
| `Python/herbert/modelo_generico/`, `modelo_dominio_herbert/` | `02-Scripts/Python/modelos_treinados/` |
| `TCC_Final/03_RESULTADOS/modelos_treinados/` | fundido: idênticos em lixo `duplicatas/03_RESULTADOS_modelos/`; nas divergências (11 arquivos de `pinn_degradacao` e o `degradacao/split_indices_deg.json`), a versão mais antiga, sempre a de `03_RESULTADOS`, em lixo `modelos_divergentes/` |

## Dados

| Antigo | Novo |
|---|---|
| `TCC_Final/02_DADOS/brutos/campanha_A_fase_variavel/seed_<N>/` (fora do git) | **movido** para `02-Scripts/Python/dados/resultados_<N>/` |
| `TCC_Final/02_DADOS/brutos/campanha_B_fase_fixa/seed_700/` (fora do git) | **movido** para `02-Scripts/Python/dados/resultados_fixedphase/` |
| `TCC_Final/02_DADOS/processados/features_mfcc/campanha_{C,D,E,F}_*` | `dados/mfcc`, `mfcc_5pp`, `mfcc_5pp_f10`, `mfcc_5pp_f15` (copiados) |
| `Python/dados/{mfcc_vcont, mfcc_offgrid_vcont, mfcc_offgrid}` (fora do git) | `dados/` (copiados, agora versionados) |
| `Python/dados/mfcc_5pp_f5` | lixo `duplicatas/` (idêntica a `mfcc_5pp`) |
| `TCC_Final/02_DADOS/processados/features_janela`, `.../campanha_G_mfcc_fora_da_grade`, `TCC_Final/02_DADOS/metadados` | lixo `dados_desatualizados/` (anteriores à correção; os atuais são `dados/resultados_*/dataset_ML.csv`, `doe_log.csv` e `dados/mfcc_offgrid`) |
| `Python/herbert/{campanha, campanha_vprof, campanha_generica}` | `dados/campanha_herbertdom`, `campanha_herbertdom_vprof`, `campanha_generica` |
| `HERBERT/.../dataset/`, `Python/herbert/{dataset_1, dataset_2, convertido}` | `dados/orientador/{dataset_original, dataset_1, dataset_2, convertido}` (saíram do git) |

## Resultados e QA

| Antigo | Novo |
|---|---|
| `TCC_Final/03_RESULTADOS/metricas/` | `03-QA/metricas/` |
| `Python/herbert/{predicoes_*.csv, relatorio_todos_modelos.csv}` | `03-QA/metricas/orientador/` |
| `Python/herbert/linhas_de_base.json` | lixo `duplicatas/` (idêntico ao de `03-QA/metricas/`) |
| `Python/logs/`, `TCC_Final/01_CODIGO/analise/logs/` | `03-QA/logs/` |
| `TCC_Final/03_RESULTADOS/logs_execucao/` | lixo `duplicatas/logs_execucao/` (todos idênticos aos de `Python/logs`) |
| `Python/herbert/*.log` | `03-QA/logs/campanhas/` |
| `TCC_Final/03_RESULTADOS/figuras/`, `TCC_Final/03_FIGURAS/` | `03-QA/figuras/` |
| `Revisor/` | `03-QA/revisoes/` (relatórios renomeados com a data na frente) |

## Documentação

| Antigo | Novo |
|---|---|
| `TCC_Final/04_DIARIO/` (26 entradas) | `01-Documentacao/Markdown/diario/` (5 arquivos por fase, texto integral, e a linha do tempo); originais em lixo `documentacao_original/04_DIARIO` |
| `TCC_Final/00_DOCUMENTACAO/` (14 documentos), `TCC_Final/README.md`, `TUTORIAL.md`, READMEs de `02_DADOS` e `03_RESULTADOS` | `01-Documentacao/Markdown/metodo/` (6 documentos); originais em lixo `documentacao_original/` |
| `TCC_Final/LATEX_TCC/{TCC_artefato_revisado.html, TCC_Gabriel_Mozel.pdf, .docx, apendice_A7_...html}` | `01-Documentacao/Versoes-anteriores/2026-09-15_relatorio_85_paginas/` |
| `TCC_Final/LATEX_TCC/TCC_Gabriel_Mozel_20paginas.docx` | `01-Documentacao/Versoes-anteriores/2026-10-01_versao_20_paginas/` |
| `TCC_Final/LATEX_TCC/TCC_preview.pdf` | `01-Documentacao/Versoes-anteriores/2026-09-03_previa_relatorio/` (o `.html` foi para lixo `superados/`) |
| `TCC_Final/LATEX_TCC/{main.tex, referencias.bib, sections/, images/}` | `01-Documentacao/Versoes-anteriores/2026-09_latex_v1/` |
| `TCC_Final/LATEX_TCC/TCC_artefato_revisado.html.bak-*` (8) | lixo `backups_html/` |
| `TCC_Final/LATEX_TCC/01 - Revisão Bibliografica/` | `01-Documentacao/Referencias/artigos/` (saiu do git; lista em `Referencias/README.md`) |
| `TCC_Final/TCC-Mecanica-RELATORIO-2026-1(1).docx` | `01-Documentacao/Versoes-anteriores/modelo_DEMEC_relatorio_2026-1.docx` |
| `TCC_Final/TCC_CIC_UFRGS__Template/`, `.~lock...docx#` | lixo `inuteis/` |
