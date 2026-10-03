# 04. Resultados

Condensa os antigos `06_resultados_e_validacao.md`, `12_comparacao_modelos.md`,
`13_variante_so_assento.md` e `14_resultados_finais.md`, com os números da **versão
definitiva** (15/09/2026, simulador corrigido, velocidades contínuas). Cada número indica o
arquivo de `03-QA/metricas/` de onde vem. Todos foram reproduzidos na estrutura nova em
03/10/2026 (Seção 5.6 de `05_reproducao.md`).

## 4.1 Sistema final e referência

Teste de 864 simulações (sementes 3400 a 3900), com perfis e velocidades ausentes do treino.

| Métrica | Só assento (sistema final) | Assento e chassi (referência) |
|---|---|---|
| Erro absoluto médio | **3,19 p.p.** | 2,26 p.p. |
| *R*² | 0,949 | 0,973 |
| Spearman | 0,979 | 0,985 |
| Acerto exato em 6 faixas | 82,52 % | 92,94 % |
| Dentro de ±1 faixa | 100,00 % | 100,00 % |
| Acerto do Estágio 1 | 100,00 % | não se aplica (classe informada) |

Fontes: `so_assento_mfcc_vcont.json` e `regressao_mfcc_vcont.json`. Viés por nível
(`vies_por_nivel_vcont.csv`): a estimativa média é 49,0 % no nível de 50 % e 96,8 % no de
100 %. Por isso 47 dos 144 registros de 100 % caem na faixa de 90 %. O maior erro é de 10,22
p.p., e 99,88 % dos registros ficam a até 10 p.p.

## 4.2 Linhas de base, permutação e validação cruzada

Fonte: `linhas_de_base.json`.

| Previsor | Erro (p.p.) |
|---|---|
| sorteio uniforme em [50, 100] | 18,66 |
| média do treino, só velocidade ou só classe de via | 15,00 |
| cadeia completa (26 atributos) | 3,19 |
| rótulos embaralhados, 5 repetições | 15,08 ± 0,10 |
| validação cruzada agrupada por semente (5 dobras), classe real | 3,21 ± 0,04 |
| idem, classe predita | 3,29 ± 0,11 |

Na validação cruzada, o Estágio 1 acerta 99,91 ± 0,15 % (erros em 2 das 5 dobras). O 100 % do
teste é, portanto, da partição de referência. Diferenças menores que cerca de 0,1 p.p. entre
configurações não são interpretáveis.

## 4.3 Comparação entre formulações

Campanha C com seis velocidades fixas, dois sensores e classe de via informada; erro calculado
após a discretização (`comparacao_modelos.csv`):

| Modelo | Exato | ±1 faixa | F1 | Erro | Sobreajuste |
|---|---|---|---|---|---|
| Ridge, regressão | 94,91 % | 100,00 % | 0,949 | 0,51 | −0,018 |
| Random Forest, classificação | 69,21 % | 96,64 % | 0,687 | 3,45 | 0,313 |
| Random Forest, regressão | 67,94 % | 98,50 % | 0,683 | 3,36 | 0,306 |
| PINN, classificação | 66,09 % | 97,11 % | 0,659 | 3,68 | 0,204 |
| Regressão logística, classificação | 62,62 % | 96,06 % | 0,616 | 4,14 | 0,043 |

Grade de 5 p.p. (quadro de 10 s), mesma ordem de desempenho (exato / erro discretizado):

| Modelo | Exato | Erro discretizado (p.p.) |
|---|---|---|
| Ridge | 71,78 % | 1,50 (2,10 contínuo) |
| Random Forest, regressão | 50,51 % | 3,16 |
| Random Forest, classificação | 48,42 % | 3,90 |
| PINN | 39,58 % | 4,37 |
| Regressão logística | 37,75 % | 4,55 |

Com só o assento (`comparacao_so_assento_10pp.csv`), a ordem por acerto exato se mantém:

| Modelo | Exato |
|---|---|
| Ridge | 82,75 % |
| Random Forest, classificação | 72,11 % |
| Random Forest, regressão | 68,52 % |
| PINN | 60,76 % |
| Regressão logística | 59,03 % |

Efeito da representação (simulador **anterior** à correção):

- **Classe de via:** sai até de atributos estatísticos (LSTM com F1 de 0,990; NARX com 0,898).
- **Saúde a partir de atributos estatísticos:** não sai, nem com redes recorrentes (LSTM e NARX
  com *R*² ≈ 0; LSTM com perdas auxiliares, *R*² = 0,02; Ridge com F1 de 0,209).
- **Saúde a partir de MFCC:** sai com um modelo linear (Ridge com F1 de 0,904).

## 4.4 Campanha fatorial (484 simulações, cascata completa)

Onze velocidades e onze níveis fora das grades, quatro vias (`erro_por_condicao_resumo.csv`):

| Variante | Sensores | Velocidades no treino | Erro (p.p.) |
|---|---|---|---|
| Ridge sobre MFCC | assento e chassi | contínuas | 2,54 |
| Ridge sobre MFCC (sistema final) | assento | contínuas | 3,12 |
| Ridge sobre MFCC genérico | assento | contínuas | 3,36 |
| PINN | assento e chassi | grade fixa | 6,76 |
| Ridge sobre MFCC | assento e chassi | grade fixa | 7,84 |
| LSTM com perdas auxiliares | assento e chassi | grade fixa | 13,91 |
| Ridge sobre atributos estatísticos | assento e chassi | grade fixa | 16,30 |
| Ridge sobre MFCC | assento | grade fixa | 23,70 |

Toda variante treinada sobre a grade fixa erra pelo menos o dobro das treinadas com
velocidades contínuas.

## 4.5 Delineamento das velocidades

Varredura de 15 velocidades, perfis inéditos, vias B e C, saúde de 70 e 90 %, quatro registros
por ponto (`varredura_velocidade.csv`):

- **Modelo de grade fixa:** erra 3,24 p.p. sobre as seis velocidades da grade e **76,44 p.p.**
  entre elas. De 25 a 35 km/h, o Estágio 1 erra a classe em todos os registros.
- **Modelo de velocidades contínuas:** erra 3,69 p.p. entre os pontos da grade e 3,81 na
  varredura inteira.

As varreduras anteriores não valem mais:

- **10/09:** outras velocidades e sementes; deu 32,59 → 4,24 p.p.
- **14/09:** registros de 20 s em vez de 30; deu 46,74 → 6,82 p.p. Foi refeita com 30 s e chegou
  aos números acima.

## 4.6 Saúde fora da grade

432 simulações com saúde de 55, 63, 73, 81, 88 e 95 % e velocidades inéditas
(`teste_fora_da_grade_vcont.csv`). Com a classe predita, o erro é de **3,00 p.p.** com só o
assento e de 2,38 na referência.

Comparação de formulações com os modelos de grade fixa (`teste_fora_da_grade.csv`): a Ridge
produz 432 valores distintos, e a PINN, só os 6 rótulos de treino.

## 4.7 Cadeia completa sobre simulações externas

48 condições da campanha B, com perfis ausentes de qualquer treino, entram só com as
acelerações e a velocidade (`validacao2_reexecucao_metricas.json`):

| Modelo | Erro | Erro sem os 2 erros de via |
|---|---|---|
| sistema final | 6,53 p.p. | 2,70 p.p. |
| referência | 4,75 p.p. | 1,92 p.p. |
| genérico | 3,42 p.p. | não se aplica |

Os dois erros de via ocorrem a 20 km/h (C → B e D → C). Nessas duas condições o Estágio 2
errou mais de 90 p.p. Um 3,44 p.p. que aparecia em versões antigas é registro histórico sem
origem verificável.

## 4.8 Robustez, confundidores e alcance

Todos os itens abaixo se referem ao sistema final.

**Aquisição** (`robustez_aquisicao.csv`, seis registros por condição):

- **Reamostragem a 500 e 200 Hz:** o erro não muda (1,64 p.p.).
- **Ruído branco de 100 e 300 µg/√Hz:** o erro sobe para 8,7 e 14,6 p.p. O modelo genérico fica
  em 2,4 e 2,9.

**Confundidores** (`sabatina_confundidores_resumo.csv` e `sabatina_extra_resumo.csv`; vias B e
C, 12 a 18 registros por caso):

| Fator | Efeito na estimativa |
|---|---|
| ganho de +3 % no sensor | +4 p.p. (cerca de 16 p.p./dB) |
| pneu com 20 % menos rigidez | −15 p.p. |
| carga de +150 kg | −9 p.p. |
| ocupante de 60 kg | +6 p.p. |
| ocupante de 110 kg | −2 p.p. |
| suporte com ressonância de 4 Hz | +75 p.p., e a classe de via se perde |
| suporte com ressonância de 6 Hz | +45 p.p., com perda parcial da classe |
| espuma (ressonância de 25 Hz) | +9 p.p. |
| buraco de 3 cm por 1 m | +1 a +6 p.p.; em 2 de 18 registros (via B, 100 %) troca a classe de via e o erro passa de 89 p.p. |

**Alcance do descritor:**

| Degradação aplicada | 50 % | 75 % |
|---|---|---|
| só rigidez | 56,1 % estimado | 77,0 % estimado |
| só amortecimento | 97,2 % estimado (não detecta) | 95,4 % estimado |

O descritor responde à perda de rigidez. O sistema **não** detecta amortecedor gasto
isoladamente.

**Contato pneu–via:** na classe D, a força de contato calculada fica negativa em até 5 % do
tempo (120 km/h, 50 %). Nas classes A a C, em no máximo 0,06 %.

## 4.9 Evolução dos números (histórico)

| Data | Marco | Números |
|---|---|---|
| 08 a 09/04 | NARX e LSTM sobre atributos de janela | via com F1 ≈ 0,99; saúde com *R*² ≈ 0 |
| 02/09 | MFCC; PINN contra Ridge, grade de 10 p.p. (erro discretizado) | PINN 3,60; Ridge 0,96 |
| 03/09 | primeiro teste fora da grade | Ridge 2,83; só assento 3,98 |
| 10/09 | correção do simulador (Kv e m13), tudo regerado | só assento 4,06 → 3,21; referência 2,58 → 2,25; fora da grade 2,83 → 2,47 e 3,98 → 3,00 |
| 10/09 | velocidades contínuas | só assento 3,21 → **3,19**; referência 2,25 → **2,26**; varredura sem colapso |
| 15/09 | versão definitiva: uma só execução para todo o texto | os números das Seções 4.1 a 4.8 |

## 4.10 Limitações que permanecem

- Os dados vêm só de simulação: um veículo, um ocupante de 91,3 kg, trajetória retilínea e via
  gaussiana e estacionária.
- A degradação modelada é a conjunta de rigidez e amortecimento de um único canto; o desgaste
  isolado de amortecedor não é identificado.
- A estimativa depende do nível e da forma do sinal, e portanto do ganho, da fixação e do ruído
  do sensor, da rigidez dos pneus e da carga. O sensor precisa estar rigidamente acoplado ao
  assento.
- O modelo é linear, com contato permanente pneu–via.
- O treino cobre 50 a 100 % de saúde e 20 a 120 km/h. Rugosidade entre classes não foi
  avaliada.
