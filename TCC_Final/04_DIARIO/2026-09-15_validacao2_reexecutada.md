# 15/09/2026 (3) — Validação 2 reexecutada: o 3,44 vira registro histórico, e a cadeia completa mostra onde quebra

Apontamento da revisão: *"A validação externa do sistema de sensor único é
declarada como não reproduzível — reexecutar o teste ou retirar essa linha das
conclusões e apresentá-la apenas como resultado histórico não verificado."*

Foram feitas as duas coisas: a validação foi **reexecutada** com os modelos
definitivos, e o 3,44 p.p. passou a aparecer só como **registro histórico não
verificado**, fora de qualquer conclusão.

---

## 1. O que havia

A execução de 03/09 às 17h35 (`Teste_Final.py` sobre `/tmp/teste_prof`)
processou 48 simulações no formato de intercâmbio com os quatro modelos da
configuração de referência. O modelo de sensor único foi treinado às 18h15. O
registro, o `teste_final_metricas.json` e o `teste_final_predicoes.csv` não têm
coluna para ele. A linha "Só-assento: 79,17 %, F1 0,768, 3,44 p.p." da Tabela
21 não tem, portanto, origem verificável. Os arquivos de entrada estavam em
`/tmp` e se perderam.

## 2. Reconstrução da entrada

Os nomes das 48 simulações estão no arquivo de predições (sim_001, 004, 007, …,
144). Esse é o padrão de `exportar_csv_intercambio.py --n 48`, que amostra
uniformemente uma pasta de 144 simulações.

| verificação | resultado |
|---|---|
| Qual pasta? O `a8` do exemplo de 03/09 contra o `sim_001` de cada campanha | `resultados_fixedphase` difere em 3·10⁻⁵ m/s² (efeito da correção); todas as outras, em 10⁻³ a 10⁻² m/s² |
| É a campanha B? | Sim: fase fixa por par (via, velocidade), semente 700, vias 701–724 |
| Foi regerada com o simulador corrigido? | Sim, em 10/09. Quatro condições re-simuladas agora (sim_001, 049, 096, 144) dão diferença **zero** contra os `.npz` |
| A exportação reproduz os 48 nomes? | Sim, idênticos aos de `teste_final_predicoes.csv` |
| As vias entram em algum treino? | Não. Vias 701–724, contra 1001–3924 dos modelos definitivos e ≥ 1011 do genérico |
| Está dentro de `TCC_Final`? | Sim, `02_DADOS/brutos/campanha_B_fase_fixa/seed_700`, com o mesmo md5 (fora do git, 2,1 GB) |

A entrada é, portanto, **as mesmas 48 condições da execução original**
(classe, velocidade, grau e realização de via), regeradas pelo simulador
corrigido, como todo o resto do trabalho.

## 3. Resultado

`01_CODIGO/analise/Validacao2_Reexecucao.py`, cadeia completa a partir de `a1`,
`a8`, velocidade e taxa:

| modelo | via | exato | ±1 faixa | F1 | erro | erro sem os 2 erros de via |
|---|---|---|---|---|---|---|
| sistema final (só assento) | 95,83 % | 79,17 % | 95,83 % | 0,782 | **6,53 p.p.** | **2,70 p.p.** |
| referência (chassi + assento) | 95,83 %\* | 89,58 % | 95,83 % | 0,888 | 4,75 p.p. | 1,92 p.p. |
| genérico (só assento) | 100,00 % | 75,00 % | 100,00 % | 0,720 | 3,42 p.p. | — |

\* a referência usa a via predita pelo Estágio 1 do final.

Os dois erros de via são **a 20 km/h**:

| arquivo | via real → predita | confiança | saúde real | final | referência | genérico |
|---|---|---|---|---|---|---|
| sim_077_pistaC_vel020_deg060 | C → B | 0,65 | 60 | 155,9 | 123,9 | 65,7 |
| sim_114_pistaD_vel020_deg050 | D → C | 0,56 | 50 | 143,2 | 125,7 | 49,9 |

Erro do final por velocidade: 27,4 p.p. a 20 km/h; 1,3 a 3,2 p.p. de 40 a
120 km/h.

**Leitura.** Não é regressão do modelo; é a cascata falhando onde se sabia que
era frágil. Cada classe trocada desloca a predição em ~94 p.p. (sabatina, Seção
1.3), e o Estágio 1 perde confiança em baixa velocidade (Seção 5.6.3). Com a via
certa, o sistema final fica em 2,70 p.p., coerente com os 3,19 do teste
interno. O genérico, com Estágio 1 treinado sob aquisição variada, acerta as 48
vias. Isso reforça a recomendação da Seção 6.2.3 de usá-lo em campo e a proposta
de passagem com rejeição ou de Estágio 2 invariante ao nível.

## 4. O que mudou no relatório

Cópia anterior em `LATEX_TCC/TCC_artefato_revisado.html.bak-antes-validacao2`.

| onde | antes | depois |
|---|---|---|
| 5.8.1 | "48 simulações independentes"; Tabela 21 só com a execução de 03/09; duas ressalvas | origem e verificação das 48 condições; Tabela 21 em duas partes — **reexecução verificada** (final 6,53, referência 4,75, genérico 3,42) e **registro histórico** (3,44 marcado como não verificado); três leituras; uma ressalva sobre o histórico |
| Tabela 24 | "não executada" / 2,43 (histórico) | 6,53 / 4,75, com nota: 2,70 e 1,92 sem os dois erros de via; o histórico fica fora da síntese |
| 5.8.4 | "estável nas duas condições" | estável na interna e fora da grade; a cadeia completa é a exceção e o que falha é a classificação da via |
| 6.1 | só interna e fora da grade | + a cadeia completa (6,53; 2,70 sem os dois erros); referência 4,75 / 1,92 |
| 6.4 | "Validação externa incompleta para a configuração final" | "Cadeia completa sensível à classe da via em baixa velocidade", com números; o 3,44 declarado não empregado |
| Apêndice A.9 | uma linha, para os arquivos de 03/09 | reexecução e registro histórico em linhas separadas |
| Apêndice B | "Correção necessária: reexecutar"; "verificado em duas das três validações" | "Resolução, 15/09"; verificado nas três |

O valor de 3,44 p.p. **não aparece mais** em nenhuma conclusão, síntese ou
limitação. Aparece só na parte histórica da Tabela 21, marcado, e nas passagens
que explicam por que não é verificável.

## 5. Arquivos

- `01_CODIGO/analise/Validacao2_Reexecucao.py` (novo): regera a entrada, confere
  os 48 nomes, roda os três modelos.
- `03_RESULTADOS/metricas/validacao2_reexecucao_metricas.json` e
  `validacao2_reexecucao_predicoes.csv` (novos).
- `teste_final_metricas.json` e `teste_final_predicoes.csv` ficam como estão:
  são o registro histórico.

## 6. Ressalva que permanece

As 48 simulações são do mesmo simulador do trabalho. "Externa" aqui quer dizer
fora do treino e processada do sinal bruto no formato de intercâmbio, não
produzida por outro código — esse papel é da Seção 5.8.3 (840 simulações).
