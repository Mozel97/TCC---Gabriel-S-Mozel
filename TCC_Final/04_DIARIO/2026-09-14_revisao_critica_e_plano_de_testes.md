# 14/09/2026 — Revisão crítica do trabalho e catálogo de testes de confiança

Sessão de revisão, sem geração de dados novos além dos testes de contexto
relatados na Seção 2. O objetivo é duplo: submeter o que foi feito a uma
leitura crítica e organizar, num só lugar, todos os testes que sustentariam ou
derrubariam a confiança nos resultados.

---

## 1. O que foi acrescentado hoje

### 1.1 Fundamentação teórica

Os três achados de 10/09 tinham base teórica que o texto não trazia. Foram
acrescentadas quatro passagens:

| Seção | Conteúdo | Por que faltava |
|---|---|---|
| 2.1.1 | Simetria de `M`, `C` e `K` como condição necessária de correção da montagem | Foi o teste que localizou o erro do `Kv`, e o texto não o enunciava |
| 2.2.1 | Estabilidade incondicional **não** implica exatidão; critério de passo pelo modo mais rápido | O `dt` foi decidido sem justificativa publicada |
| 2.5 | Normalização do espectro em densidade espectral de potência | A Equação (9) definia o periodograma cru, que é a origem do erro de 757 p.p. |
| 2.10 | Confundimento e reutilização de níveis entre treino e teste | Os dois defeitos de delineamento do trabalho são instâncias desses conceitos |

A Seção 2.10 merece destaque por unificar dois achados que pareciam
independentes. O agrupamento de sementes (01/09) e a grade de velocidades
(10/09) são o mesmo tipo de problema em eixos diferentes, e a distinção entre
eles é útil:

> **Confundimento** compromete a *mensuração* do efeito e aparece como
> desempenho ruim — é visível.
> **Reutilização de níveis** compromete a *validade da avaliação* e aparece
> como desempenho bom sobre um teste que não mede o que se supõe — é silencioso.

Foi por isso que o primeiro apareceu em abril, quando nada funcionava, e o
segundo só em setembro, quando dados externos com níveis arbitrários chegaram.

### 1.2 Quatro figuras novas

| Figura | O que mostra |
|---|---|
| `fig21_convergencia_newmark` | Erro do descritor em função de `dt`, em três velocidades, contra a solução convergida a 0,05 ms. Quadrados marcam o passo que o critério da base produziria |
| `fig22_invariancia_psd` | `c0` em função da taxa de amostragem, para o espectro cru e para a densidade de potência |
| `fig23_varredura_velocidade` | Erro e acerto do Estágio 1 ao longo da faixa, para os dois delineamentos |
| `fig24_linhas_de_base` | O modelo contra previsores triviais, teste de permutação e dispersão entre as cinco dobras |

A fig22 quantifica o problema da normalização: **17,95 unidades de variação no
espectro cru contra 0,006 na densidade de potência** — razão de três mil.

### 1.3 Correções pontuais

- A ordem 5.8.3 / 5.8.4 estava invertida no documento — a validação em
  simulador independente vinha depois da síntese.
- A varredura de velocidade foi refeita com quinze velocidades e sementes
  inéditas; a tabela da Seção 5.6.3 e a figura passaram a vir da mesma execução.

### 1.4 O que entrou no relatório depois desta revisão (Versão 9)

| Onde | O quê |
|---|---|
| 2.10 | Terceira parte da teoria: referência de comparação, teste de permutação e validação cruzada por grupos |
| 3.1 | **Ressalva explícita**: a equivalência MATLAB ↔ Python foi verificada por conferência de matrizes e parâmetros, **não** por execução comparada |
| 5.2 | O "100,00 %" do Estágio 1 passa a ser qualificado como propriedade da partição (99,91 ± 0,15 %) |
| **5.5.1 (nova)** | Contexto de referência — Tabela 11 (linhas de base), Tabela 12 (validação cruzada), Figura 12 (três painéis) |
| 5.5.2 | Antiga 5.5.1, só renumerada |
| 6.4 | Seis limitações novas: verificação sem execução, campanhas ainda na grade, estimativas pontuais, compressão de escala, ocupante único, custo da cascata quantificado |
| 6.5 | Quatro trabalhos futuros novos, com a comparação por execução com o MATLAB em primeiro lugar, e remissão a este catálogo |
| A.6 | Linha de rastreamento para `metricas/linhas_de_base.json` |
| B.4, B.7 | Quarta ressalva de leitura (Tabela 10 × Seção 5.5.1 usam campanhas distintas) e registro do que a revisão acrescentou |

Três figuras e uma tabela que existiam **sem citação no texto** — exigência da
ABNT NBR 14724 — passaram a ser citadas: a da varredura de velocidade, a do
simulador externo com 840 arquivos e a nova de linhas de base. Após a
renumeração: **18 figuras, 23 + 8 tabelas, 23 equações, zero referência
cruzada quebrada.**

**Achado de rastreabilidade.** Ao conferir a Tabela 10 contra os arquivos de
métricas, verificou-se que ela reporta o modelo da campanha **em grade**
(`so_assento_mfcc.json`: 3,2136 p.p., R² 0,9462, ρ 0,9768), e não o da campanha
contínua (`so_assento_mfcc_vcont`: 3,1856 p.p., R² 0,9492, ρ 0,9785). A acurácia
exata (82,52 %) e o erro após arredondamento (1,7477 p.p.) coincidem por acaso
nas duas, o que explica o equívoco não ter sido notado. Optou-se por **manter**
a Tabela 10 na campanha em grade, porque é essa a execução conferida no
Apêndice B, e declarar a diferença na nova ressalva B.4 — ela é menor que o
desvio entre dobras e não é interpretável.

### 1.5 Um efeito de borda que a varredura nova revelou — *atribuição corrigida no mesmo dia*

> **Correção (14/09, noite).** A causa atribuída abaixo estava errada. A
> varredura usou registros de **20 s**, e o modelo foi treinado com **30 s**.
> Repetido com as mesmas vias, a 20 km/h o sistema final erra 33,5 p.p. com
> 20 s e 11,6 p.p. com 30 s; a 60 km/h, 3,4 contra 2,9. O genérico fica em
> 4,4–4,8 nas duas durações. Refeita com 30 s, a varredura dá **3,15 p.p. a
> 20 km/h** e acerto integral da via. Não havia extrapolação: havia
> sensibilidade à duração do registro em baixa velocidade. Ver a entrada
> `2026-09-14_tutorial_exemplos_e_comparacao_por_condicao.md`, seção 4.

~~A 20 km/h o modelo de velocidades contínuas erra 47,58 p.p. e acerta apenas
metade das classes de via, ao passo que o da grade — para o qual 20 km/h é
ponto de treinamento — fica em 4,92.~~

~~A causa é o sorteio: das 180 velocidades da campanha contínua, a menor é
20,52 km/h. O valor 20,00 está fora do intervalo coberto, e o que se observa
é extrapolação. Desconsiderando esse ponto, a comparação limpa é 3,91 contra
49,73 p.p.~~

~~**Lição de projeto:** o sorteio deve cobrir margem além da faixa operacional,
não coincidir com seus limites. Para operar de 20 a 120 km/h, sortear de 15 a
125.~~ — continua sendo boa prática, mas não é o que os dados mostraram.

---

## 2. Contexto que faltava: o modelo é bom em relação a quê?

Nenhum resultado do trabalho havia sido comparado a uma linha de base trivial.
Sem isso, "3,19 p.p." não tem escala. Tudo o que segue nesta seção foi
computado por `Python/herbert/linhas_de_base.py`, sobre a campanha de
velocidades contínuas (4 320 simulações, 30 sementes, partição 18/6/6) e a
configuração final — só o assento, cadeia de dois estágios.

### 2.1 Linhas de base

| previsor | erro |
|---|---|
| sorteio uniforme em [50, 100] | 18,66 p.p. |
| média do conjunto de treino (não usa sinal algum) | 15,00 p.p. |
| só velocidade e velocidade² (sem MFCC nenhum) | 15,00 p.p. |
| só a classe da via (sem MFCC nenhum) | 15,00 p.p. |
| **cadeia completa, 26 atributos** | **3,19 p.p.** |

Três leituras. O modelo é **4,7× melhor que prever a média** — resultado real,
mas não milagroso, e convém que o texto diga isso em vez de deixar o leitor sem
referência. A velocidade sozinha **não carrega informação alguma** sobre a
degradação: seu valor é idêntico ao da média, o que confirma que ela entra
como covariável para descontar o efeito sobre a amplitude, não como preditor.
E o mesmo vale para a classe da via, o que responde a uma dúvida legítima
sobre a arquitetura em cascata: a saída do Estágio 1 **não prevê degradação
por si só** — ela só tem valor combinada aos coeficientes cepstrais.

### 2.2 Teste de permutação

| | erro |
|---|---|
| rótulos reais | 3,19 p.p. |
| rótulos embaralhados (5 repetições) | 15,08 ± 0,10 p.p. |

O modelo com rótulos embaralhados degenera exatamente para a linha da média,
como esperado. **Não há vazamento**: o sinal aprendido é real.

### 2.3 Validação cruzada por semente (k = 5)

Este é o teste D6 do catálogo da Seção 4, executado durante a revisão. Cinco
dobras de seis sementes cada, disjuntas, sem semente compartilhada entre treino
e teste em nenhuma dobra.

| grandeza | média | desvio | IC 95 % |
|---|---|---|---|
| acerto do Estágio 1 | 99,91 % | 0,15 | 99,78 a 100,04 |
| erro do Estágio 2, pista real | 3,21 p.p. | 0,04 | 3,17 a 3,24 |
| erro do Estágio 2, pista predita | 3,29 p.p. | 0,11 | 3,19 a 3,39 |

Três consequências, e a primeira exige correção do texto.

**Os 100,00 % do Estágio 1 são propriedade de uma partição, não do modelo.**
Duas das cinco dobras erram — 99,88 % e 99,65 %. O número honesto é
**99,91 ± 0,15 %**. A partição de referência calhou de ser uma das que não
erram. Isso não muda a conclusão de que a classe da via é praticamente
determinada pelo sinal do assento, mas muda a forma de enunciá-la: o
classificador é quase perfeito, não perfeito, e a diferença importa porque um
"100 %" convida à desconfiança que a Seção 3.4 desta revisão descreve.

**O erro do Estágio 2 é estável.** Desvio de 0,04 p.p. entre dobras significa
que o 3,19 da partição de referência não é sorte. Também significa que
**diferenças abaixo de ~0,1 p.p. entre configurações não são interpretáveis** —
várias comparações do trabalho discutem margens dessa ordem.

**O custo da cascata é pequeno quando o Estágio 1 vai bem.** A diferença entre
pista real e pista predita é de 0,08 p.p. em média, mas a dobra 5 — a de pior
acerto, 99,65 % — sobe de 3,16 para 3,49. Um terço de um por cento de erro de
classificação custa 0,33 p.p. de erro de regressão, o que confirma
numericamente a fragilidade descrita na Seção 3.7: a sensibilidade é de cerca
de **1 p.p. de erro para cada 1 % de classe errada**.

A figura `fig24_linhas_de_base.png` reúne os três painéis.

---

## 3. Revisão crítica — o que ainda não se sustenta

Ordenado por gravidade.

### 3.1 A verificação numérica MATLAB ↔ Python nunca foi executada

A Seção 3.1 afirma que a conversão foi verificada comparando matrizes, índices
de graus de liberdade e **séries temporais de aceleração**. As duas primeiras
foram feitas por leitura de código. A terceira **não foi feita**: o MATLAB não
está instalado nesta máquina e nenhuma série foi comparada numericamente.

A afirmação do texto é, portanto, mais forte do que a evidência. E o problema
piora depois das correções de 10/09, que alteraram a dinâmica em ~15 % de RMS
sem que nada fosse conferido contra a execução da referência.

**É a lacuna mais séria do trabalho.** O erro do `Kv` passou despercebido por
meses justamente porque essa verificação nunca ocorreu.

### 3.2 Metade das campanhas ainda está na grade de seis velocidades

Só a campanha C foi regerada de forma contínua. Permanecem na grade:

- **D/E/F** (grade de 5 p.p.) — logo a Tabela 11 e o estudo de comprimento de
  quadro herdam o delineamento defeituoso;
- **G** (fora da grade) — o teste de graus inéditos foi medido **apenas nas seis
  velocidades de treino**, de modo que os 2,47 e 3,00 p.p. não dizem nada sobre
  velocidades intermediárias;
- **A e B** (sinal bruto) — alimentam o Estágio 1 da configuração de referência.

A validação "fora da grade" é, hoje, fora da grade **em degradação e dentro da
grade em velocidade**. O nome sugere mais generalidade do que ela tem.

### 3.3 A comparação sistemática de modelos está na campanha antiga

As Tabelas 8, 9 e 11 vêm da campanha de grade. Não se sabe se a hierarquia
entre Ridge, PINN, Random Forest e regressão logística se mantém sob o
delineamento contínuo. É plausível que sim — a Ridge ganhou também na
comparação de sensor único —, mas não está verificado.

### 3.4 O Estágio 1 com 100 % não é mérito, é facilidade do problema

Um classificador que não erra em 864 amostras deveria despertar suspeita, não
confiança. As quatro classes ISO diferem por fator dois em amplitude, sem ruído
algum, e `c0` é proporcional ao logaritmo da energia de banda — logo as classes
ficam separadas por ≈ log 4 num único coeficiente. **O problema é trivial na
simulação.**

A prova está na própria varredura: fora dos pontos da grade o mesmo Estágio 1
cai para **0 % de acerto**. E mesmo dentro do delineamento contínuo, a
validação cruzada da Seção 2.3 mostra que o 100 % não se sustenta em duas das
cinco dobras. Um classificador robusto não faria isso. Os 100 %
medem a facilidade do conjunto, não a qualidade do modelo, e em campo — com
classes intermediárias, ruído e transições de pavimento — devem cair.

### 3.5 O viés de compressão de escala permanece sem explicação

Em toda avaliação externa o modelo comprime a escala em 9 a 15 %: separação
medida de 17,82 p.p. contra 21,00 reais no dataset_1, e 24,20 contra 26,66 no
dataset_2. Atribuí parte ao `m13`, mas o viés sobreviveu à correção.

Candidatos não testados: encolhimento da Ridge em direção à média (efeito
esperado da regularização, mas `α = 0,01` é pequeno); assimetria da grade de
treino; diferença residual entre os simuladores. **Não sei qual é**, e uma reta
de calibração o remove sem explicá-lo — o que é solução de engenharia, não de
método.

### 3.6 Quase todos os números continuam sendo estimativas pontuais

*Resolvido em parte durante esta própria revisão.* A configuração final passou
a ter intervalo de confiança (Seção 2.3), e o resultado obrigou a corrigir o
"100,00 %" do Estágio 1 para 99,91 ± 0,15 %.

O restante do trabalho segue sem barra de erro: as Tabelas 8, 9 e 11, a
comparação entre modelos, os estudos de sensibilidade e as três validações
repousam todos numa única partição. Como o desvio entre dobras é de 0,04 p.p.,
**diferenças abaixo de 0,1 p.p. não devem ser lidas como reais**, e há
comparações no texto que discutem margens dessa ordem.

### 3.7 A cascata é arquitetura frágil

O Estágio 2 recebe a classe da via como entrada categórica dura. Medido: trocar
uma classe altera a resposta em cerca de 90 p.p. Com Estágio 1 a 88 % de
acerto, o custo ao Estágio 2 foi de **+12,00 p.p.** — mais que dobrar o erro.

Um acoplamento por distribuição de probabilidade, em vez de `one-hot` do
`argmax`, degradaria suavemente em vez de catastroficamente. Não foi testado.

### 3.8 O `m13` foi decidido por um comentário

A base traz `m13 = 62.697` ativo, `%32.697` comentado e o cabeçalho dizendo
"~90kg". Adotou-se 32,697 porque fecha os 90 kg. É inferência a partir de um
comentário, não de fonte. Deveria ser confirmado em Fedatto (2019) ou com o
orientador.

### 3.9 Pendências menores

- A linha da PINN na comparação de sensor único é **piso**, não teto: 400 épocas
  fixas, sem varredura de λ.
- As 48 simulações da validação externa original **não existem mais em disco**.
- Nenhum resultado de destaque tem ruído de medição.
- O `Carro_biod.m` continua com `m13 = 62.697` ativo.
- `main.tex` segue desatualizado e com quatro desvios de norma.

---

## 4. Catálogo de testes de confiança

Reunidos por aquilo que cada um põe à prova. O estado indica o que já existe.

### 4.1 Verificação de implementação — o código resolve o modelo pretendido?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| V1 | Simetria de `M`, `C`, `K` | A montagem tem erro de índice ou de termo? | segundos | **feito** |
| V2 | Conferência escalar contra `Carro_biod.m` | Algum parâmetro divergiu na conversão? | segundos | **feito** |
| V3 | **Equivalência numérica MATLAB ↔ Python** | As duas implementações produzem a mesma série? | horas | **pendente — crítico** |
| V4 | Convergência do passo de integração | O `dt` resolve todos os modos? | minutos | **feito** |
| V5 | Equilíbrio estático: `K·Ug = Fg` | A solução inicial é consistente? | segundos | pendente |
| V6 | Balanço de energia sem excitação | O integrador conserva o que deveria? | minutos | pendente |
| V7 | Resposta a degrau e a impulso conhecidos | As frequências naturais batem com `eig(K,M)`? | minutos | pendente |
| V8 | PSD do perfil sintetizado contra a ISO 8608 | A via gerada tem a densidade da classe declarada? | minutos | pendente |

**V3 é o teste que falta e que mais importa.** Procedimento: rodar
`Carro_biod.m` e o Python com os mesmos parâmetros e a mesma fase de via,
exportar `at(8,:)` dos dois e comparar ponto a ponto. Critério: erro relativo
abaixo de 10⁻⁶. Exige MATLAB, que não há aqui — mas o professor tem.

### 4.2 Validade do delineamento — o teste mede o que se supõe?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| D1 | Permutação de rótulos | Há vazamento, ou o sinal é real? | minutos | **feito** |
| D2 | Linhas de base triviais | O modelo é melhor que prever a média? | minutos | **feito** |
| D3 | Deduplicação por assinatura do sinal | Há cópias entre treino e teste? | minutos | **feito** (no projeto do professor) |
| D4 | Varredura de velocidade | O modelo interpola entre os níveis do fator? | ~5 min | **feito** |
| D5 | Varredura de grau, **com velocidade contínua** | O mesmo, nos dois eixos simultaneamente | ~10 min | **feito** (campanha fatorial, entrada seguinte) |
| D6 | Validação cruzada por semente, k = 5 | Qual o intervalo de confiança de cada número? | ~5 min | **feito** (Seção 2.3) |
| D7 | Repetição sobre sementes de particionamento | Quanto do resultado é da partição escolhida? | ~15 min | pendente |
| D8 | Curva de escala de dados | O desempenho saturou, ou faltam campanhas? | ~1 h | parcial |
| D9 | Fator de confundimento residual | Massa do ocupante, pressão do pneu, temperatura | — | pendente |

**D6 foi executado nesta revisão** e está na Seção 2.3. Custou cinco minutos,
deveria ter sido feito desde o início, e já rendeu uma correção: o Estágio 1
não acerta 100 %, acerta 99,91 ± 0,15 %.

**D5 é a versão honesta da "validação 3".** Hoje ela é fora da grade em
degradação e dentro da grade em velocidade.

### 4.3 Robustez a condições de aquisição — sobrevive a hardware real?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| R1 | Varredura de taxa de amostragem | O descritor é invariante? | minutos | **feito** |
| R2 | Varredura de duração do registro | Quantos segundos bastam? | minutos | parcial — **o sistema final é sensível à duração a 20 km/h** (entrada seguinte) |
| R3 | **Varredura de relação sinal-ruído** | A partir de que ruído o método deixa de funcionar? | ~30 min | **parcial** — uma via e uma velocidade (entrada seguinte) |
| R4 | Erro de calibração de ganho (±1 a 5 %) | Um acelerômetro descalibrado quebra o Estágio 1? | minutos | pendente |
| R5 | Deriva e offset de zero | O `c0` sobrevive a componente contínua? | minutos | pendente |
| R6 | Quantização de 12 e 16 bits | Resolução de conversor de celular basta? | minutos | pendente |
| R7 | Função de transferência de montagem | Celular no bolso, no suporte, solto no banco | ~1 h | pendente |
| R8 | Eixo desalinhado do sensor | Rotação do aparelho mistura os eixos | ~1 h | pendente |
| R9 | Perda de amostras e jitter | Aquisição por celular não é isócrona | ~30 min | pendente |

**R3 é o teste que separa o trabalho de uma demonstração.** Todos os números de
destaque são de simulação sem ruído, e o próprio texto admite que são limite
superior otimista. A varredura de SNR converte essa ressalva qualitativa num
número: o método funciona até X dB, e o acelerômetro de celular entrega Y.

O modelo genérico já vê ruído entre 0 e 400 µg/√Hz no treino, mas **nunca foi
avaliado sob ruído** — os 2,83 p.p. são sobre dados limpos.

### 4.4 Validade física — o modelo do fenômeno é adequado?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| F1 | Degradação independente de `k1` e `c1` | O método sobrevive quando ωₙ e ζ desacoplam? | ~1 h | **pendente — alto valor** |
| F2 | Degradação em múltiplas rodas | Duas rodas gastas se confundem com uma pior? | ~1 h | pendente |
| F3 | Extrapolação abaixo de 50 % e acima de 100 % | O que acontece fora do intervalo de treino? | ~20 min | pendente |
| F4 | Massa do ocupante variável (50 a 120 kg) | O modelo depende de ocupante de 90 kg? | ~1 h | **pendente — prioritário** |
| F5 | Sensibilidade aos parâmetros nominais | Outro veículo exige novo treinamento? | ~2 h | pendente |
| F6 | Pressão do pneu como fator | `kt` varia em campo e afeta a resposta | ~1 h | pendente |
| F7 | Regime não estacionário | Aceleração, frenagem e curva | ~2 h | pendente |
| F8 | Obstáculo isolado (lombada) | Excitação transiente em vez de estocástica | ~30 min | pendente |

**F1 é o mais importante cientificamente.** Todo o método se apoia em `k1` e
`c1` escalarem pelo mesmo fator, o que faz ωₙ e ζ variarem ambos com √d. No
desgaste real o amortecedor deteriora antes da mola. Se o método depender do
acoplamento, sua aplicabilidade é bem menor do que o texto sugere.

**F4 é o mais importante para o uso pretendido.** O modelo foi treinado com um
único ocupante de 91,3 kg. Um motorista de 60 kg muda a massa do assento e a
cadeia biodinâmica inteira. Se o desempenho cair, é preciso ou treinar com
massa variável, ou estimar a massa como o Estágio 1 estima a via.

### 4.5 Validação externa — funciona fora de casa?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| E1 | Simulador independente | Outro código, mesma física | — | **feito** (840 sims) |
| E2 | Teste cego | Sem gabarito, resposta antes de conferir | — | parcial |
| E3 | Calibração com referências conhecidas | Quantas bastam para remover o viés? | minutos | **feito** |
| E4 | Cadeia completa com o sensor único | Fecha a ressalva do Apêndice B | ~10 min | **pendente** |
| E5 | Dados com a coluna `a1` | Comparar as duas configurações em dados externos | — | depende do professor |
| E6 | Ensaio em veículo instrumentado | A validação que falta | — | fora do escopo atual |

---

## 5. O que eu faria primeiro

Ordenado por relação entre valor e custo:

0. ~~**D6 — validação cruzada por semente.**~~ **Feito nesta revisão** — ver a
   Seção 2.3. Falta estendê-la às Tabelas 8, 9 e 11.
1. **V3 — equivalência numérica com o MATLAB.** Fecha a afirmação mais forte do
   texto que hoje não tem evidência. Exige o professor rodar de um lado.
2. **R3 — varredura de ruído.** Converte a ressalva qualitativa mais importante
   num número, e é o que aproxima o trabalho da aplicação declarada.
3. **D5 — fora da grade nos dois eixos.** Torna a "validação 3" o que seu nome
   promete.
4. **F4 — massa do ocupante.** O sistema é para o celular de *um ocupante
   qualquer*, e foi treinado com um só.
5. **E4 — validação externa em cadeia completa.** Fecha a última pendência
   registrada no Apêndice B.
6. **F1 — degradação desacoplada.** Alto valor científico, e delimita
   honestamente o alcance do método.

---

## 6. Uma observação sobre o método de trabalho

Vale registrar um padrão. Os três defeitos mais graves encontrados neste
projeto — o agrupamento de sementes, o erro do `Kv` e a grade de velocidades —
não foram descobertos por métrica de validação. Todas as métricas iam bem
enquanto os defeitos existiam.

O agrupamento apareceu quando se perguntou por que nada funcionava. O `Kv`
apareceu quando se comparou o código com a base validada. A grade de velocidades
apareceu quando dados de origem externa, com níveis arbitrários, foram
submetidos ao sistema.

O que os três têm em comum é que a descoberta veio de **confrontar o sistema com
algo que ele não controlava** — a física esperada, um código de referência,
dados de outra pessoa. É um argumento a favor de priorizar V3, E5 e E6 sobre
mais varreduras internas: o conjunto de teste, por construção, só mede aquilo
que o plano de experimentos decidiu variar.
