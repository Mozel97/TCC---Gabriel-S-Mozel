# Linha do tempo do TCC

Resumo de uma linha por entrada do diário. O texto integral de cada entrada está no arquivo
da fase indicada.

## Fase 1: abril de 2026 (`01_abril_NARX_e_LSTM.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 08/04 | análise NARX | Primeira rodada NARX; diagnóstico do Estágio 2 |
| 08/04 | análise LSTM | Primeira rodada LSTM; comparação com o NARX |
| 08/04 | comparativo e melhorias | Consolidação e plano de correções |
| 09/04 | inferência em dados independentes | Generalização em 5 campanhas inéditas |
| 09/04 | resumo completo | Resumo geral do primeiro ciclo |

## Fase 2: 26/08 a 03/09 (`02_agosto_setembro_MFCC_PINN_e_regressao.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 26/08 | exportação parquet e ambiente | Infraestrutura de dados |
| 01/09 | LSTM com perdas auxiliares | Perdas auxiliares de Ott et al. (2025) |
| 01/09 | revisão MATLAB → Python | Revisão da conversão; o achado da fase da via e o delineamento pareado |
| 02/09 | MFCC e PINN | Coeficientes cepstrais e a PINN de duas cabeças |
| 02/09 | grade de 5 p.p. | Estudo de resolução com 11 classes |
| 02/09 | quadro MFCC e regressão | Comprimento do quadro; a regressão de Ridge supera a classificação |
| 03/09 | teste fora da grade | Graus inéditos (73 %, 81 %…): a regressão interpola, a classificação quantiza |

## Fase 3: 10/09 (`03_10-09_correcao_do_simulador_e_velocidades_continuas.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 10/09 | correções do simulador e grade de velocidades | `Kv` e `m13` corrigidos contra a base; 14 400 simulações regeradas; a grade de seis velocidades escondia um colapso entre seus pontos; campanha com velocidades contínuas; modelo genérico |

## Fase 4: 14 e 15/09 (`04_14-15-09_revisao_validacoes_e_resultados_definitivos.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 14/09 | revisão crítica e plano de testes | Linhas de base, permutação, catálogo de 40 testes de confiança |
| 14/09 | tutorial, exemplos e comparação por condição | Exemplos; FFT por grau; 20 GL; oito métodos por velocidade, grau e via; robustez a ruído; efeito de borda corrigido |
| 15/09 | sabatina | Oito linhas de ataque da banca, com resposta e número: o sistema não vê amortecedor gasto, lê nível a ~16 p.p./dB e erra 20 a 50 p.p. em rugosidade entre classes |
| 15/09 | versão definitiva dos resultados | Todo o texto passa a usar uma só execução (velocidades contínuas, 3,19 p.p.) |
| 15/09 | validação 2 reexecutada | Final 6,53 p.p. (2,70 sem dois erros de via a 20 km/h), referência 4,75, genérico 3,42 |
| 15/09 | fórmulas em linha | 181 fórmulas em linha do relatório longo convertidas em texto |
| 15/09 | correspondência MATLAB–Python | O texto passa a afirmar só a conferência de código |

## Fase 5: 28/09 a 02/10 (`05_28-09_a_02-10_escrita_do_texto.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 28/09 | estrutura de 20 páginas (primeira) | Superada pela seguinte |
| 28/09 | estrutura final de 20 páginas | Orçamento do orientador cruzado com o revisor; regras contra a "cara de IA" |
| 01/10 | apontamentos do orientador | 35 apontamentos convertidos em ações; o limite oficial é de 15 páginas |
| 01/10 | versão LaTeX no template oficial | Sete capítulos no template da disciplina |
| 02/10 | ciclo de verificação dos dados | 29 passagens corrigidas contra os dados |
| 02/10 | ajuste às 15 páginas e revisão | Corpo com 14,82 páginas; figuras regeradas sem travessões; ruído MEMS e o buraco na via passam a constar no texto |

## Fase 6: 03/10 (`06_03-10_reorganizacao_do_repositorio.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 03/10 | reorganização do repositório | Estrutura 01-Documentacao / 02-Scripts / 03-QA; caminhos unificados; reprodução conferida bit a bit |

## Fase 7: 09 e 10/11 (`07_09-10-11_revisao_resultados_discussao_conclusao.md`)

| Data | Entrada | Resumo |
|---|---|---|
| 09/11 | retirada da referência e dados contínuos | Configuração de dois acelerômetros sai do texto; Estágio 2 numa seção; Tabela 4 e Figura 6 passam à campanha contínua |
| 10/11 | Discussões e Conclusão | 6.1 reescrita (vence a forma linear, não a penalização); rugosidade intermediária (19 a 52 p.p.) entra nas limitações; Conclusão corrigida e com três contribuições |

> Correção a um registro antigo: o diário de 01/09 afirma que a anomalia de `Kv` estava
> "presente identicamente em MATLAB e Python". Está errado: o MATLAB sempre esteve correto, e
> a divergência foi introduzida pela conversão (entrada de 10/09, Seção 2).
