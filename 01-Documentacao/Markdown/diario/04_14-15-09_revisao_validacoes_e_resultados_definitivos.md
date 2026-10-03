# Fase 4 (14 e 15/09): revisão crítica, validações e resultados definitivos

Linhas de base, testes de confiança, exemplos, sabatina simulada, versão definitiva dos resultados, validação 2 reexecutada, fórmulas em linha e correspondência MATLAB–Python.

As entradas abaixo são as originais, na íntegra e em ordem cronológica; só os títulos foram rebaixados um nível. Os caminhos de arquivo citados são os da estrutura antiga; a correspondência com a nova está em `../mapa_antigo_novo.md`.

## Entradas

1. 2026-09-14_revisao_critica_e_plano_de_testes
2. 2026-09-14_tutorial_exemplos_e_comparacao_por_condicao
3. 2026-09-15_sabatina_banca_perguntas_respostas_referencias
4. 2026-09-15_versao_definitiva_dos_resultados
5. 2026-09-15_validacao2_reexecutada
6. 2026-09-15_formulas_em_linha_como_texto
7. 2026-09-15_correspondencia_matlab_python

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-14_revisao_critica_e_plano_de_testes.md -->

## 14/09/2026 — Revisão crítica do trabalho e catálogo de testes de confiança

Sessão de revisão, sem geração de dados novos além dos testes de contexto
relatados na Seção 2. O objetivo é duplo: submeter o que foi feito a uma
leitura crítica e organizar, num só lugar, todos os testes que sustentariam ou
derrubariam a confiança nos resultados.

---

### 1. O que foi acrescentado hoje

#### 1.1 Fundamentação teórica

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

#### 1.2 Quatro figuras novas

| Figura | O que mostra |
|---|---|
| `fig21_convergencia_newmark` | Erro do descritor em função de `dt`, em três velocidades, contra a solução convergida a 0,05 ms. Quadrados marcam o passo que o critério da base produziria |
| `fig22_invariancia_psd` | `c0` em função da taxa de amostragem, para o espectro cru e para a densidade de potência |
| `fig23_varredura_velocidade` | Erro e acerto do Estágio 1 ao longo da faixa, para os dois delineamentos |
| `fig24_linhas_de_base` | O modelo contra previsores triviais, teste de permutação e dispersão entre as cinco dobras |

A fig22 quantifica o problema da normalização: **17,95 unidades de variação no
espectro cru contra 0,006 na densidade de potência** — razão de três mil.

#### 1.3 Correções pontuais

- A ordem 5.8.3 / 5.8.4 estava invertida no documento — a validação em
  simulador independente vinha depois da síntese.
- A varredura de velocidade foi refeita com quinze velocidades e sementes
  inéditas; a tabela da Seção 5.6.3 e a figura passaram a vir da mesma execução.

#### 1.4 O que entrou no relatório depois desta revisão (Versão 9)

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

#### 1.5 Um efeito de borda que a varredura nova revelou — *atribuição corrigida no mesmo dia*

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

### 2. Contexto que faltava: o modelo é bom em relação a quê?

Nenhum resultado do trabalho havia sido comparado a uma linha de base trivial.
Sem isso, "3,19 p.p." não tem escala. Tudo o que segue nesta seção foi
computado por `Python/herbert/linhas_de_base.py`, sobre a campanha de
velocidades contínuas (4 320 simulações, 30 sementes, partição 18/6/6) e a
configuração final — só o assento, cadeia de dois estágios.

#### 2.1 Linhas de base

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

#### 2.2 Teste de permutação

| | erro |
|---|---|
| rótulos reais | 3,19 p.p. |
| rótulos embaralhados (5 repetições) | 15,08 ± 0,10 p.p. |

O modelo com rótulos embaralhados degenera exatamente para a linha da média,
como esperado. **Não há vazamento**: o sinal aprendido é real.

#### 2.3 Validação cruzada por semente (k = 5)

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

### 3. Revisão crítica — o que ainda não se sustenta

Ordenado por gravidade.

#### 3.1 A verificação numérica MATLAB ↔ Python nunca foi executada

A Seção 3.1 afirma que a conversão foi verificada comparando matrizes, índices
de graus de liberdade e **séries temporais de aceleração**. As duas primeiras
foram feitas por leitura de código. A terceira **não foi feita**: o MATLAB não
está instalado nesta máquina e nenhuma série foi comparada numericamente.

A afirmação do texto é, portanto, mais forte do que a evidência. E o problema
piora depois das correções de 10/09, que alteraram a dinâmica em ~15 % de RMS
sem que nada fosse conferido contra a execução da referência.

**É a lacuna mais séria do trabalho.** O erro do `Kv` passou despercebido por
meses justamente porque essa verificação nunca ocorreu.

#### 3.2 Metade das campanhas ainda está na grade de seis velocidades

Só a campanha C foi regerada de forma contínua. Permanecem na grade:

- **D/E/F** (grade de 5 p.p.) — logo a Tabela 11 e o estudo de comprimento de
  quadro herdam o delineamento defeituoso;
- **G** (fora da grade) — o teste de graus inéditos foi medido **apenas nas seis
  velocidades de treino**, de modo que os 2,47 e 3,00 p.p. não dizem nada sobre
  velocidades intermediárias;
- **A e B** (sinal bruto) — alimentam o Estágio 1 da configuração de referência.

A validação "fora da grade" é, hoje, fora da grade **em degradação e dentro da
grade em velocidade**. O nome sugere mais generalidade do que ela tem.

#### 3.3 A comparação sistemática de modelos está na campanha antiga

As Tabelas 8, 9 e 11 vêm da campanha de grade. Não se sabe se a hierarquia
entre Ridge, PINN, Random Forest e regressão logística se mantém sob o
delineamento contínuo. É plausível que sim — a Ridge ganhou também na
comparação de sensor único —, mas não está verificado.

#### 3.4 O Estágio 1 com 100 % não é mérito, é facilidade do problema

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

#### 3.5 O viés de compressão de escala permanece sem explicação

Em toda avaliação externa o modelo comprime a escala em 9 a 15 %: separação
medida de 17,82 p.p. contra 21,00 reais no dataset_1, e 24,20 contra 26,66 no
dataset_2. Atribuí parte ao `m13`, mas o viés sobreviveu à correção.

Candidatos não testados: encolhimento da Ridge em direção à média (efeito
esperado da regularização, mas `α = 0,01` é pequeno); assimetria da grade de
treino; diferença residual entre os simuladores. **Não sei qual é**, e uma reta
de calibração o remove sem explicá-lo — o que é solução de engenharia, não de
método.

#### 3.6 Quase todos os números continuam sendo estimativas pontuais

*Resolvido em parte durante esta própria revisão.* A configuração final passou
a ter intervalo de confiança (Seção 2.3), e o resultado obrigou a corrigir o
"100,00 %" do Estágio 1 para 99,91 ± 0,15 %.

O restante do trabalho segue sem barra de erro: as Tabelas 8, 9 e 11, a
comparação entre modelos, os estudos de sensibilidade e as três validações
repousam todos numa única partição. Como o desvio entre dobras é de 0,04 p.p.,
**diferenças abaixo de 0,1 p.p. não devem ser lidas como reais**, e há
comparações no texto que discutem margens dessa ordem.

#### 3.7 A cascata é arquitetura frágil

O Estágio 2 recebe a classe da via como entrada categórica dura. Medido: trocar
uma classe altera a resposta em cerca de 90 p.p. Com Estágio 1 a 88 % de
acerto, o custo ao Estágio 2 foi de **+12,00 p.p.** — mais que dobrar o erro.

Um acoplamento por distribuição de probabilidade, em vez de `one-hot` do
`argmax`, degradaria suavemente em vez de catastroficamente. Não foi testado.

#### 3.8 O `m13` foi decidido por um comentário

A base traz `m13 = 62.697` ativo, `%32.697` comentado e o cabeçalho dizendo
"~90kg". Adotou-se 32,697 porque fecha os 90 kg. É inferência a partir de um
comentário, não de fonte. Deveria ser confirmado em Fedatto (2019) ou com o
orientador.

#### 3.9 Pendências menores

- A linha da PINN na comparação de sensor único é **piso**, não teto: 400 épocas
  fixas, sem varredura de λ.
- As 48 simulações da validação externa original **não existem mais em disco**.
- Nenhum resultado de destaque tem ruído de medição.
- O `Carro_biod.m` continua com `m13 = 62.697` ativo.
- `main.tex` segue desatualizado e com quatro desvios de norma.

---

### 4. Catálogo de testes de confiança

Reunidos por aquilo que cada um põe à prova. O estado indica o que já existe.

#### 4.1 Verificação de implementação — o código resolve o modelo pretendido?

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

#### 4.2 Validade do delineamento — o teste mede o que se supõe?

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

#### 4.3 Robustez a condições de aquisição — sobrevive a hardware real?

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

#### 4.4 Validade física — o modelo do fenômeno é adequado?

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

#### 4.5 Validação externa — funciona fora de casa?

| # | Teste | O que responde | Custo | Estado |
|---|---|---|---|---|
| E1 | Simulador independente | Outro código, mesma física | — | **feito** (840 sims) |
| E2 | Teste cego | Sem gabarito, resposta antes de conferir | — | parcial |
| E3 | Calibração com referências conhecidas | Quantas bastam para remover o viés? | minutos | **feito** |
| E4 | Cadeia completa com o sensor único | Fecha a ressalva do Apêndice B | ~10 min | **pendente** |
| E5 | Dados com a coluna `a1` | Comparar as duas configurações em dados externos | — | depende do professor |
| E6 | Ensaio em veículo instrumentado | A validação que falta | — | fora do escopo atual |

---

### 5. O que eu faria primeiro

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

### 6. Uma observação sobre o método de trabalho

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

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-14_tutorial_exemplos_e_comparacao_por_condicao.md -->

## 14/09/2026 (2) — Tutorial, exemplos, espectro por grau e todos os métodos por condição

Pedidos da sessão: revisar e melhorar o tutorial de execução; criar uma pasta de
exemplos e colocar exemplos de uso nos apêndices; um gráfico da FFT de cada grau
de degradação na mesma velocidade; gráficos de erro de todos os métodos por
velocidade, por degradação e por classe de via; uma figura dos graus de
liberdade do veículo; um fluxograma da pipeline proposta, com a implementação
em campo. Tudo foi feito e entrou no relatório (Versão 10). No caminho
apareceram **sete defeitos no próprio trabalho** — seção 3.

---

### 1. O que foi produzido

| arquivo | o que é |
|---|---|
| `06_EXEMPLOS/diagnosticar.py` | diagnóstico autocontido: arquivo ou pasta, formatos de celular e de intercâmbio, modelos genérico e final |
| `06_EXEMPLOS/gerar_exemplos.py`, `rodar_exemplos.sh`, `README.md` | 18 entradas em 5 exemplos, sementes 910 001+, saídas reais anotadas |
| `01_CODIGO/features/mfcc_generico.py` | extrator invariante copiado para o pacote, caminhos relativos a `01_CODIGO` |
| `03_RESULTADOS/modelos_treinados/modelo_generico/` e `so_assento_mfcc_vcont/` | os dois modelos que o diagnóstico usa |
| `analise/Figura_FFT_Degradacao.py` | FFT por grau, mesma via e velocidade, com modos e zeros de entre-eixos |
| `analise/Figura_Graus_Liberdade.py` | os 20 GL lidos de `[K]` e `[M]`; tabela dos 20 modos |
| `analise/Robustez_Aquisicao.py` | taxa de 200–1000 Hz × ruído de 0–300 µg/√Hz |
| `analise/Erro_por_Condicao.py` + `Figuras_Erro_por_Condicao.py` | campanha fatorial de 484 simulações, oito métodos em cascata |
| `analise/Figura_Fluxograma_Campo.py` | fluxograma do treinamento à operação em campo |

### 2. Resultados novos

#### 2.1 Espectro por grau (via C, 80 km/h, 5 vias iguais entre graus)

| saúde | RMS [m/s²] | modo de carroceria | salto da roda 1 | centroide 0,8–2,8 Hz |
|---|---|---|---|---|
| 100 % | 1,1895 | 1,60 Hz | 9,30 Hz | 1,715 Hz |
| 50 % | 1,0609 | 1,36 Hz | 8,54 Hz | 1,470 Hz |

- A degradação muda a forma do espectro entre **1 e 5 Hz**: +2,7 dB na banda mel
  de 1 Hz, até −4,7 dB entre 1,6 e 4 Hz e **−6,9 dB na banda de 4,3 Hz**. Acima de
  8 Hz, menos de ~2 dB.
- A banda de 4,3 Hz coincide com o primeiro **zero do filtro de entre-eixos**
  (f = (2k+1)·v/2(a+b) = 4,15 Hz a 80 km/h). Ali o movimento vertical não é
  excitado e a arfagem é máxima — plausivelmente por isso a degradação aparece
  mais forte nessa banda.
- O pico de salto da roda **não se desloca** no assento (9,60 Hz em todos os
  graus): a faixa é dominada pelas três rodas íntegras (9,33–10,31 Hz).
- A primeira versão do painel (c) dividia espectros raia a raia e mostrava picos
  falsos nos zeros de entre-eixos. Passou a comparar **energia por banda mel** —
  o que o MFCC vê — e os artefatos sumiram.

#### 2.2 Os modos que a degradação desloca (`modos_20gl.csv`)

Só três dos vinte se movem de forma apreciável: modo 2 (rolagem e arfagem,
1,60 → 1,36 Hz, −15,0 %), modo 4 (−2,7 %) e modo 8 (salto da roda 1,
9,30 → 8,54 Hz, −8,1 %). O salto da roda varia 8 % e não os 29 % de √d porque o
pneu não degrada: `f ≈ √((d·k1 + kt)/m1)/2π` dá 9,26 e 8,52 Hz — confere.

#### 2.3 Graus de liberdade (`fig_graus_de_liberdade.png`)

Lidos da própria matriz de rigidez: roda 1 dianteira do mesmo lado do assento;
assento 0,234 m à frente do CG e 0,375 m fora do plano médio — **o sensor fica
sobre o lado da roda degradada**. A cadeia do ocupante **ramifica**: do GL 9 saem
9→10→11→12→13→17 e 9→16→17; o 13 sustenta 14→15; do 17 em diante é linear até a
cabeça (GL 20). A Figura 1 do relatório, com cinco blocos empilhados, é uma
simplificação.

#### 2.4 Robustez à aquisição (via B, 80 km/h, 6 registros por condição)

| taxa | ruído µg/√Hz | sistema final | genérico |
|---|---|---|---|
| 1000 / 500 / 200 Hz | 0 | 1,64 p.p. | 1,93–1,96 p.p. |
| qualquer | 100 | 8,7–8,9 p.p. | 2,4–2,5 p.p. |
| qualquer | 300 | 14,6–14,8 p.p. (pior 17,8) | 2,9–3,0 p.p. (pior 5,5) |

**A taxa não importa; o ruído derruba o sistema final.** Ele nunca viu ruído no
treino. Para telefone, o genérico. Cobre em parte o teste R3 do catálogo.

#### 2.5 Todos os métodos por condição (484 simulações, 30 s, cascata completa)

| método | treino | erro geral | vel. da grade | vel. fora | viés |
|---|---|---|---|---|---|
| Ridge MFCC, chassi + assento | contínuo | **2,54** | 2,66 | 2,41 | +0,35 |
| só assento (sistema final 5.5.1) | contínuo | **3,12** | 3,20 | 3,02 | +0,35 |
| genérico | contínuo + ruído | **3,36** | 3,53 | 3,16 | +0,27 |
| PINN MFCC | grade | 6,76 | 5,11 | 8,73 | −0,02 |
| Ridge MFCC referência | grade | 7,84 | 2,37 | **14,41** | −1,77 |
| LSTM PhysicsAux | grade, pré-correção | 13,91 | 13,98 | 13,82 | −1,56 |
| Ridge estatístico | grade, pré-correção | 16,30 | 18,39 | 13,78 | +5,79 |
| só assento (Tabela 10) | grade | 23,70 | 2,80 | **48,78** | +14,39 |
| prever 75 % | — | 13,64 | | | |

1. **O defeito da grade de velocidades atinge também a configuração de
   referência**, não só o sistema final: o Ridge de dois sensores vai de 2,37 para
   14,41 p.p. fora da grade, com 45,7 p.p. a 50 km/h. As Tabelas 8, 9 e 14 não o
   detectam porque testam dentro da grade.
2. Com o delineamento corrigido, **o segundo sensor ainda compra 0,58 p.p.**
   (2,54 contra 3,12) — muito acima da dispersão de 0,04 entre dobras.
3. Ridge estatístico e LSTM PhysicsAux **não foram retreinados** depois das
   correções de 10/09 (arquivos de 01–02/09) e respondem quase uma constante
   (viés da LSTM de +23 a −26 p.p.). Erram mais que prever a média. Isso mede
   descasamento de domínio, não a capacidade das famílias.
4. Compressão de escala nos modelos bons: superestima 60–75 % em ~2 p.p. e
   subestima 100 % em 3–4 p.p.
5. Graus fora da grade de 10 p.p. **não** erram mais que os da grade, em nenhum
   modelo contínuo — a interpolação em degradação se confirma, agora fora da
   grade **nos dois eixos ao mesmo tempo** (teste D5 do catálogo: feito).
6. O Estágio 1 acertou a via em 484/484 para todos os métodos.

### 3. Defeitos encontrados no próprio trabalho

1. **O "efeito de borda a 20 km/h" do diário desta manhã tinha causa errada.** A
   varredura usou registros de 20 s; o modelo foi treinado com 30 s.

   | 20 km/h, mesmas vias | 20 s | 30 s |
   |---|---|---|
   | sistema final | 33,5 p.p. | 11,6 p.p. |
   | genérico | 4,8 p.p. | 4,4 p.p. |

   A 60 km/h a duração quase não importa (3,4 × 2,9). Refeita com 30 s, a
   varredura dá 3,15 p.p. a 20 km/h. **O sistema final é sensível à duração do
   registro em baixa velocidade** — achado real, mas diferente do publicado.
   Corrigido no relatório (5.6.3), na entrada de 14/09 e em `14_resultados_finais.md`.
2. **Tabela 5 e Figuras 8 e 9 eram da campanha B pré-correção.** RMS −3,1 % e
   "saturação" viraram −7,5 % monotônico; pico de 2 valores virou 3; centroide
   −17,0 % virou −15,3 %. O argumento da Seção 5.1 foi reescrito: o RMS não
   satura, mas concorre com a amplitude da via (um degrau de classe = ×2).
3. `Figuras_Espectro_MFCC.py` escrevia "e satura" e marcava modos em 1,2/1,8 Hz
   **como texto fixo** — continuava dizendo isso com os dados novos. Agora lê os
   picos dos dados.
4. **O `Teste_Final.py` do pacote `01_CODIGO/interop` não roda** (sem
   `gerar_dataset_mfcc` no caminho, sem `models/`). Todo o pacote `01_CODIGO`
   resolve `dados/` e `models/` ao lado de cada script — só funciona em `Python/`.
5. **Os exemplos de `05_INTERCAMBIO/exemplos` são pré-correção**: com os modelos
   atuais dão 15–20 p.p. de erro. O exemplo 4 de `06_EXEMPLOS` os substitui.
6. **O `Teste_Final.py` quebra com graus fora da grade** (`KeyError: 55` na matriz
   de confusão). As predições já estão gravadas; contornado com modo cego.
7. No meu `diagnosticar.py`: o resumo misturava arquivo cego com arquivo com
   gabarito, e a resposta gravada **dentro** da pasta era lida depois pelo
   `Teste_Final` como entrada. Corrigidos.

### 4. O que entrou no relatório (Versão 10)

| onde | o quê |
|---|---|
| 2.1 | Figura dos 20 GL e texto sobre a estrutura real |
| 2.3 | Filtro de entre-eixos: duas equações e as consequências |
| 2.4 / 2.4.1 | "experimentalmente" → "numericamente"; tabela dos modos; equação do salto da roda |
| 5.1 | Tabela 5, Figuras 8 e 9 regeradas; três observações reescritas; nota sobre a versão anterior |
| 5.1.2 | FFT por grau: figura, tabela e interpretação |
| 5.4.2 | Campanha fatorial: tabela e três figuras (velocidade, degradação e viés, via) |
| 5.6.3 | Refeita com 30 s; correção do efeito de borda |
| 5.6.4 | Robustez à taxa e ao ruído |
| 6.2.3 | Fluxograma e implementação em campo proposta |
| 6.4 / 6.5 | Ruído agora quantificado; trabalho futuro reescrito |
| Apêndice A | Roteiro rápido; onde executar; ferramentas novas; três cuidados com o `Teste_Final`; **A.7 com os seis exemplos e saídas reais**; A.8 rastreamento ampliado; A.9 exportar; A.10 problemas comuns |
| B.7 | registro desta passada |

### 5. Pendências que esta sessão acrescenta

1. Retreinar Ridge estatístico e LSTM PhysicsAux no simulador corrigido, ou
   retirá-los das comparações.
2. Refazer a comparação sistemática (Tabelas 8, 9 e 14) sob delineamento contínuo,
   para todas as famílias — hoje só o Ridge foi verificado assim.
3. Retreinar o sistema final com ruído e duração sorteados (ou adotar o genérico
   como sistema final, que é o que a Seção 6.2.3 já recomenda para campo).
4. Tornar `01_CODIGO/` executável no lugar, ou declará-lo só arquivo.
5. Corrigir a matriz de confusão do `Teste_Final.py` para graus fora da grade.
6. Investigar por que a duração pesa tanto a 20 km/h (hipótese: transitório de
   partida e componentes de período longo ocupam mais dos poucos quadros).

---

### 6. Conflito de publicação e junção com uma versão paralela

Ao publicar a Versão 10, o artefato recusou: outra sessão havia publicado às
23:41 UTC (versão `1789429307-30f1`) sobre a Versão 9. No momento da junção
nenhuma outra sessão estava ativa na máquina. A versão paralela alterava só o
Apêndice A: uma frase na introdução, uma linha `06_EXEMPLOS/` na tabela de
pastas e uma Seção A.7 própria.

Essa A.7 descrevia uma organização da pasta de exemplos (`01_diagnostico_assento/`,
`02_diagnostico_cego/`, `03_comparacao_espectral/` com `plotar_espectro_degradacao.py`)
**que não existe no repositório**, mandava rodar o `Teste_Final.py` a partir de
`01_CODIGO/` — que não funciona, seção 3 item 4 — e trazia uma Figura A.1
declaradamente *reconstruída e calibrada* pela Tabela 5 anterior à correção
(migração 1,8 → 1,2 Hz, hoje 1,8 → 1,4 Hz).

Decisão: **incorporar o texto válido e preservar o resto fora do relatório.**

- Incorporados: a frase da introdução, na íntegra; a descrição da pasta, fundida
  com a minha; o enquadramento dos três tipos de caso (resposta conhecida, cego,
  assinatura espectral), o título da A.7 e o da A.7.6; a ligação do teste cego
  com a operação em campo (Seção 6.2.2). Tudo aponta para os arquivos que existem.
- Não incorporados ao relatório: as instruções para arquivos inexistentes e a
  Figura A.1 sintética.
- Preservado na íntegra, com a figura: `LATEX_TCC/apendice_A7_versao_paralela_2026-09-14.html`.
  A cópia completa da versão paralela também está no diretório de resultados da
  sessão. Se a intenção era de fato criar aquela estrutura de pastas, dá para
  fazê-lo e reintroduzir a seção.

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-15_sabatina_banca_perguntas_respostas_referencias.md -->

## 15/09/2026 — Sabatina simulada: perguntas da banca, respostas, referências e o que fazer

Sessão de preparação para a defesa. O trabalho foi submetido à banca descrita
em `Revisor/prompt.txt`: um professor titular de dinâmica veicular, vibrações e
aprendizado de máquina, que ataca fraquezas reais com física correta, não
aceita adjetivo como resposta e dá o ponto quando a resposta é quantitativa. As
oito linhas de ataque do prompt (A a H) foram percorridas uma a uma.

A diferença em relação à revisão de 14/09 é que **cada pergunta foi respondida
com número**. Onde o repositório não tinha o número, ele foi produzido hoje por
`01_CODIGO/analise/Sabatina_Confundidores.py` (≈ 7 min; saídas em
`03_RESULTADOS/metricas/sabatina_*.csv`).

**O dia em três frases.**

1. **O sistema não enxerga amortecedor gasto.** Com só o amortecedor a 50 %, o
   sistema final lê **97 % de saúde**. O que ele mede é a mola.
2. **O Estágio 2 lê nível de energia, a ≈ 16 p.p. por dB no assento.** Tudo o
   que muda o nível sem mudar a suspensão vira degradação: ganho do sensor,
   pressão do pneu, carga, massa do ocupante, fixação do celular.
3. **A cascata não quebra na passagem entre estágios; quebra entre as classes
   de via.** Uma rugosidade a meio degrau entre B e C custa **45 a 52 p.p.** Vias
   reais não se distribuem em quatro níveis discretos.

---

### 0. Como ler esta entrada

Cada linha de ataque segue o mesmo roteiro:

| campo | o que contém |
|---|---|
| **Pergunta** | como a banca vai formular, na voz dela |
| **Onde dói** | a fraqueza real, com a seção do texto que a expõe |
| **Resposta que se sustenta** | o que dizer, com número e física |
| **Réplica da banca** | onde a resposta ainda cede, para não ser pego de surpresa |
| **Existe solução? Por que não foi usada?** | o que a literatura já faz e por que o TCC não fez |
| **Onde ler** | livro ou artigo, com o capítulo quando cabe |
| **Ação** | o teste que fecha a questão, com a identificação do catálogo de 14/09 |

As referências completas estão na Seção 7. As marcadas com ⚠ precisam ser
conferidas na fonte antes de entrar no texto.

---

### 1. Números novos produzidos hoje

Condição comum, salvo indicação: vias B e C, 80 km/h, sementes 940 001 a
940 003 (fora de todo treino), saúde 100, 75 e 50 %; seis registros por
célula. Os dois modelos são os de `06_EXEMPLOS/diagnosticar.py`: o **final**
(`so_assento_mfcc_vcont`, o do Resumo) e o **genérico** (treinado com taxa,
duração e ruído sorteados).

#### 1.1 Referência nesta condição

| modelo | viés médio | erro médio | acerto da via |
|---|---|---|---|
| final | −1,8 p.p. | 3,1 p.p. | 100 % |
| genérico | −1,2 p.p. | 3,2 p.p. | 100 % |

Nas tabelas abaixo, **Δ** é o viés da condição menos esse viés de referência.
É o efeito do fator, descontada a compressão de escala que o modelo já tem.

#### 1.2 Mola e amortecedor separados (teste F1 do catálogo)

Análise modal (`sabatina_modal.csv`):

| caso | modo 2 (rolagem/arfagem) | ζ do modo 2 ≈ | modo 8 (salto da roda 1) |
|---|---|---|---|
| íntegro | 1,603 Hz | 0,105 | 9,30 Hz |
| k e c a 50 % (Eq. 10 do texto) | 1,362 Hz (−15,0 %) | 0,093 | 8,54 Hz |
| **só k a 50 %** | 1,362 Hz (−15,0 %) | 0,144 | 8,54 Hz |
| **só c a 50 %** | **1,603 Hz (0,0 %)** | **0,078 (−25 %)** | **9,30 Hz** |

O ζ vem dos autovalores do sistema em espaço de estados, associados aos modos
pela ordem de |λ|. É indicativo, não exato.

O que os modelos treinados leem (`sabatina_confundidores_resumo.csv`):

| saúde real | só amortecedor: final / genérico | só mola: final / genérico |
|---|---|---|
| 75 % | **95,4 / 94,8 %** | 77,0 / 78,0 % |
| 50 % | **97,2 / 96,0 %** | 56,1 / 58,7 % |

Quando só o amortecedor degrada, o RMS do assento **sobe** 16 % (1,029 contra
0,888 m/s² do íntegro) e o modelo lê "suspensão saudável".

#### 1.3 A sensibilidade ao nível: ≈ 16 p.p. por dB

Teste de ganho (`sabatina_extra_resumo.csv`): o mesmo sinal multiplicado por um
fator, sem nenhuma mudança de forma espectral.

| ganho do sensor | Δ final | Δ genérico |
|---|---|---|
| +3 % | +4,0 p.p. | +3,9 p.p. |
| −3 % | −4,1 p.p. | −4,0 p.p. |
| +5 % | +6,6 p.p. | +6,5 p.p. |
| −5 % | −6,9 p.p. | −6,8 p.p. |

Isso dá **1,35 p.p. por 1 % de ganho, ou 15,6 p.p./dB**. O mesmo número sai por
outra via, dos coeficientes da Ridge do sistema final:

| atributo (padronizado) | coeficiente |
|---|---|
| `c0_mean` | **+187,5** |
| `c1_mean` | **+124,7** |
| `v` | −65,5 |
| classe A / D | +61,0 / −60,8 |
| classe B / C | +20,3 / −20,5 |
| soma dos \|coef.\| dos 10 `c*_std` | **2,9** |

Trocar a classe de via para a vizinha desloca a predição em ≈ 94 p.p. O degrau
de classe vale 6,02 dB, e **94 / 6,02 = 15,6 p.p./dB**, o mesmo número do teste
de ganho. O Estágio 2 é, em boa parte, um medidor de nível no assento
normalizado pela classe e pela velocidade. Os dez desvios-padrão por quadro não
contribuem com nada: dos 26 atributos, 16 trabalham.

A degradação real de 100 → 50 % baixa o nível do assento em 0,81 dB. Pela
regra, isso responde por ≈ 13 dos 50 p.p. O restante (≈ 3/4) vem da **forma**
(`c1`, `c3`, …). O sinal de forma existe, mas o canal de nível entra sem
filtro nenhum.

#### 1.4 Fatores não controlados (testes F4, F6, R4, R7 e F8)

| condição | nível no assento | Δ final | previsto por 15,6 p.p./dB | erro final / genérico | via certa (final) |
|---|---|---|---|---|---|
| ocupante 60 kg (massas escaladas) | +0,36 dB | **+5,9** | +5,7 | 5,1 / 5,7 | 100 % |
| ocupante 110 kg | −0,31 dB | **−2,2** | −4,9 | 4,3 / 3,8 | 100 % |
| pneu com rigidez −20 % | −0,94 dB | **−15,3** | −14,8 | 17,1 / 12,6 | 100 % |
| carga +150 kg na massa suspensa | −0,46 dB | **−9,2** | −7,2 | 11,0 / 10,0 | 100 % |
| velocidade informada 75 (real 80) | — | +5,4 | — | 4,8 / 3,7 | 100 % |
| velocidade informada 85 (real 80) | — | −5,0 | — | 6,8 / 4,1 | 100 % |
| buraco 3 cm × 1 m, um no registro | — | −7,0 | — | **14,1** / 4,1 | 89 % |
| celular sobre espuma, 25 Hz, ζ = 0,10 | — | +9,4 | — | 7,9 / 6,9 | 100 % |
| celular sobre suporte, 6 Hz, Q ≈ 3,3 | — | +44,7 | — | **43** / 52 | 78 % |
| celular sobre suporte, 4 Hz, Q = 2 | — | +74,5 | — | **73** / 90 | **0 %** |

A regra de 15,6 p.p./dB prevê o viés do pneu, do ocupante leve e da carga dentro
de 2 p.p. **Não** se aplica a mudanças de forma, como a do amortecedor ou a da
fixação do celular.

#### 1.5 Rugosidade entre as classes (bloco `via`)

`G_d(n_0) = 4^(c_n+1)·10⁻⁶` com `c_n` contínuo entre B (2) e C (3).
Arquivo `sabatina_via_intermediaria_resumo.csv`.

| c_n | nível relativo a B | classe atribuída | viés final (saúde 100 / 75 / 50) |
|---|---|---|---|
| 2,25 | +1,5 dB | B, B, B | **+18,9 / +23,9 / +22,6** |
| 2,50 | +3,0 dB | oscila B/C | erro de **52 / 49 / 48 p.p.** |
| 2,75 | −1,5 dB abaixo de C | C, C, C | **−28,4 / −23,3 / −24,6** |

O genérico erra o mesmo. Se a rugosidade real se distribui uniformemente dentro
de cada faixa de classe, o desvio médio em relação ao centro é de 1,5 dB. Isso
dá **≈ 20–25 p.p. de erro esperado só pela rugosidade**, uma ordem de grandeza
acima dos 3,21 p.p. do Resumo.

#### 1.6 Validade do modelo linear: o pneu sai do chão? (bloco `dlc`)

Coeficiente de carga dinâmica do pneu dianteiro esquerdo, DLC = σ(F_pneu)/F_estática,
no domínio da frequência com o mesmo espectro de via e a mesma coerência entre
trilhas do simulador (`sabatina_dlc.csv`). A última coluna é a fração do tempo
em que o modelo linear pede força de **tração** no pneu, P(F < 0) = Φ(−1/DLC).
No veículo real, isso é perda de contato.

| via, velocidade | DLC (íntegro / 50 %) | P(F_pneu < 0) | curso 3σ da suspensão |
|---|---|---|---|
| A a C, até 120 km/h | ≤ 0,27 / ≤ 0,31 | ≤ 0,06 % | ≤ 42 / 56 mm |
| D, 40 km/h | 0,31 / 0,35 | 0,05 / 0,23 % | 48 / 66 mm |
| **D, 80 km/h** | **0,44 / 0,50** | **1,2 / 2,3 %** | **70 / 92 mm** |
| **D, 120 km/h** | **0,54 / 0,62** | **3,2 / 5,3 %** | **85 / 111 mm** |

#### 1.7 A mola cedida muda a atitude estática (bloco `modal`)

| k₁ | rolagem estática | arfagem estática | assento | carga estática no pneu DE |
|---|---|---|---|---|
| 100 % | −0,23° | −1,58° | −132 mm | 5 877 N |
| 75 % | −0,66° | −1,38° | −140 mm | 5 653 N |
| 50 % | **−1,43°** | **−1,04°** | **−153 mm** | 5 260 N |

Uma mola enfraquecida inclina a carroceria em **1,2°** de rolagem. Um
inclinômetro de celular resolve décimos de grau. É um sinal DC, e o pipeline
o descarta: o banco mel começa em 0,5 Hz.

#### 1.8 Newmark: alongamento de período no passo adotado (1 ms)

Regra trapezoidal (aceleração média): Ω̄ = 2·arctg(Ω/2), com Ω = ω·Δt.

| modo | pontos por período | alongamento do período |
|---|---|---|
| 1,6 Hz (modo 2) | 625 | 0,001 % |
| 9,3 Hz (salto) | 108 | 0,03 % |
| 59,8 Hz (modo 19) | 16,7 | 1,2 % |
| 114 Hz (GL 19 **isolado**) | 8,8 | 4,1 % |
| **237,3 Hz (modo 20, maior autovalor)** | **4,2** | **16 %** |

---

### 2. Onde a própria banca erra — pontos que o aluno pode ganhar

Uma banca justa aceita correção feita com número. O prompt tem cinco premissas
que não conferem com o trabalho:

| premissa do prompt | o que o trabalho mostra | quem ganha o ponto |
|---|---|---|
| "Δt fixo em 0,5 ms" | O texto (2.2.1) e o código (`dt = 0.001`) usam **1 ms** | o aluno, **mas** perde outro: ver 3.B |
| "amortecimento de Rayleigh" | `C` é montada de **amortecedores discretos** (`Cv`, `Cb`); não é proporcional, os modos são complexos | o aluno: C é simétrica e semidefinida positiva, o sistema é dissipativo, e a estabilidade física vale sem Rayleigh |
| "celular sobre espuma ressoa em 4–8 Hz" | Celular **sozinho** sobre a espuma: k ≈ E·A/t; com E ≈ 20–60 kPa ⚠, A ≈ 0,01 m², t ≈ 0,06–0,1 m, k ≈ 2–10 kN/m, e m ≈ 0,2 kg → **≈ 16–35 Hz**. 4–8 Hz é o celular **no bolso**, sobre o ocupante (ressonância do corpo sentado em 4–6 Hz; Fairley e Griffin, 1989) | empate: os dois casos fazem mal (Seção 1.4: 25 Hz → +9 p.p.; 4–6 Hz → 43–90 p.p.) |
| "pressão do pneu e carga mudam o RMS da ordem de um degrau de classe" | Pneu −20 %: **−0,94 dB**; carga +150 kg: **−0,46 dB**; degrau de classe: **6,02 dB**. O Estágio 1 acertou 100 % em todos | o aluno, no Estágio 1. A banca, no Estágio 2: −15 e −9 p.p. |
| "entre 25 e 35 km/h o Estágio 2 vai a 180 p.p." | Era o delineamento antigo, de seis velocidades. Com velocidade contínua e 30 s, a varredura dá 3,15 p.p. a 20 km/h (5.6.3) | o aluno, desde que admita a sensibilidade à duração: 33,5 p.p. com 20 s a 20 km/h |

---

### 3. As oito linhas de ataque

#### A. O mecanismo: rigidez e amortecimento degradados juntos

**Pergunta.** "Sua Equação 10 aplica o mesmo `d` à mola e ao amortecedor, e todo
o método se apoia no deslocamento de ωₙ ∝ √k. Amortecedor gasto perde
amortecimento; a mola continua com a mesma rigidez. Com `d` só em `c`, o modo 2
se move? Quanto dos seus 3 p.p. vem de ωₙ e quanto de Q? Mostre que o método
sobrevive."

**Onde dói.** A Seção 6.4 admite a simplificação em uma frase ("desacopla ωₙ de
ζ"), mas nunca a quantifica, e o título fala em "degradação de suspensão". A
Equação 10 cita Ott et al. (2024) como apoio à perda conjunta. ⚠ Conferir se
eles degradam k e c juntos ou só a curva força–velocidade do amortecedor.

**Resposta que se sustenta.** Não sobrevive, e hoje isso tem número (Seção 1.2).
Com só o amortecedor a 50 %, o modo 2 fica em 1,603 Hz, o ζ cai ≈ 25 % e o
sistema lê 97 % de saúde. Com só a mola a 50 %, lê 56 %. Quase toda a
capacidade de discriminação vem de k. A de c é nula, ou até contrária: o
amortecedor gasto **aumenta** o RMS do assento em 16 %, e a regra de nível da
Seção 1.3 empurra a leitura para "saudável".

A informação sobre c não some do sinal. ζ de 0,105 para 0,078 eleva o pico do
modo 2 em ≈ 20·log(0,105/0,078) ≈ 2,6 dB. Mas isso fica no **mesmo canal de
nível** que a via, o pneu, a carga e o ganho do sensor ocupam (Seção 1.4). Um
modelo retreinado com c independente pode aprender, e terá de separar 2,6 dB de
pico de um ruído de nível que chega a 1 dB só com pneu e carga.

Há um segundo problema, do lado da mola. Molas helicoidais não perdem 50 % de
rigidez em serviço: k = G·d⁴/(8·D³·n_a) depende da geometria (Wahl, 1963). Mola
falha por **assentamento** (perda de altura livre, com a rigidez quase intacta)
ou por **fratura** (perda de espiras ativas, em que k até sobe). O caso
"k × 0,5" corresponde a mola quebrada ou bolsa pneumática vazando, e não a
desgaste. Assentamento muda a atitude estática, não a dinâmica linear (Seção
1.7), e o pipeline descarta o DC.

A frase que responde: *"Em d aplicado só a c, o sistema lê 97 % para um
amortecedor a 50 %: o método, como treinado, detecta perda de rigidez da mola,
não desgaste de amortecedor. A informação de amortecimento está no sinal como
~2,6 dB de pico no modo 2, mas no mesmo canal de nível contaminado pela via e
pelo sensor."*

**Réplica da banca.** "Então o título deveria ser 'detecção de perda de rigidez
da mola dianteira esquerda'. E a mola real não perde rigidez. Qual falha real
seu sistema detecta?" A resposta honesta: mola quebrada, ou suspensão
pneumática com vazamento. Assentamento só pelo DC, que o método não usa.

**Existe solução? Por que não foi usada?**
- *Identificação paramétrica com modelo* de k e c por roda, a partir de sinais de
  série (ESC, altura de rodagem): escola de Isermann (Weispfenning e Isermann,
  1997; Börner et al., 2002 ⚠). Não foi usada porque exige sensor no veículo, o
  que o título exclui.
- *Análise modal operacional* (só saída): SSI por referência (Peeters e De Roeck,
  1999; Brincker e Ventura, 2015) estima fᵢ **e ζᵢ** por modo, e ζ é exatamente o
  que o amortecedor muda. O custo é uma variância alta na estimativa de ζ
  (tipicamente dezenas de por cento com registros curtos ⚠), que precisa ser
  quantificada contra a mudança de 25 %.
- *Resposta transiente* a excitação conhecida (lombada, frenagem), com
  decremento logarítmico: é o ensaio de oficina (EUSAMA/Boge ⚠) levado ao
  movimento.
- *Aprendizado com defeitos reais de amortecedor*: Zehelein et al. (2020), já
  citado. Eles treinam com amortecedores defeituosos, não com k × d, e é o
  contraponto mais direto.
- Por que o TCC não fez: a parametrização por um único `d` veio do simulador de
  base e de Ott et al. (2024), e o trabalho priorizou uma variável de saída.
  Explicável, mas o texto precisa dizer o que isso custa.

**Onde ler.** Dixon, *The Shock Absorber Handbook*, sobre modos de falha e
degradação de amortecedores; Wahl, *Mechanical Springs*, sobre rigidez e
relaxação de molas; Gillespie, *Fundamentals of Vehicle Dynamics*, cap. 5
(*ride*); Isermann (2006, 2011); Brincker e Ventura (2015).

**Ação.** F1 **executado em parte hoje** (resultado negativo). Para fechar:
campanha com `d_k` e `d_c` independentes (grade 2D), Ridge com duas saídas e
erro reportado **separadamente** para cada uma. ~2 h de simulação. No texto:
levar o número para 6.4 e **reformular o Resumo**.

---

#### B. Linearidade e Newmark

**Pergunta 1.** "Um integrador incondicionalmente estável não mascara
instabilidade física, mas só porque seu sistema é linear e, por construção,
não pode se comportar mal. Suspensão degradada tem salto de roda com perda de
contato do pneu e abertura de válvula do amortecedor. Justifique a linearidade
**no caso degradado**."

**Onde dói.** Nenhum lugar do texto verifica se o regime simulado respeita as
hipóteses do modelo linear. O pneu é uma mola bilateral: puxa o carro para o
chão quando deveria sair dele.

**Resposta que se sustenta.** Com número (Seção 1.6): a linearidade é
defensável nas classes A a C em toda a faixa de velocidade (DLC ≤ 0,31;
tração no pneu em ≤ 0,06 % do tempo). **Não é** defensável na classe D a partir
de 80 km/h: DLC de 0,44 a 0,62, com tração em 1,2 a 5,3 % do tempo, e curso 3σ
de 70 a 111 mm, da ordem do curso até o batente em veículos de passeio
(⚠ conferir para o veículo de Fedatto). O pior caso é exatamente o degradado. A
classe D é ¼ das simulações e, com velocidade uniforme em 20–120 km/h, ≈ 40 %
delas estão acima de 80 km/h: **≈ 10 % do conjunto de treino está num regime
fisicamente inválido para o modelo.**

Sobre o amortecedor: amortecedores reais são assimétricos (extensão mais dura
que compressão, tipicamente de 2 a 3 vezes ⚠) e degressivos, com válvula de
alívio (Dixon, 2007; Duym, 2000). A assimetria gera 2º harmônico, e a soma de
modos gera intermodulação. O MFCC é um descritor de magnitude e não quebra com
isso, mas a leitura modal da Seção 2.4 deixa de valer.

**Réplica da banca.** "Então retire a classe D das afirmações, ou modele o
contato unilateral." Correto: o menor custo é restringir o domínio declarado a
A–C. Modelar contato exige integrador não linear (Newton por passo) e muda o
simulador de base.

**Pergunta 2.** "Seu Δt é ditado por um modo de 114 Hz do ocupante. O corpo
inteiro ressoa abaixo de ~15–50 Hz. Esse modo é físico, ou artefato do modelo
de parâmetros concentrados que você deixa 'contaminar o descritor do assento'?"

**Onde dói — e é pior do que a banca sabe.** A Seção 2.2.1 se contradiz duas vezes:
1. Diz que o GL 19 "impõe Δt ≤ 0,88 ms" e, dois parágrafos depois, "adota-se
   Δt = 1 ms, o que satisfaz a Equação 5". **Não satisfaz**: 1 ms dá 8,8 pontos
   por período a 114 Hz.
2. A Equação 5 define f_max como o **maior autovalor** do problema generalizado.
   Ele não é 114 Hz; 114,1 Hz é o GL 19 isolado, √(1,8·10⁶/3,5)/2π. O maior
   autovalor do modelo acoplado é **237,3 Hz** (modo 20, GL 18-19-20, em
   `modos_20gl.csv`). Pela equação do próprio texto, **Δt ≤ 0,42 ms**.

**Resposta que se sustenta.** Reescrever o critério pela banda que o descritor
usa, e mostrar que é suficiente (Seção 1.8). A regra trapezoidal não tem
amortecimento numérico: os modos altos mantêm a amplitude e erram só a
frequência (16 % a 237 Hz). O banco mel vai até 50 Hz, onde o pior erro é de
1,2 % (modo de 59,8 Hz, já fora da banda). Os modos de diagnóstico (1,4–9,3 Hz)
têm erro abaixo de 0,03 %. A convergência da Figura 3 confirma: 0,07 a 0,47
unidades de descritor a 1 ms. O critério honesto é "Δt tal que os modos **na
banda de análise** tenham ≥ 10 pontos por período, verificado por
convergência", não "o modo mais rápido".

Os modos de 60 e 237 Hz são artefatos do modelo de parâmetros concentrados: uma
cabeça de 1,5 kg sobre 156 kN/m e 3,5 kg sobre 1,8 MN/m. O corpo sentado ressoa
em 4–6 Hz, com um segundo pico em 8–12 Hz (Fairley e Griffin, 1989; Griffin,
1990). A frase "contamina o descritor espectral" não tem número por trás: ou se
calcula a FRF do assento a 114 e 237 Hz, ou se retira a frase.

**Um achado lateral.** A convergência não é monótona a 60 km/h: 1,2 ms dá erro
0,085 e 1 ms dá 0,47. Truncamento puro não faz isso. Hipótese a verificar: a
quantização do atraso entre eixos, `round(tdef/dt)` (a 60 km/h, 1,2 ms cai quase
exato em 134 passos, e 1 ms arredonda 160,8 para 161), ou algum efeito da
síntese do perfil.

**Existe solução? Por que não foi usada?** HHT-α (Hilber, Hughes e Taylor,
1977) ou Newmark com γ > 0,5 dissipam numericamente os modos altos espúrios;
Newton–Raphson por passo (Bathe) resolve contato e amortecedor não lineares.
Para detectar não linearidade nos dados: coerência, distorção harmônica,
transformada de Hilbert (Worden e Tomlinson, 2001). O TCC não usou porque o
modelo de base é linear e o trabalho herdou o integrador.

**Onde ler.** Chopra, *Dynamics of Structures*, cap. 5 (precisão e estabilidade
de Newmark); Hughes (1987), cap. 9 (alongamento de período da regra
trapezoidal); Bathe e Wilson (1973); Cebon (1999), sobre DLC e salto de roda;
Worden e Tomlinson (2001); Kerschen et al. (2006).

**Ação.** (i) Corrigir 2.2.1 (texto, 30 min). (ii) Levar a tabela de DLC para
6.4 e restringir a afirmação a A–C, ou declarar D como fora do domínio
validado. (iii) Investigar a convergência não monótona. (iv) Opcional: contato
unilateral no pneu (V9, novo; ~1 dia).

---

#### C. A interface entre o sensor e o assento

**Pergunta.** "Seu modelo mede o GL 8 diretamente. Um celular solto no banco
não é o GL 8: espuma, tecido e atrito formam uma interface complacente, não
linear, com ressonância própria. Seu ruído branco aditivo (5.6.4) não é uma
função de transferência **multiplicativa** que redesenha a banda de
diagnóstico. Quantifique H_mount. E qual banco, ocupado ou vazio?"

**Onde dói.** A Limitação "Montagem do sensor não modelada" está listada, mas o
Resumo conclui "viável sem instalar sensores no veículo".

**Resposta que se sustenta.** Com número (Seções 1.3 e 1.4):
- Fixação com ressonância na banda de diagnóstico (4–6 Hz, o caso do celular no
  bolso sobre o ocupante): **43 a 90 p.p.** de erro, e a 4 Hz o Estágio 1 erra
  todas as classes. O filtro amplifica justamente a banda de 4,3 Hz, a mais
  sensível à degradação (−6,9 dB entre 100 e 50 %).
- Fixação acima da banda (celular sozinho sobre espuma, ~25 Hz): +9 p.p.
- Erro de ganho de 3 %, dentro da tolerância de fábrica de um MEMS de consumo
  (⚠ conferir na folha de dados do sensor usado): **±4 p.p.**, maior que o erro
  inteiro do Resumo.

O argumento de física, que é o que a banca quer ouvir: no domínio cepstral uma
função de transferência multiplicativa vira **soma**. log|H|² entra somado em
cada banda mel, e a DCT o leva a um vetor constante somado aos MFCC. Em fala,
isso se remove por normalização da média cepstral, porque o canal é
estacionário e a fala não. Aqui **os dois são estacionários**: com um sensor e
sem referência, H_via·H_suspensão·H_fixação só se observam como produto. Não é
limitação de engenharia; é **identificabilidade**. A configuração de dois
sensores cancela a via, não a fixação.

Banco vazio: sem ocupante, a cadeia de 13 GL desaparece. O assento (25 kg sobre
105 kN/m) passa a ressoar sozinho em ≈ 10,3 Hz, e os modos 2 e 4, que têm o GL
13 entre os dominantes, mudam de forma. Nada disso foi treinado. Celular no
bolso: ele segue a pelve ou a coxa (GL 9–13), não o GL 8.

Deslizamento: com atrito tecido–capa μ ≈ 0,3–0,5 ⚠, o celular solto escorrega
com 3–5 m/s² laterais, ou seja, em qualquer curva. Descolamento vertical exige
aceleração do assento abaixo de −1 g. Na via D a 120 km/h o RMS do assento é
3,7 m/s² e 3σ ≈ 11 m/s² > g, então **na via D rápida o celular solto pula**.

**Réplica da banca.** "Então o celular tem que estar preso. Preso onde? Se
estiver num suporte no painel, ele mede o chassi, não o assento — e aí o seu
sistema de sensor único é o sensor errado."

**Existe solução? Por que não foi usada?**
- **Almofada de assento normalizada** (disco semirrígido entre ocupante e
  espuma, ISO 10326-1): é o método padrão de medir vibração no assento. Não foi
  usada porque é hardware, e o título promete zero hardware.
- **Suporte rígido no painel ou no para-brisa**: é zero hardware *instalado*
  (um suporte), com função de transferência conhecida e repetível. O sensor fica
  próximo do chassi. A Tabela 20 mostra que chassi + assento é o melhor
  (2,25 p.p.), mas **só o chassi nunca foi testado**. Vale testar: seria um
  celular num suporte, com um sinal mais próximo da suspensão.
- **Calibração de ganho pela gravidade**: seis posições estáticas do aparelho
  dão ±1 g de referência e fecham o erro de ganho em frações de por cento. Custo
  zero, e remove os ±4 p.p. do ganho.
- **Linha de base por veículo** (detecção de novidade): diagnosticar a
  **mudança** em relação à própria assinatura do carro quando saudável cancela
  fixação, veículo e ocupante, desde que se mantenham iguais. É o tratamento
  padrão da variabilidade operacional em monitoramento estrutural (Farrar e
  Worden, 2013; Sohn, 2007). Não foi usado porque o TCC formula uma estimativa
  **absoluta** treinada em simulação.

**Onde ler.** Ewins, *Modal Testing*, sobre fixação de acelerômetros,
ressonância de montagem e carregamento de massa; Brandt (2011); Randall (2011,
2017), sobre o cepstro e a separação entre fonte e caminho de transmissão;
ISO 10326-1; ISO 5982; Mohan et al. (2008), sobre reorientação virtual do
acelerômetro do celular; Sattar et al. (2018).

**Ação.** R7 **executado em parte hoje**. Para fechar: (i) sortear H_mount
(f entre 3 e 40 Hz, ζ entre 0,05 e 0,3) no treino do genérico e medir quanto o
erro sobe — a identificabilidade prevê que sobe; (ii) testar o cenário "só
chassi"; (iii) especificar a calibração por gravidade na Seção 6.2.3.

---

#### D. A cascata

**Pergunta.** "Você diz que não há perda por cascata porque o Estágio 1 acerta
100 %. Isso é consulta de amplitude: classes separadas por fator 2, sem ruído,
com carga e pneu fixos. Pressão de pneu e carga mudam o RMS da ordem de um
degrau de classe; o Estágio 1 vai confundir e passar o *one-hot* errado. E por
que um *one-hot* duro?"

**Onde dói.** A Seção 5.7 ainda afirma: *"Não há circularidade nem perda por
cascata: como o Estágio 1 acerta 100 %…"*. A Seção 5.5.1 do mesmo texto mostra
99,91 ± 0,15 % e 1 p.p. de degradação por 1 % de classe errada. **A frase tem
de sair.**

**Resposta que se sustenta.** Primeiro, corrigir a banca com número (Seção 2):
pneu e carga movem o nível em 0,5–0,9 dB, contra 6 dB por classe, e o Estágio 1
não erra. Depois, conceder o que é pior do que a banca disse:

1. **O perigo não é o Estágio 1 errar; é o Estágio 2 ler nível.** Os mesmos
   0,5–0,9 dB que não enganam o Estágio 1 entram no Estágio 2 a 15,6 p.p./dB:
   −9 e −15 p.p.
2. **As classes são discretas no treino e contínuas na rua.** Com rugosidade a
   meio degrau (Seção 1.5), o Estágio 1 escolhe a classe vizinha e o Estágio 2
   recebe um erro de nível de até ±3 dB: **+19 a +24 p.p. a um quarto de degrau,
   45–52 p.p. no meio.** Esse é o calcanhar de Aquiles da arquitetura.

Sobre a passagem suave: como o Estágio 2 é **linear no one-hot**, entregar as
probabilidades em vez do *argmax* é trivial e dispensa retreino:
ŷ = Σ_c p_c·ŷ(c), a média ponderada das predições por classe. Mas as
predições por classe distam ≈ 94 p.p. entre si, então 50/50 entre vizinhas cai
no meio — ainda ~47 p.p. longe de ambas. **A passagem suave não resolve.** O que
resolve é uma de três coisas:
- **Opção de rejeição** (Chow, 1970): se max p < limiar, não diagnosticar;
- **Estágio 2 invariante ao nível**: retirar `c0` (ou normalizar o espectro pela
  energia total) e deixar só a forma. Então a classe perde a razão de existir,
  o Estágio 1 some e o erro de ganho, pneu e carga cai junto;
- **Regredir a rugosidade** (log G_d(n₀)) em vez de classificá-la, e entregá-la
  contínua ao Estágio 2; ou treinar os dois juntos, com a via como tarefa
  auxiliar (Caruana, 1997; Ott et al., 2025, que o próprio trabalho cita).

Velocidade informada: ±5 km/h → ±5 p.p. no final (±2,8 no genérico). O
coeficiente de −65,5 em `v` torna o sistema sensível à velocidade que o
aplicativo reporta.

**Réplica da banca.** "Se tirar `c0` resolve, por que não tirou?" A resposta
honesta: o nível carrega ≈ ¼ da informação de degradação (Seção 1.3), e a
retirada ainda não foi medida. É o experimento de maior valor por minuto da
lista.

**Existe solução? Por que não foi usada?** Rejeição, *stacking* (Wolpert, 1992),
mistura de especialistas, multitarefa, calibração das probabilidades (Guo et
al., 2017). A cascata foi escolhida porque separava bem os problemas **na
simulação**, onde a via tem quatro níveis exatos. O defeito é do mesmo tipo do
da grade de velocidades (5.6.3): **reutilização de níveis** de um fator entre
treino e teste. A Seção 2.10 do próprio texto dá o nome ao problema.

**Onde ler.** Chow (1970); Caruana (1997); Hastie, Tibshirani e Friedman,
*The Elements of Statistical Learning*, cap. 3.4 (Ridge) e cap. 7 (erro de
predição); Quiñonero-Candela et al. (2009), sobre mudança de distribuição.

**Ação.** (i) **Retirar `c0` (e `c1`) do Estágio 2 e medir o custo em MAE e o
ganho em robustez** (~30 min sobre os atributos existentes) — prioridade 1.
(ii) Campanha com c_n contínuo em [1, 4] (D10, novo). (iii) Apagar a frase da
5.7.

---

#### E. Massa e postura do ocupante

**Pergunta.** "Os modos 2 e 4, os seus diagnósticos, têm o GL 13 do ocupante
entre os dominantes. 91,3 kg é um sorteio de uma população de 50 a 120 kg, e
postura e contato com o encosto mudam a massa aparente em dezenas de por cento
(ISO 5982). Quanto o modo 2 se move entre 60 e 110 kg, comparado aos 15 % da
degradação?"

**Resposta que se sustenta.** Com número (Seções 1.2 e 1.4):
- Modo 2: **1,654 Hz com 60 kg (+3,2 %), 1,545 Hz com 110 kg (−3,6 %)**, contra
  −15 % de 100 → 50 % de saúde. Só pela frequência do modo 2, a faixa 60–110 kg
  equivale a ≈ 23 p.p. de saúde (0,109 Hz de 0,241 Hz por 50 p.p.).
- O viés medido é **menor**: +5,9 p.p. com 60 kg e −2,2 com 110 kg, ≈ 8 p.p. de
  amplitude. Isso acontece porque o modelo lê sobretudo nível, e a massa do
  ocupante move o nível só ±0,35 dB. A regra de 15,6 p.p./dB prevê +5,7 para
  60 kg: confere.
- A ressalva que a banca vai exigir: só as massas foram escaladas, com rigidez
  e amortecimento fixos. Um ocupante real mais leve também é mais rígido, e a
  ressonância do corpo sentado fica perto de 5 Hz numa faixa larga de massas
  (ISO 5982). O teste de hoje é um limite, não uma caracterização.

**Réplica da banca — a mais difícil deste bloco.** "O corpo humano é **não
linear**: a ressonância da massa aparente desce quando a magnitude da vibração
sobe." Mansfield e Griffin (2000) medem uma queda de ≈ 5–6 Hz para ≈ 4 Hz
entre 0,25 e 2,5 m/s² ⚠. "Suas classes de via diferem por fator 2 em amplitude.
Na rua, a ressonância do ocupante **muda com a classe da via**, e seu modelo
linear não pode representar isso. Degradação, via e ocupante ficam confundidos
por um mecanismo que você não simulou."

**Existe solução? Por que não foi usada?**
- **Perguntar o peso do usuário** no aplicativo: custo zero, remove boa parte da
  massa como fator. Postura e não linearidade continuam.
- **Sortear o ocupante** no treino, dentro das faixas da ISO 5982 (massa,
  rigidez, amortecimento, com correlação física entre eles).
- **Estimar a massa** como mais um estágio (o próprio 6.5 propõe), com o risco
  de reintroduzir a fragilidade da cascata.
- Não foi usado porque o modelo de base traz um ocupante, e trocar o modelo
  biodinâmico exige conferir 13 GL.

**Onde ler.** Griffin, *Handbook of Human Vibration*, caps. 8 e 9; Mansfield,
*Human Response to Vibration*; Fairley e Griffin (1989); Mansfield e Griffin
(2000); ISO 5982:2019; Liang e Chiang (2006), já citado.

**Ação.** F4 **executado em parte hoje**. Para fechar: ocupante sorteado com
rigidez escalada (dois extremos: só massa, e massa com rigidez mantendo a
frequência); retreino com ocupante aleatório; medir o custo.

---

#### F. Validade externa: um carro, um modelo de via

**Pergunta 1.** "A impressão digital inteira — 1,8 → 1,4 Hz, salto de 9,3 → 8,5 Hz,
os zeros de entre-eixos em 4,15 e 12,44 Hz — é de **um** conjunto de parâmetros.
Mude o carro e os coeficientes da Ridge não valem mais. Mostre qualquer
transferência entre veículos, ou reescreva o título como 'este veículo
simulado'."

**Resposta que se sustenta.** Não há transferência entre veículos. As 840
simulações do simulador independente (5.8.3) usam **o mesmo modelo e os mesmos
parâmetros** — é verificação de código, não validade externa. Mais: a banda
mais sensível (4,3 Hz) está num zero de entre-eixos, f₀ = v/2(a+b). Um carro
com 2,5 m de entre-eixos, em vez de 2,68 m, move esse zero 7 %, e a região
"mais sensível" vai junto. A regra de nível (1.3) sugere a ordem de grandeza:
qualquer mudança de massa suspensa ou de rigidez que mova o nível do assento
em 1 dB custa ~16 p.p. A carga de +150 kg já custou 9.

**Pergunta 2.** "A ISO 8608 é gaussiana e estacionária. Via real tem buraco,
junta de dilatação e tampa de bueiro. Vocês agregam onze quadros pela **média**.
O que um buraco num quadro faz?"

**Resposta que se sustenta.** Com número (Seção 1.4): um buraco de 3 cm × 1 m
num registro de 30 s leva o final a 14,1 p.p. de erro médio. Na saúde de 100 %,
o erro chega a 34 p.p., e o Estágio 1 erra 1 em 3. O genérico fica em 4,1. Com
quadros de 5 s e passo de 2,5 s, um evento atinge 2 dos 11 quadros (≈ 18 %).
A **mediana** de 11 tolera até 5 quadros contaminados; a média não tolera
nenhum. Ressalva a favor do aluno: o pneu de contato pontual **exagera** eventos
curtos, porque o pneu real envolve comprimentos de onda menores que a pegada
(Schmeitz, 2004). O número de hoje é pessimista.

**Existe solução? Por que não foi usada?** Mediana ou média aparada (Huber e
Ronchetti, 2009); detecção e rejeição de eventos por curtose ou fator de crista
do quadro, como no *Pothole Patrol* (Eriksson et al., 2008); modelos de via não
gaussianos, com variância variável do tipo Laplace (Bogsjö, Podgórski e
Rychlik, 2012). Não foram usados porque, com dado estacionário e sem
*outliers*, a média é o estimador eficiente: nada no treino incentivava
robustez.

**Onde ler.** Dodds e Robson (1973); Bogsjö et al. (2012); Múčka (2018) ⚠ sobre
perfis ISO 8608 simulados; Schmeitz (2004); Huber e Ronchetti (2009); Kennedy e
O'Hagan (2001), sobre discrepância de modelo — o *gap* Sim2Real em linguagem
formal.

**Ação.** F5 (parâmetros de veículo perturbados em ±20 % e entre-eixos de 2,4 a
2,9 m, aplicando o modelo treinado) e F8 (**feito em parte hoje**). Trocar média
por mediana no extrator e medir nos dois cenários, limpo e com buraco (~20 min).

---

#### G. Operação não estacionária: curva, frenagem, orientação

**Pergunta.** "Seu modo mais sensível é rolagem/arfagem, e o assento está
0,375 m fora do plano médio: ele **lê rolagem**. Curva excita rolagem
diretamente, e muito mais que a rugosidade. Sua hipótese de 'sem curva' exclui
justamente a entrada que afogaria o seu melhor canal. E o celular tem
acelerômetro triaxial e giroscópio: por que não os usou para detectar e
descartar curva e frenagem, e para resolver a orientação desconhecida?"

**Resposta que se sustenta.** Ordem de grandeza, com os parâmetros do
simulador. A rigidez de rolagem é K_φ = Σkᵢ·w² + k_a·y_a² = **1,60·10⁵ N·m/rad**
(sem barra estabilizadora no modelo). O modelo não tem altura de CG; com braço
de rolagem suposto de 0,5 m ⚠, uma curva a 0,3 g dá φ ≈ 1,2°, e o assento se
desloca ≈ 7,6 mm na vertical. A entrada da curva é um degrau de momento que
excita o modo de 1,6 Hz com sobressinal e^(−πζ/√(1−ζ²)) ≈ 0,72, ou seja,
≈ 5,5 mm a 1,6 Hz → **≈ 0,6 m/s² de pico no assento**, decaindo em ~1 s. O RMS
do assento na via B a 80 km/h é 0,79 m/s²: **a mesma ordem, na mesma banda**.
A banca tem razão. Some-se a isso o vazamento da aceleração lateral para um
aparelho inclinado: 3 m/s² × sen 5° ≈ 0,26 m/s², abaixo de 1 Hz.

Por que não está na tese: a simulação não tem curva, e nada nela poderia testar
um detector de curva. É engenharia de aplicação (6.2.3), não método.

**Réplica da banca.** "Então quantas janelas válidas de 30 s tem um trajeto
urbano?" Ninguém mediu. Em rodovia, muitas; na cidade, possivelmente poucas. A
sensibilidade à duração a 20 km/h (33,5 p.p. com 20 s) piora isso. A saída a
favor do método: o extrator agrega **quadros**, e quadros de trechos válidos não
contíguos podem ser somados, desde que na mesma faixa de velocidade.

**Existe solução? Por que não foi usada?** Seleção de janelas por giroscópio
(|taxa de guinada| abaixo de um limiar), por GPS (|dv/dt| < 0,05 g) e por vetor
gravidade; reorientação virtual do acelerômetro pela gravidade (Mohan et al.,
2008). É prática padrão na literatura de monitoramento de via por celular
(Sattar et al., 2018). Não foi usada porque o problema foi posto em regime
estacionário.

**Onde ler.** Gillespie (1992), cap. 8 (rolagem); Jazar, *Vehicle Dynamics*;
Mohan et al. (2008); Sattar et al. (2018).

**Ação.** F7: ao menos especificar o seletor de janelas em 6.2.3, com
limiares. Opcional: simular a entrada de curva como momento de rolagem em degrau
e medir o viés (~1 h).

---

#### H. Verificação e verificabilidade

**Pergunta.** "Sua base numérica inteira repousa numa conversão para Python que
nunca foi executada contra o MATLAB. A Validação 2 não é reproduzível, e a linha
de sensor único nunca foi executada. Risque a Validação 2. Restam duas, no seu
simulador, sem ruído, com um ocupante e um veículo. **Em uma frase, sem a palavra
'campo', diga o que você demonstrou.**"

**Onde dói.** V3 continua pendente. E, na preparação desta sabatina, apareceram
**seis erros de texto** (Seção 4) — dois deles no Resumo/Abstract. Uma banca
que acha número desatualizado no Abstract passa a desconfiar de todos.

**Resposta que se sustenta (a frase).**

> *"Numa simulação linear, sem ruído, de um único veículo com os parâmetros de
> Fedatto, um ocupante de 91,3 kg, carga e pneus fixos, trajeto reto a
> velocidade constante e sensor rígido no grau de liberdade do assento, uma
> regressão Ridge sobre MFCC estima com erro médio de 3,2 p.p. uma perda
> proporcional e simultânea de rigidez e amortecimento numa só suspensão — lendo
> sobretudo o nível e a inclinação do espectro do assento, de modo que não
> detecta amortecedor gasto sozinho e confunde degradação com rugosidade
> intermediária, pneu, carga e ganho do sensor."*

É longa porque é honesta. A versão de uma linha, para o slide: *"Em
simulação, uma perda de rigidez de mola numa suspensão é legível pelo espectro
do assento."*

**Existe solução? Por que não foi usada?** Verificação código a código, com
tolerância declarada, e soluções manufaturadas (Oberkampf e Roy, 2010).
Resposta ao degrau e ao impulso comparada com `eig(K,M)` (V7 do catálogo). Não
foi feita porque não há MATLAB na máquina — o professor tem.

**Onde ler.** Oberkampf e Roy, *Verification and Validation in Scientific
Computing*, caps. 2 e 5–7; Roache (1998).

**Ação.** V3 (com o orientador), V5–V8 do catálogo, e a Seção 4 abaixo, que é
de hoje.

---

### 4. Erros de texto encontrados hoje — corrigir antes de qualquer outra coisa

Em `LATEX_TCC/TCC_artefato_revisado.html`, versão 10:

| # | onde | está | deveria estar |
|---|---|---|---|
| 1 | **Abstract** | MAE 4.06 p.p., 99.88 % within one band | 3.21 p.p. e 100,00 %, como no Resumo — **Resumo e Abstract divergem** |
| 2 | Resumo e Abstract | "classe identificada com 100,00 %" | 99,91 ± 0,15 % (5.5.1 e 6.4 já dizem isso) |
| 3 | 2.2.1 | "Δt = 1 ms, o que satisfaz a Equação 5" | não satisfaz (0,88 ms pelo GL 19; 0,42 ms pelo maior autovalor, 237 Hz); reescrever o critério pela banda (3.B) |
| 4 | 5.7 | "compra 1,5 p.p. — de 4,06 para 2,25" | 0,96 p.p., de 3,21 para 2,25 |
| 5 | 5.7 | "Não há circularidade nem perda por cascata: como o Estágio 1 acerta 100 %…" | apagar; 5.5.1 quantifica o custo da cascata |
| 6 | 5.8.2 | Tabela 22, linha Total: 2,83 / 3,98 | as linhas dão **2,47** (Ridge) e **3,00** (só assento); o Total é anterior à correção |
| 7 | 5.8.2 | "2,83 contra 2,25 p.p., diferença de apenas 0,25" | 2,47 contra 2,25, diferença de 0,22 |
| 8 | 5.8.4 | "4,06 e 3,00 p.p., diferença de 0,08" | 3,21 e 3,00, diferença de 0,21 |
| 9 | 5.8.4, Tabela 24 | "Externa em cascata — 3,44 p.p.*" na coluna do sistema final | retirar o número; deixar só a ressalva |

Os itens 4, 6, 7 e 8 são o mesmo defeito: números de antes de 10/09 que
sobreviveram à regeração. Vale uma busca por "4,06", "2,83", "3,98" e "2,58" no
documento inteiro.

> **Atualização, 15/09 à tarde.** Os itens 1, 2 e 4 a 9 foram corrigidos na
> passada que fixou a versão definitiva dos resultados — ver
> `2026-09-15_versao_definitiva_dos_resultados.md`. O sistema final passou a
> ser reportado pela execução de velocidades contínuas (3,19 p.p.), e não pela
> da grade (3,21). O item 3 (Seção 2.2.1) continua pendente.

---

### 5. Veredito da banca

**(i) Decisão:** revisão maior. Aprovável como TCC depois dela, porque o
trabalho é honesto sobre quase tudo. Não está pronto como afirmação de
engenharia: o Resumo afirma mais do que os dados sustentam.

**(ii) As três respostas mais fracas** (do próprio texto, já que a sabatina foi
simulada):
1. *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."*
   (Resumo) — contra 43–90 p.p. com fixação ressonante, ±4 p.p. com 3 % de
   ganho e 45–52 p.p. com rugosidade intermediária.
2. *"Adota-se Δt = 1 ms fixo, o que satisfaz a Equação 5."* (2.2.1) — o texto
   calcula o limite e o viola na frase seguinte.
3. *"Não há circularidade nem perda por cascata: como o Estágio 1 acerta 100 %."*
   (5.7) — refutada pela Seção 5.5.1 do mesmo documento.

**(iii) As três perguntas que ele precisa saber responder na defesa:**
1. "Com só o amortecedor a 50 %, o que o seu sistema lê?" — *97 %. Ele mede a
   mola. A informação de ζ existe (~2,6 dB de pico), mas no canal de nível.*
2. "Qual a sensibilidade do seu Estágio 2 ao nível do sinal, e o que isso
   significa para um celular?" — *15,6 p.p./dB; 3 % de ganho custam 4 p.p.,
   um pneu 20 % mais macio custa 15, e meia classe de rugosidade custa 20 a 50.*
3. "Em que regime o seu modelo linear deixa de valer?" — *Na classe D a partir
   de 80 km/h: DLC de 0,44 a 0,62, pneu em tração em 1–5 % do tempo e curso 3σ
   de 70–111 mm.*

**(iv) O que o trabalho faz melhor que a maioria.** A cultura de
autoauditoria: linhas de base triviais, teste de permutação, validação cruzada
por grupos, a normalização em densidade espectral que transformou 757 p.p. em
2,83, o teste fora da grade que distingue regressão de classificação por
construção, e um diário que registra os próprios erros e corrige atribuições
erradas no mesmo dia. A maioria dos trabalhos que a banca examina não sabe
dizer por que funciona. Este sabe dizer, com número, quando **não** funciona.

---

### 6. Plano de ação priorizado

Ordenado por valor sobre custo. Os códigos novos continuam o catálogo de 14/09.

| # | ação | custo | responde a | estado |
|---|---|---|---|---|
| 1 | Corrigir os 9 itens da Seção 4 | 1 h | H | pendente |
| 2 | Reescrever Resumo, Abstract e o fim de 6.1 com o demonstrado (frase de 3.H) | 1 h | A, C, H | pendente |
| 3 | **Estágio 2 sem `c0`/`c1`** (só forma): custo em MAE e ganho em robustez a ganho, pneu, carga e via intermediária | 30 min | C, D, E | pendente — **maior valor por minuto** |
| 4 | Levar para 6.4, com número: só amortecedor → 97 %; 15,6 p.p./dB; via intermediária; DLC na via D | 1 h | A, B, D | pendente |
| 5 | F1 completo: grade 2D (d_k, d_c), saída dupla | 2 h | A | parcial (hoje) |
| 6 | D10: campanha com c_n contínuo em [1, 4]; Estágio 1 por regressão de log G_d | 1–2 h | D | parcial (hoje) |
| 7 | Genérico v2: sortear ocupante (massa e rigidez), pneu, carga, ganho e H_mount | 3 h | C, E | pendente |
| 8 | Reescrever 2.2.1 (critério pela banda, tabela de alongamento); investigar a convergência não monótona | 1 h | B | pendente |
| 9 | Testar o cenário "só chassi" (celular em suporte) | 30 min | C | pendente |
| 10 | Mediana em vez de média na agregação dos quadros | 20 min | F | pendente |
| 11 | Especificar em 6.2.3: seletor de janelas (giroscópio, GPS, gravidade) e calibração de ganho por gravidade | 1 h de texto | C, G | pendente |
| 12 | Atitude estática (DC) como atributo para falha de mola | 1 h | A | ideia |
| 13 | V3 — execução comparada com o MATLAB | depende do orientador | H | pendente, crítico |

**Primeiro o 1 e o 2** (texto, sem simulação). **Depois o 3**: se o modelo só de
forma perder pouco, ele resolve de uma vez os ataques C, D e E, e vira o
resultado mais forte da defesa.

---

### 7. Referências para a defesa

Agrupadas pelo ataque que sustentam. ⚠ = conferir volume, páginas ou o
conteúdo exato na fonte antes de citar.

#### Dinâmica veicular, suspensão e amortecedor (A, B, G)
- DIXON, J. C. **The Shock Absorber Handbook**. 2. ed. Chichester: Wiley, 2007. — falhas, assimetria e curvas força–velocidade.
- WAHL, A. M. **Mechanical Springs**. 2. ed. New York: McGraw-Hill, 1963. — rigidez e relaxação de molas.
- GILLESPIE, T. D. **Fundamentals of Vehicle Dynamics**. Warrendale: SAE, 1992. — *ride* (cap. 5), rolagem (cap. 8).
- WONG, J. Y. **Theory of Ground Vehicles**. 4. ed. Hoboken: Wiley, 2008.
- JAZAR, R. N. **Vehicle Dynamics: Theory and Application**. 2. ed. New York: Springer, 2014.
- RILL, G. **Road Vehicle Dynamics: Fundamentals and Modeling**. Boca Raton: CRC Press, 2011. — rigidez vertical do pneu e pressão.
- CEBON, D. **Handbook of Vehicle–Road Interaction**. Lisse: Swets & Zeitlinger, 1999. — coeficiente de carga dinâmica, salto de roda.
- DUYM, S. W. R. Simulation tools, modelling and identification, for an automotive shock absorber in the context of vehicle dynamics. **Vehicle System Dynamics**, v. 33, n. 4, p. 261–285, 2000. ⚠
- SCHMEITZ, A. J. C. **A semi-empirical three-dimensional model of the pneumatic tyre rolling over arbitrarily uneven road surfaces**. Tese (Doutorado) — Delft University of Technology, 2004. — envolvimento de obstáculos pelo pneu.

#### Integração numérica e não linearidade (B)
- CHOPRA, A. K. **Dynamics of Structures**. 4. ed. Upper Saddle River: Pearson, 2012. — cap. 5.
- HUGHES, T. J. R. **The Finite Element Method: Linear Static and Dynamic Finite Element Analysis**. Englewood Cliffs: Prentice-Hall, 1987. — cap. 9, alongamento de período.
- BATHE, K.-J.; WILSON, E. L. Stability and accuracy analysis of direct integration methods. **Earthquake Engineering & Structural Dynamics**, v. 1, n. 3, p. 283–291, 1973.
- HILBER, H. M.; HUGHES, T. J. R.; TAYLOR, R. L. Improved numerical dissipation for time integration algorithms in structural dynamics. **Earthquake Engineering & Structural Dynamics**, v. 5, n. 3, p. 283–292, 1977.
- WORDEN, K.; TOMLINSON, G. R. **Nonlinearity in Structural Dynamics: Detection, Identification and Modelling**. Bristol: IOP, 2001.
- KERSCHEN, G.; WORDEN, K.; VAKAKIS, A. F.; GOLINVAL, J.-C. Past, present and future of nonlinear system identification in structural dynamics. **Mechanical Systems and Signal Processing**, v. 20, n. 3, p. 505–592, 2006.

#### Corpo humano e assento (C, E)
- GRIFFIN, M. J. **Handbook of Human Vibration**. London: Academic Press, 1990.
- MANSFIELD, N. J. **Human Response to Vibration**. Boca Raton: CRC Press, 2004.
- FAIRLEY, T. E.; GRIFFIN, M. J. The apparent mass of the seated human body: vertical vibration. **Journal of Biomechanics**, v. 22, n. 2, p. 81–94, 1989.
- MANSFIELD, N. J.; GRIFFIN, M. J. Non-linearities in apparent mass and transmissibility during exposure to whole-body vertical vibration. **Journal of Biomechanics**, v. 33, n. 8, p. 933–941, 2000. ⚠ conferir as frequências citadas em 3.E.
- ISO 5982:2019. Mechanical vibration and shock — Range of idealized values to characterize human biodynamic response under whole-body vibration.
- ISO 10326-1:2016. Mechanical vibration — Laboratory method for evaluating vehicle seat vibration — Part 1: Basic requirements. — almofada de assento.
- ISO 2631-1:1997. Mechanical vibration and shock — Evaluation of human exposure to whole-body vibration.

#### Medição e processamento de sinais (C, F)
- EWINS, D. J. **Modal Testing: Theory, Practice and Application**. 2. ed. Baldock: Research Studies Press, 2000. — fixação de transdutores.
- BENDAT, J. S.; PIERSOL, A. G. **Random Data: Analysis and Measurement Procedures**. 4. ed. Hoboken: Wiley, 2010.
- BRANDT, A. **Noise and Vibration Analysis: Signal Analysis and Experimental Procedures**. Chichester: Wiley, 2011.
- RANDALL, R. B. **Vibration-based Condition Monitoring**. Chichester: Wiley, 2011. — cepstro e caminho de transmissão.
- RANDALL, R. B. A history of cepstrum analysis and its application to mechanical problems. **Mechanical Systems and Signal Processing**, v. 97, p. 3–19, 2017.
- BRINCKER, R.; VENTURA, C. E. **Introduction to Operational Modal Analysis**. Chichester: Wiley, 2015.
- PEETERS, B.; DE ROECK, G. Reference-based stochastic subspace identification for output-only modal analysis. **Mechanical Systems and Signal Processing**, v. 13, n. 6, p. 855–878, 1999.

#### Via (F)
- DODDS, C. J.; ROBSON, J. D. The description of road surface roughness. **Journal of Sound and Vibration**, v. 31, n. 2, p. 175–183, 1973.
- BOGSJÖ, K.; PODGÓRSKI, K.; RYCHLIK, I. Models for road surface roughness. **Vehicle System Dynamics**, v. 50, n. 5, p. 725–747, 2012.
- MÚČKA, P. Simulated road profiles according to ISO 8608 in vibration analysis. **Journal of Testing and Evaluation**, v. 46, n. 1, 2018. ⚠

#### Diagnóstico com modelo e monitoramento sob variabilidade (A, C, E, F)
- ISERMANN, R. **Fault-Diagnosis Systems**. Berlin: Springer, 2006.
- ISERMANN, R. **Fault-Diagnosis Applications**. Berlin: Springer, 2011. — inclui suspensão e amortecedores.
- WEISPFENNING, T.; ISERMANN, R. Fault detection and diagnosis of components of the vehicle vertical dynamics. **Meccanica**, v. 32, p. 459–472, 1997. ⚠
- BÖRNER, M.; STRAKY, H.; WEISPFENNING, T.; ISERMANN, R. Model based fault detection of vehicle suspension and hydraulic brake systems. **Mechatronics**, v. 12, n. 8, p. 999–1010, 2002. ⚠
- FARRAR, C. R.; WORDEN, K. **Structural Health Monitoring: A Machine Learning Perspective**. Chichester: Wiley, 2013. — normalização de dados, detecção de novidade.
- SOHN, H. Effects of environmental and operational variability on structural health monitoring. **Philosophical Transactions of the Royal Society A**, v. 365, n. 1851, p. 539–560, 2007.
- WORDEN, K.; FARRAR, C. R.; MANSON, G.; PARK, G. The fundamental axioms of structural health monitoring. **Proceedings of the Royal Society A**, v. 463, n. 2082, p. 1639–1664, 2007. — o axioma de que a sensibilidade ao dano vem junto com a sensibilidade às condições operacionais, sem extração inteligente de atributos.

#### Celular como sensor (C, G)
- MOHAN, P.; PADMANABHAN, V. N.; RAMJEE, R. Nericell: rich monitoring of road and traffic conditions using mobile smartphones. In: **ACM SenSys**, 2008, p. 323–336. — reorientação virtual.
- ERIKSSON, J. et al. The Pothole Patrol: using a mobile sensor network for road surface monitoring. In: **ACM MobiSys**, 2008, p. 29–39.
- SATTAR, S.; LI, S.; CHAPMAN, M. Road surface monitoring using smartphone sensors: a review. **Sensors**, v. 18, n. 11, 3845, 2018.

#### Aprendizado de máquina, Sim2Real e cascata (C, D, F)
- TOBIN, J. et al. Domain randomization for transferring deep neural networks from simulation to the real world. In: **IEEE/RSJ IROS**, 2017, p. 23–30.
- QUIÑONERO-CANDELA, J. et al. (ed.). **Dataset Shift in Machine Learning**. Cambridge: MIT Press, 2009.
- KENNEDY, M. C.; O'HAGAN, A. Bayesian calibration of computer models. **Journal of the Royal Statistical Society B**, v. 63, n. 3, p. 425–464, 2001. — discrepância de modelo.
- CHOW, C. K. On optimum recognition error and reject tradeoff. **IEEE Transactions on Information Theory**, v. 16, n. 1, p. 41–46, 1970.
- CARUANA, R. Multitask learning. **Machine Learning**, v. 28, n. 1, p. 41–75, 1997.
- WOLPERT, D. H. Stacked generalization. **Neural Networks**, v. 5, n. 2, p. 241–259, 1992.
- GUO, C.; PLEISS, G.; SUN, Y.; WEINBERGER, K. Q. On calibration of modern neural networks. In: **ICML**, 2017.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. **The Elements of Statistical Learning**. 2. ed. New York: Springer, 2009.
- HUBER, P. J.; RONCHETTI, E. M. **Robust Statistics**. 2. ed. Hoboken: Wiley, 2009.
- FROST, C.; THOMPSON, S. G. Correcting for regression dilution bias. **Journal of the Royal Statistical Society A**, v. 163, n. 2, p. 173–189, 2000. — candidata a explicar a compressão de escala de 9–15 % (Limitação 15): ruído nos atributos atenua a inclinação.

#### Verificação (H)
- OBERKAMPF, W. L.; ROY, C. J. **Verification and Validation in Scientific Computing**. Cambridge: Cambridge University Press, 2010.
- ROACHE, P. J. **Verification and Validation in Computational Science and Engineering**. Albuquerque: Hermosa, 1998.

---

### 8. Ressalvas desta entrada

- Seis registros por célula, uma velocidade (80 km/h) e duas vias. Os números
  da Seção 1 são **ordens de grandeza**, suficientes para responder à banca, e
  não uma caracterização para o texto final sem ampliação.
- Ocupante: só as massas foram escaladas. Montagem do celular: filtro linear de
  2ª ordem, sem atrito, deslizamento ou descolamento. Buraco: contato pontual,
  que exagera o evento. Carga: somada só à massa suspensa, sem inércias.
- O ζ da Seção 1.2 associa autovalores complexos aos modos pela ordem de |λ|.
  É indicativo.
- A análise de DLC é no domínio da frequência, com a mesma coerência entre
  trilhas do simulador. Não substitui simulação com contato unilateral.
- A curva da Seção 3.G usa um braço de rolagem suposto (0,5 m), porque o modelo
  não tem altura de CG.
- Os modelos avaliados são os de `06_EXEMPLOS/diagnosticar.py`. O "final" é o
  `so_assento_mfcc_vcont`, o do Resumo.
- Reprodução: `python 01_CODIGO/analise/Sabatina_Confundidores.py` a partir de
  qualquer diretório (≈ 7 min), com o ambiente de `Python/.venv`.

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-15_versao_definitiva_dos_resultados.md -->

## 15/09/2026 (2) — Versão definitiva dos resultados: uma execução só no Resumo, no Abstract, nas tabelas e na conclusão

Ponto levantado na sabatina da manhã (Seção 4 da entrada anterior): **o Resumo
dizia 3,21 p.p. e o Abstract, 4,06 p.p.** Pedido: conferir qual é a execução
definitiva e fazer o Resumo, o Abstract, as tabelas e a conclusão usarem
exatamente a mesma versão dos resultados.

---

### 1. Diagnóstico: três execuções do mesmo sistema misturadas no texto

| execução | gerada em | erro | ±1 faixa | onde aparecia |
|---|---|---|---|---|
| campanha em grade de velocidades, **antes** da correção do simulador | 03/09 18:15 | 4,06 p.p. | 99,88 % | **Abstract**, **Figura 16**, e o `so_assento_mfcc.json` que estava em `03_RESULTADOS/metricas/` |
| campanha em grade, depois da correção | 10/09 08:49 | 3,21 p.p. | 100,00 % | Resumo, Tabelas 13, 20, 24 e 25, Seção 6.1, Apêndice B.2 — arquivo só em `Python/models/` |
| **campanha de velocidades contínuas**, depois da correção | 10/09 13:05 | **3,19 p.p.** | 100,00 % | Tabela 14 e validação cruzada (5.5.1) |

A causa do 4,06 no Abstract é de rastreabilidade: os arquivos de métricas em
`TCC_Final/03_RESULTADOS/` nunca foram atualizados depois de 10/09. Quem lia o
arquivo que o Apêndice A.9 indicava encontrava a execução anterior à correção. O
mesmo valia para `regressao_regressao_mfcc.json` (2,58 p.p. em disco, 2,25 no
texto) e para os dois arquivos da grade de 5 p.p.

Havia ainda duas inconsistências internas às tabelas:
- **Tabela 22**: a linha Total (2,83 / 5,85 / 3,98) era anterior à correção; as
  linhas por nível, as Figuras 22 e 23 e o `teste_fora_da_grade.csv` são de 10/09
  e dão 2,47 / 5,86 / 3,00.
- **Seção 5.6.2 e Tabela B.2**: "2,23 p.p., 45,90 %, F1 0,463" combinava o
  erro **após arredondamento** da execução de 10/09 (2,23) com a acurácia e o F1
  da de 03/09. A execução de 10/09 dá 2,66 p.p. de erro contínuo, 58,65 % e F1
  0,588.

### 2. Decisão: a execução definitiva é a de velocidades contínuas

`so_assento_mfcc_vcont`, gerada em 10/09 às 13:05. Três razões, todas do
próprio trabalho:

1. **É o sistema que o texto descreve.** A Tabela 26 (Seção 6.2.1) define o
   treinamento do sistema final como "6 velocidades sorteadas em 20 a 120 km/h…
   nenhuma velocidade do teste aparece no treinamento imediato". Isso é a
   campanha contínua, não a grade.
2. **É o modelo que o sistema usa.** `06_EXEMPLOS/diagnosticar.py --modelo final`
   carrega `so_assento_mfcc_vcont`.
3. **O modelo da grade é o que a Seção 5.6.3 mostra falhar** entre as próprias
   velocidades de treino (23,70 p.p. na campanha fatorial; 48,78 fora da grade de
   velocidades). Reportar o erro dele como resultado principal contradiz a seção
   que justifica a mudança de delineamento.

A diferença numérica é pequena (3,19 contra 3,21), menor que o desvio entre
dobras (0,04 p.p.), e não muda nenhuma conclusão. O que muda é que cada número
passa a ter uma origem só.

### 3. Números da versão definitiva

Todos sobre o conjunto de teste da campanha contínua (sementes 3400 a 3900,
864 simulações), salvo indicação:

| grandeza | sistema final (assento) | referência (chassi + assento) | arquivo |
|---|---|---|---|
| Estágio 1, teste | 100,00 %, F1 1,0000 | — | `so_assento_mfcc_vcont.json` |
| Estágio 1, treino | 99,96 % (1 erro em 2592) | — | idem |
| Estágio 1, validação cruzada | 99,91 ± 0,15 % | — | `linhas_de_base.json` |
| erro absoluto médio | **3,19 p.p.** | **2,26 p.p.** | `so_assento_mfcc_vcont.json`, `regressao_mfcc_vcont.json` |
| erro em validação cruzada (classe predita) | 3,29 ± 0,11 p.p. | — | `linhas_de_base.json` |
| R² / Spearman | 0,949 / 0,979 | 0,973 / 0,985 | idem |
| acerto exato (6 faixas) | 82,52 % | 92,94 % | idem |
| dentro de ±1 faixa | 100,00 % (nenhuma erra por mais de uma) | 100,00 % | idem |
| F1 após discretização | 0,827 | 0,930 | idem |
| **fora da grade em saúde e velocidade** (432 sim.) | **3,00 p.p.** | **2,38 p.p.** | `teste_fora_da_grade_vcont.csv` (novo) |

O teste fora da grade foi **refeito hoje** com os dois modelos definitivos
(`01_CODIGO/analise/Teste_ForaDaGrade_vcont.py`), sobre a campanha
`Python/dados/mfcc_offgrid_vcont` (sementes 8000–8200): graus de 55 a 95 % e
velocidades sorteadas continuamente, ausentes do treino. Os dois modelos usam a
mesma cascata, com a classe predita pelo Estágio 1 do sistema final, como em
`Erro_por_Condicao.py`. Resultado: via 100 % certa, 432 valores distintos em
cada modelo. É um teste mais exigente que o da Tabela 22, que é fora da grade
só em saúde.

O chassi compra **0,93 p.p.** de erro e **10,4 p.p.** de acerto exato, e não
mais 1,5 p.p. e 19 p.p. A comparação antiga opunha o sistema final numa campanha
à referência noutra.

### 4. O que foi alterado

**Relatório** (`LATEX_TCC/TCC_artefato_revisado.html`, cópia anterior em
`.bak-antes-v11`; 40 substituições, cada uma exigindo o trecho exato; PDF e DOCX regerados com `Python/herbert/exportar_documento.py`):

| onde | antes | depois |
|---|---|---|
| Resumo | 3,21 p.p.; 100,00 % | 3,19 p.p. (3,29 ± 0,11 em validação cruzada); 100,00 % (99,91 ± 0,15 %) |
| Abstract | **4,06 p.p.; 99,88 %** | igual ao Resumo, palavra por palavra |
| Tabela 13 e texto da 5.5 | 3,21 / 0,946 / 0,977 / F1 0,826; "uma única erra por mais de uma faixa" | 3,19 / 0,949 / 0,979 / 0,827; "nenhuma erra" |
| Figura 16 | regerada de `so_assento_mfcc_vcont.json` | antes vinha da execução de 03/09 (71 % de acerto exato) |
| 5.5 | "A cascata não introduz erro algum" | "propriedade da partição", com remissão a 5.5.1 |
| 5.5.1 | "3,19 contra os 3,21 da Tabela 13" | a Tabela 13 é a mesma campanha; 3,21 citado como campanha em grade |
| Tabela 16 | legenda sem campanha | "campanha em grade; na contínua, 2,26 p.p. (Tabela 20)" |
| 5.6.2 | 2,23 / 45,90 % / 0,463 / ρ 0,965; 71,4 → 45,9 % | 2,66 / 58,65 % / 0,588 / ρ 0,980; 82,5 → 58,6 % |
| Tabela 20 e 5.7 | 3,21 × 2,25 em campanhas diferentes; "compra 1,5 p.p., de 4,06 para 2,25"; "Não há perda por cascata: o Estágio 1 acerta 100 %" | 3,19 × 2,26 na mesma campanha; 0,93 p.p.; frase da cascata reescrita |
| Tabela 22 e 5.8.2 | Total 2,83 / 5,85 / 3,98; "2,83 contra 2,25, diferença de 0,25"; fator 2,1 | 2,47 / 5,86 / 3,00; "2,47 contra 2,25, diferença de 0,22"; fator 2,4; legenda da Figura 23 corrigida (a linha é da referência, não do final) |
| Tabela 24 e 5.8.4 | 3,21 / 3,44\* / 3,00 × 2,25 / 2,43 / 2,47; "4,06 e 3,00, diferença de 0,08" | 3,19 / 3,00 / não executada × 2,26 / 2,38 / 2,43 (histórico); "3,19 e 3,00" |
| 6.1 | 3,21; "uma única em 864"; "3,98 contra 3,21, diferença de 0,08"; referência 2,25 / 2,43 / 2,47; "1,5 p.p. e 19 p.p." | 3,19 com intervalos; "nenhuma"; "3,00 contra 3,19"; referência 2,26 / 2,38; "0,93 p.p. e 10,4 p.p." |
| 6.3.3 | (2,83 contra 2,25) e 5,85 | (2,47 contra 2,25) e 5,86 |
| Tabela 25 | "classifica sem erro em todos os conjuntos"; 3,21 | "não erra em validação e teste, 1 em 2592 no treino"; 3,19 e intervalos |
| A.9, B.2, B.4, B.7 | rastreamento para o arquivo de 03/09 | rastreamento para os arquivos de 10/09; B.4 passa a registrar a versão definitiva; B.7 registra esta passada |
| Apêndice A, tabela de programas | "Sistema final — 3,21 p.p." | 3,19 p.p. |
| Apêndice B, parágrafo do erro após arredondamento | "Na Tabela 13, o erro contínuo é de 3,21 p.p." | 3,19 p.p. (1,75 após arredondamento, igual nas duas execuções) |
| 5.8.1 | "2,43 p.p. externos consistente com os 2,25 p.p. do teste interno" — versões diferentes | comparado aos 2,58 p.p. dos mesmos modelos anteriores à correção |

**Arquivos de resultados** — substituídos pelas cópias de `Python/models/`
geradas em 10/09 (conferidas com `diff -rq`):

- `03_RESULTADOS/metricas/`: `so_assento_mfcc.json`, `so_assento_mfcc_5pp_f10.json`,
  `regressao_regressao_mfcc.json`, `regressao_regressao_mfcc_5pp_f10.json`;
  novos `so_assento_mfcc_vcont.json`, `regressao_mfcc_vcont.json`,
  `teste_fora_da_grade_vcont.csv`.
- `03_RESULTADOS/modelos_treinados/`: `so_assento_mfcc`, `so_assento_mfcc_5pp_f10`,
  `regressao_mfcc`, `regressao_mfcc_5pp_f10`; novo `regressao_mfcc_vcont`.
- `Python/Figura_ModeloFinal_SoAssento.py` passa a ler `so_assento_mfcc_vcont.json`.

### 5. O que não mudou, e por quê

- **Tabelas 8 a 11, 17 e a Seção 5.6.** São estudos feitos sobre a campanha em
  grade (comparação entre famílias, resolução da grade, comprimento do quadro).
  Comparam configurações **dentro** de uma mesma campanha e continuam
  internamente consistentes; o texto já as identifica como campanha em grade.
  Refazê-las sobre a campanha contínua é o item "regeração das campanhas
  restantes" dos trabalhos futuros.
- **Tabela 21 (validação externa, 48 simulações).** Continua como registro
  histórico: anterior à correção, sem o sistema final, sem os arquivos em disco.
  Na Tabela 24 aparece marcada assim, fora da versão definitiva.
- **Tabela 15 (validação cruzada).** Já era da campanha contínua. O 3,21 ± 0,04
  dela é a média das dobras com a classe real — coincidência numérica com o
  3,21 da grade, não o mesmo número.
- **`main.tex` e `sections/*.tex`.** Continuam desatualizados em relação ao
  HTML, como já registrado; o HTML é a fonte do PDF e do DOCX.
- **A Seção 2.2.1 (Δt)**, item 3 da sabatina, não é uma questão de versão dos
  resultados e fica para outra passada.

### 6. Como conferir

```bash
## nenhum valor de execução anterior deve restar no texto do sistema final
grep -o "4,06\|4.06\|99.88\|2,83 contra\|3,98 contra\|uma única erra" TCC_Final/LATEX_TCC/TCC_artefato_revisado.html
## o Resumo e o Abstract devem trazer 3,19 / 3.19
python TCC_Final/01_CODIGO/analise/Teste_ForaDaGrade_vcont.py     # 3,00 e 2,38 p.p.
```

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-15_validacao2_reexecutada.md -->

## 15/09/2026 (3) — Validação 2 reexecutada: o 3,44 vira registro histórico, e a cadeia completa mostra onde quebra

Apontamento da revisão: *"A validação externa do sistema de sensor único é
declarada como não reproduzível — reexecutar o teste ou retirar essa linha das
conclusões e apresentá-la apenas como resultado histórico não verificado."*

Foram feitas as duas coisas: a validação foi **reexecutada** com os modelos
definitivos, e o 3,44 p.p. passou a aparecer só como **registro histórico não
verificado**, fora de qualquer conclusão.

---

### 1. O que havia

A execução de 03/09 às 17h35 (`Teste_Final.py` sobre `/tmp/teste_prof`)
processou 48 simulações no formato de intercâmbio com os quatro modelos da
configuração de referência. O modelo de sensor único foi treinado às 18h15. O
registro, o `teste_final_metricas.json` e o `teste_final_predicoes.csv` não têm
coluna para ele. A linha "Só-assento: 79,17 %, F1 0,768, 3,44 p.p." da Tabela
21 não tem, portanto, origem verificável. Os arquivos de entrada estavam em
`/tmp` e se perderam.

### 2. Reconstrução da entrada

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

### 3. Resultado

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

### 4. O que mudou no relatório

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

### 5. Arquivos

- `01_CODIGO/analise/Validacao2_Reexecucao.py` (novo): regera a entrada, confere
  os 48 nomes, roda os três modelos.
- `03_RESULTADOS/metricas/validacao2_reexecucao_metricas.json` e
  `validacao2_reexecucao_predicoes.csv` (novos).
- `teste_final_metricas.json` e `teste_final_predicoes.csv` ficam como estão:
  são o registro histórico.

### 6. Ressalva que permanece

As 48 simulações são do mesmo simulador do trabalho. "Externa" aqui quer dizer
fora do treino e processada do sinal bruto no formato de intercâmbio, não
produzida por outro código — esse papel é da Seção 5.8.3 (840 simulações).

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-15_formulas_em_linha_como_texto.md -->

## 15/09/2026 (4) — Campos que sumiam do PDF: fórmulas em linha convertidas em texto

Apontamento da revisão: *"O texto ainda contém campos incompletos, como
intervalos de confiança ou símbolos que não aparecem na extração — conferir a
versão visual final do PDF e substituir todos os campos vazios antes da entrega."*

### Diagnóstico

Na tela, nada faltava: o intervalo "99,91 ± 0,15 %" aparece normalmente no PDF
(p. 42 conferida visualmente). Mas **todas as fórmulas em linha** (`$...$`) eram
desenhadas pelo MathJax como SVG, e SVG não é texto. Na extração, que é o que usam
a busca, a cópia, os leitores de acessibilidade e qualquer revisor automático, os
valores sumiam:

| onde | o texto extraído dizia |
|---|---|
| 5.2, 5.5.1, 6.4, B.7 | "a estimativa com intervalo de confiança é de %" |
| 4.2 | "18 para treinamento ( simulações), 6 para validação ( ) e 6 para teste ( )" |
| tabelas e texto | "R²", "ρ", "a₈", "Δt ≤ 0,88", "α = 0,01"… ausentes |

Eram 181 ocorrências (111 fórmulas distintas), mais duas em textos alternativos
de imagens.

### O que foi feito

As 181 fórmulas em linha foram convertidas em texto HTML comum, com Unicode e
`<i>`, `<sub>`, `<sup>`: "99,91 ± 0,15", "<i>R</i><sup>2</sup>",
"<i>ω</i><sub><i>n</i></sub>", "Δ<i>t</i> ≤ 0,88", "[<i>K</i>]{<i>φ</i>} =
<i>ω</i><sup>2</sup>[<i>M</i>]{<i>φ</i>}". A aparência é a mesma. As 26 equações
numeradas continuam como fórmula: visíveis no PDF, nativas no Word.

Cuidados na conversão:
- vírgula decimal (`0{,}01`, `0,25`) fica colada; vírgula seguida de espaço é
  separador e fica "1, 2, 3, 4" — do contrário "1,2,3,4" se leria como decimal;
- espaço depois de função ("arg max", "log 4");
- `\,` vira espaço inseparável ("14 400");
- blocos de código (com `$` de shell) não são tocados.

A lista completa das 111 conversões foi revisada antes de gravar.

### Verificação

| conferência | resultado |
|---|---|
| fórmulas em linha restantes no texto | 0 |
| equações numeradas intactas | 38 marcações `\[` |
| padrões de campo vazio no texto do novo PDF ("??", "( )", "de %", "= .", LaTeX cru) | 0 |
| "99,91 ± 0,15 %" no texto do PDF | 8 (as 4 menções no texto e 4 em tabelas) |
| p. 27 | "18 para treinamento (2592 simulações), 6 para validação (864) e 6 para teste (864)" |
| DOCX | os mesmos valores em texto; 78 objetos de equação nativos |
| inspeção visual | pp. 15, 27 e 33: índices, itálicos e letras gregas corretos |

O PDF passou de 85 para 86 páginas. Cópia anterior do HTML em
`LATEX_TCC/TCC_artefato_revisado.html.bak-antes-formulas-inline`. O artefato foi
republicado.

### Para não voltar

Fórmulas curtas no meio do texto devem ser escritas em texto (Unicode e
`<sub>`/`<sup>`), não em `$...$`. Se alguma for escrita em LaTeX, o conversor
`LATEX_TCC/formulas_inline_para_texto.py` refaz a conversão (sem `--aplicar`,
apenas lista).

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-15_correspondencia_matlab_python.md -->

## 15/09/2026 (5) — Correspondência MATLAB–Python: o texto passa a afirmar só o que foi conferido

Apontamento da revisão: *"Equivalência MATLAB–Python afirmada além da evidência.
O objetivo específico da 1.2 ainda diz 'verificando a equivalência numérica', e a
B.5 diz que a conferência 'confirmou a equivalência'. O teste V3 continua não
feito."*

**Escopo desta passada: só texto.** Nenhum experimento novo. O teste V3 (rodar
MATLAB e Python com os mesmos parâmetros e a mesma fase de via e comparar as
séries ponto a ponto) **não será feito neste trabalho**. Fica declarado como
limitação (6.4) e como trabalho futuro (6.5), o que o texto já fazia.

---

### 1. O que havia de errado

| onde | problema |
|---|---|
| 1.2, objetivo específico | "verificando a equivalência numérica" — nunca houve comparação de respostas |
| 3.1, título e texto | "Verificação Numérica"; "a conversão foi verificada" |
| 6.4 | "a correspondência … foi estabelecida comparando parâmetros" — "estabelecida" é forte demais |
| B.5, texto | "confirmou a equivalência entre as implementações" |
| **B.5, desatualizada** | dizia que a correção do `Kv` "implicaria regerar as 14 400 simulações, e não foi realizada" — **foi realizada em 10/09** |
| **B.5, título** | "Anomalia herdada do modelo original", enquanto o próprio texto concluía que **não** era herdada |
| **m13 sem destino** | 5.8.1 e A.10 citam "as correções de `Kv` e `m13` descritas no Apêndice B", mas o m13 não aparecia em lugar nenhum do apêndice |
| B.7 | "a equivalência … foi estabelecida por conferência" |

E um fato que o texto omitia: o Python **diverge de propósito** do MATLAB em dois
pontos, a massa do segmento 13 (32,697 contra 62,697 kg) e o passo de integração
(1 ms fixo contra `1/(10·v·nmax)`). Sem essas duas escolhas, as implementações não
dariam a mesma resposta nem mesmo com a conversão perfeita.

### 2. O que mudou

Cópia anterior em `LATEX_TCC/TCC_artefato_revisado.html.bak-antes-matlab-python`.

| onde | agora |
|---|---|
| 1.2 | "conferindo parâmetros, matrizes e índices de graus de liberdade contra o código de origem" |
| 3.1 | título "Conversão do Simulador e Conferência da Implementação"; "a conversão foi conferida"; a ressalva ganha as duas diferenças deliberadas (passo de integração, 2.2.1; massa do segmento 13, B.5) |
| 6.4 | "Correspondência … conferida no código, não por execução"; a comparação por execução "não foi realizada … e está fora do escopo deste trabalho"; as duas diferenças deliberadas |
| B.5 | reescrita: "Divergências da conversão e sua correção". Descreve a conferência como de código; o `Kv` (1 404,7 no lugar de 63 437,5 e 36 975,0, introduzido pela conversão); o m13 (62,697 ativo na base, 32,697 comentado; só 32,697 fecha os ~90 kg; a implementação independente da 5.8.3 usa o mesmo valor); a correção de 10/09 com as 14 400 simulações regeradas; o efeito (+10,8 %, +4,7 %, +15,2 % no RMS do assento) |
| B.7 | "a correspondência … apoia-se apenas na conferência de matrizes e parâmetros" |

A referência "correções de `Kv` e `m13` descritas no Apêndice B", na 5.8.1 e no
A.10, passou a ter destino.

### 3. O que continua valendo

- A limitação da 6.4 (um erro no laço de integração ou na síntese do perfil que
  preservasse as matrizes não seria capturado) permanece, e é a ressalva de maior
  alcance sobre a base numérica.
- O arquivo `01_CODIGO/simulacao/DoE_Simulacoes.m` e a base `Carro_biod.m`
  **mantêm 62,697 kg**. Decisão: não alterar a implementação de origem, que está
  preservada justamente para rastrear a conversão. A divergência fica
  documentada na B.5.

Fonte dos números: `2026-09-10_correcoes_simulador_e_grade_de_velocidades.md`, seção 2.
