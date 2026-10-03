# 04_DIARIO — Diário cronológico de desenvolvimento

Registro em ordem cronológica das decisões, erros e correções. Útil para a seção
de discussão do TCC e para entender **por que** cada escolha foi feita.

| Data | Arquivo | Conteúdo |
|---|---|---|
| 08/04 | `2026-04-08_analise_narx.md` | Primeira rodada NARX; diagnóstico do estágio 2 |
| 08/04 | `2026-04-08_analise_lstm.md` | Primeira rodada LSTM; comparativo com NARX |
| 08/04 | `2026-04-08_comparativo_resultados_e_melhorias.md` | Consolidação e plano de correções |
| 09/04 | `2026-04-09_inferencia_dados_independentes.md` | Generalização em 5 campanhas inéditas |
| 09/04 | `2026-04-09_resumo_completo_tcc.md` | Resumo geral do ciclo de desenvolvimento |
| 26/08 | `2026-08-26_exportacao_parquet_e_setup_ambiente.md` | Infraestrutura de dados |
| 01/09 | `2026-09-01_lstm_physics_aux_estagio2.md` | Perdas auxiliares de Ott et al. (2025) |
| 01/09 | `2026-09-01_revisao_matlab_python.md` | **Revisão da conversão MATLAB→Python; achado da fase da via** |
| 02/09 | `2026-09-02_pinn_mfcc_degradacao.md` | **MFCC + PINN — solução final** |
| 02/09 | `2026-09-02_grade_5pp_resolucao.md` | **Estudo de resolução — grade de 5 pp (11 classes)** |
| 02/09 | `2026-09-02_quadro_mfcc_e_regressao.md` | **Comprimento do quadro MFCC; regressão supera classificação — modelo final** |
| 03/09 | `2026-09-03_teste_fora_da_grade.md` | **Teste em graus inéditos (73 %, 81 %…) — a regressão interpola, a classificação quantiza** |
| 10/09 | `2026-09-10_correcoes_simulador_e_grade_de_velocidades.md` | **Duas correções contra a base validada; defeito da grade de 6 velocidades; modelo genérico** |
| 14/09 | `2026-09-14_revisao_critica_e_plano_de_testes.md` | **Revisão crítica; linhas de base e teste de permutação; catálogo de 40 testes de confiança** |
| 14/09 | `2026-09-14_tutorial_exemplos_e_comparacao_por_condicao.md` | **Tutorial e exemplos; FFT por grau; 20 GL; oito métodos por velocidade, grau e via; robustez a ruído; efeito de borda corrigido** |
| 15/09 | `2026-09-15_sabatina_banca_perguntas_respostas_referencias.md` | **Sabatina simulada: oito linhas de ataque com pergunta, resposta, referência e ação; o sistema não vê amortecedor gasto, lê nível a ~16 p.p./dB, e rugosidade entre classes custa 20–50 p.p.** |
| 15/09 | `2026-09-15_versao_definitiva_dos_resultados.md` | **Versão definitiva: Resumo, Abstract, tabelas e conclusão passam a usar uma só execução (velocidades contínuas, 3,19 p.p.); arquivos de métricas de 03/09 substituídos; fora da grade refeito com os modelos definitivos** |
| 15/09 | `2026-09-15_validacao2_reexecutada.md` | **Validação 2 reexecutada com os modelos definitivos sobre as mesmas 48 condições: final 6,53 p.p. (2,70 sem dois erros de via a 20 km/h), referência 4,75, genérico 3,42; o 3,44 vira registro histórico não verificado** |
| 15/09 | `2026-09-15_formulas_em_linha_como_texto.md` | **Campos que sumiam na extração do PDF ("é de %", "( )"): 181 fórmulas em linha convertidas em texto; zero campos vazios no novo PDF** |
| 15/09 | `2026-09-15_correspondencia_matlab_python.md` | **Correspondência MATLAB–Python: 1.2, 3.1, 6.4, B.5 e B.7 passam a afirmar só conferência de código; B.5 atualizada (Kv e m13 corrigidos em 10/09); V3 declarado fora do escopo** |
| 28/09 | `escrita-tcc/2026-09-28_estrutura_20_paginas.md` | Primeira versão da estrutura das 20 páginas — **superada pela entrada seguinte** |
| 28/09 | `escrita-tcc/2026-09-28_estrutura_final_20_paginas.md` | **Estrutura FINAL das 20 páginas: orçamento do orientador cruzado com os apontamentos do Revisor. Seção 6.3 nova (o sistema lê 97,2 % com amortecedor a 50 %; Estágio 2 lê nível a ~16 p.p./dB), quatro limitações ausentes do texto, correções obrigatórias em 3.3 (Δt), 3.5 (logaritmo) e no resumo, sete regras contra a "cara de IA", cinco bugs de código** |
| 01/10 | `escrita-tcc/2026-10-01_apontamentos_do_orientador_e_reescrita.md` | **35 apontamentos do orientador sobre o artefato, convertidos em ações: o modelo oficial do DEMEC limita o corpo a 15 páginas e não 20; a degradação conjunta de rigidez e amortecimento passa a ser declarada como hipótese idealizada; travessões eliminados; Caso de Estudo fundido à Metodologia; conclusão reduzida a uma página** |
| 01/10 | `escrita-tcc/2026-10-01_versao_latex_template_oficial.md` | **Versão em LaTeX sobre o template oficial da disciplina, sete capítulos, corpo em 20 páginas mais sete linhas; o template exige XeLaTeX e datatool 3.x, o que impediu compilar localmente, e a paginação foi medida por harness com fonte metricamente compatível** |
| 02/10 | `escrita-tcc/2026-10-02_ciclo_de_verificacao_dos_dados.md` | **Ciclo de verificação do texto de 20 páginas contra os dados: 29 passagens corrigidas, entre elas a Tabela 2 fabricada por escala, a comparação de modelos com números anteriores à correção do simulador e paráfrases bibliográficas sem base; análise modal e sensibilidade ao passo salvas no repositório; capítulos em 1, 2, 5, 2, 6, 3 e 1 páginas** |
| 02/10 | `escrita-tcc/2026-10-02_ajuste_15_paginas_e_revisao.md` | **Corpo ajustado às 15 páginas oficiais (1, 1, 4, 1, 5, 2 e 1; 14,82 no PDF compilado com XeLaTeX e Times New Roman, 8,6 linhas de folga). Revisão contra os dados: o 3,69 da varredura não era de saúde inédita, o ruído MEMS eleva o erro do sistema final para 8,7 a 14,6 p.p., o buraco troca a classe em 2 de 18 registros, e as figuras da cascata e do sistema final estavam desatualizadas ou mal legendadas; sete figuras regeradas por `Python/Figuras_LaTeX.py`** |

As três entradas de 02–03/09 contêm os achados metodológicos centrais do
método; a de 10/09 corrige duas divergências do simulador contra a base
validada e documenta um defeito de delineamento na grade de velocidades; a de
14/09 submete tudo a uma leitura crítica, situa os resultados contra linhas de
base triviais e organiza num só lugar os testes que ainda faltam. A de 15/09
submete o trabalho a uma banca simulada e responde a cada ataque com número —
e encontra três fraquezas que nenhuma revisão anterior havia medido.

> **Correção a um registro anterior.** O diário de 01/09 afirma que a anomalia
> da matriz `Kv` estava "presente identicamente em MATLAB e Python". Está
> errado — o MATLAB sempre esteve correto, e a divergência foi introduzida pela
> conversão. Ver a entrada de 10/09, seção 2.
