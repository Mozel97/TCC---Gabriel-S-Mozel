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
