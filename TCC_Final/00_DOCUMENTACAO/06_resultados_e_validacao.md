# 06 — Resultados, Validação e Discussão

> Material de base para o capítulo **4. RESULTADOS** do relatório.
> Logs completos: `03_RESULTADOS/logs_execucao/`. Métricas em JSON:
> `03_RESULTADOS/metricas/`.

---

## 6.1 Estágio 1 — Classificação da via ISO 8608

### Matriz de confusão — conjunto de teste

Modelo LSTM (2 camadas, 32 unidades), 6 features incluindo RMS do chassi,
sequências de 10 janelas (5 s de contexto), 1200 sequências de teste:

| real ↓ / predito → | A | B | C | D |
|---|---|---|---|---|
| **A** | **300** | 0 | 0 | 0 |
| **B** | 1 | **295** | 4 | 0 |
| **C** | 0 | 0 | **300** | 0 |
| **D** | 0 | 0 | 7 | **293** |

| Conjunto | Acurácia | F1 macro |
|---|---|---|
| Treino | 99,56 % | 0,9956 |
| Validação | 98,17 % | 0,9817 |
| **Teste** | **99,00 %** | **0,9900** |

Os 12 erros em 1200 amostras ocorrem **exclusivamente entre classes adjacentes**
(B↔C, D→C), padrão fisicamente coerente: as classes ISO 8608 são ordenadas por
rugosidade crescente e suas PSDs são contíguas, Equação (14).

### Generalização para vias inéditas

Inferência dos modelos treinados sobre 5 campanhas independentes (sementes 10–50),
sem re-treino:

| Campanha | NARX — Acurácia | NARX — F1 | LSTM — Acurácia | LSTM — F1 |
|---|---|---|---|---|
| seed 10 | 93,29 % | 0,9330 | 98,21 % | 0,9821 |
| seed 20 | 93,27 % | 0,9326 | 98,71 % | 0,9871 |
| seed 30 | 93,27 % | 0,9326 | 98,86 % | 0,9886 |
| seed 40 | 92,87 % | 0,9286 | 98,47 % | 0,9848 |
| seed 50 | 93,19 % | 0,9319 | 98,54 % | 0,9855 |
| **Média ± desvio** | **93,18 % ± 0,15** | 0,9317 | **98,56 % ± 0,22** | **0,9856** |

A variação de ±0,22 % entre campanhas confirma que os padrões de vibração por
classe são robustos a mudanças de realização do perfil de via. **O Estágio 1 pode
ser considerado resolvido.** O LSTM supera o NARX em ≈5,4 pontos percentuais, o
que se atribui à capacidade de integrar a evolução temporal ao longo dos 5 s de
contexto, contra os 3 instantes do atraso em derivação do NARX.

---

## 6.2 Estágio 2 — Estimativa da degradação: histórico completo das tentativas

Esta seção documenta também o que **não** funcionou, por ser parte essencial da
discussão metodológica.

| # | Abordagem | Features | Alvo | Resultado (teste) | Diagnóstico |
|---|---|---|---|---|---|
| 1 | LSTM / NARX (regressão) | estatísticas de janela | contínuo | *R*² ≈ 0,00 | Split por nível de degradação exigia extrapolação |
| 2 | Idem, split estratificado | estatísticas de janela | contínuo | *R*² ≈ 0,00 | Corrigido o split, permanece nulo |
| 3 | LSTM + perdas auxiliares (Ott et al., 2025) | razões adimensionais | contínuo | *R*² = 0,02 | Perdas corretas, mas representação sem sinal |
| 4 | Ridge ordinal | estatísticas agregadas por simulação | 6 classes | F1 = 0,209 | Primeiro resultado acima do acaso |
| 5 | LSTM janela deslizante | MFCC por janela | 6 classes | F1 = 0,06–0,12 | Contexto curto demais; ruído de janela |
| 6 | RandomForest | estatísticas agregadas | 6 classes | F1 = 0,04 | Treino 1,00 / val 0,00 — memorização |
| 7 | Regressão logística multinomial | MFCC agregado | 6 classes | F1 = 0,03 | Perde a estrutura ordinal |
| 8 | **PINN + MFCC (30 campanhas)** | **MFCC agregado** | **6 classes** | **F1 = 0,650** | Boa ordenação, calibração fraca |
| 9 | **Ridge sobre MFCC** | **MFCC agregado** | **contínuo** | **F1 = 0,904 / erro 2,58 p.p.** | **Solução final — ver 6.4-d** |

Os fracassos 1–3 têm causa comum, identificada apenas na Seção 4.2: **a
representação de entrada não continha a informação**. Nenhum ajuste de
arquitetura ou de função de perda poderia compensar isso. O fracasso 6 ilustra o
regime de poucos dados: um modelo de alta variância memoriza 96 simulações de
treino sem generalizar.

---

## 6.3 PINN sobre MFCC — classificação em 6 classes

> Esta foi a melhor solução por classificação. A **solução final** do trabalho é
> a regressão da Seção 6.4-d, que reduz o erro de 3,60 para 0,96 p.p. com um
> modelo mais simples. Esta seção é mantida por documentar a comparação.

**Configuração:** 30 campanhas (4320 simulações), divisão por campanha
(18 treino / 6 validação / 6 teste = 2592 / 864 / 864 simulações), *λ*_ord = 0,
*λ*_phys = 0,30, *λ*_res = 0,05.

### Matriz de confusão — conjunto de teste (864 simulações)

| real ↓ / predito → | 50 % | 60 % | 70 % | 80 % | 90 % | 100 % |
|---|---|---|---|---|---|---|
| **50 %** | **116** | 24 | 4 | 0 | 0 | 0 |
| **60 %** | 29 | **90** | 25 | 0 | 0 | 0 |
| **70 %** | 0 | 29 | **91** | 24 | 0 | 0 |
| **80 %** | 0 | 0 | 35 | **84** | 25 | 0 |
| **90 %** | 0 | 0 | 0 | 38 | **78** | 28 |
| **100 %** | 0 | 0 | 0 | 4 | 38 | **102** |

A matriz é **estritamente tridiagonal**: nenhuma predição erra por mais de duas
classes, e 99,07 % ficam dentro de ±1 classe. A rede acerta a **ordenação** da
degradação de forma quase perfeita; o que permanece difícil é a fronteira exata
entre níveis vizinhos — separados por apenas 10 pontos percentuais.

### Métricas por classe — teste

| Classe | Precisão | Recall | F1 | Suporte |
|---|---|---|---|---|
| 50 % | 0,8000 | 0,8056 | **0,8028** | 144 |
| 60 % | 0,6294 | 0,6250 | 0,6272 | 144 |
| 70 % | 0,5871 | 0,6319 | 0,6087 | 144 |
| 80 % | 0,5600 | 0,5833 | 0,5714 | 144 |
| 90 % | 0,5532 | 0,5417 | **0,5474** | 144 |
| 100 % | 0,7846 | 0,7083 | 0,7445 | 144 |
| **Macro** | 0,6524 | 0,6493 | **0,6503** | 864 |

As classes **extremas** (50 % e 100 %) são as mais fáceis — têm vizinho de um só
lado. As **centrais** são as mais difíceis, com destaque para 90 %, que é
confundida com 80 % e 100 % em proporções semelhantes.

### Resumo do modelo final

| Métrica | Treino | Teste |
|---|---|---|
| Acurácia | 94,29 % | 64,93 % |
| Acurácia tolerante (±1 classe) | 100,00 % | **99,07 %** |
| Erro ordinal médio | 0,057 | **0,360** |
| F1 macro | 0,9429 | **0,6503** |

A diferença treino–teste (0,94 vs 0,65) indica que o modelo ainda se beneficiaria
de mais dados — consistente com a curva de escala da Seção 6.4.

---

## 6.4 Curva de escala de dados

| Campanhas | Simulações de treino | F1 macro (teste) | Acurácia | ±1 classe |
|---|---|---|---|---|
| 10 | 864 | 0,478 | 48,3 % | 85,8 % |
| 20 | 1728 | 0,554 | 55,6 % | 92,5 % |
| **30** | **2592** | **0,650** | **64,9 %** | **99,1 %** |

Cada duplicação aproximada do conjunto de treino acrescentou entre 0,08 e 0,10 ao
F1 macro. **A curva não saturou** — mais campanhas devem continuar melhorando o
desempenho, e essa é a recomendação de trabalho futuro de maior retorno esperado.

---

## 6.4-b Estudo de resolução — grade de 5 pontos percentuais

Para determinar o **limite de resolução** do método, repetiu-se o experimento com
a grade refinada de 5 pp (11 classes: 50, 55, …, 95, 100), gerando 30 campanhas
de 264 simulações (**7920 simulações**). Como "±1 classe" passa a significar 5 pp
em vez de 10 pp, todas as comparações são feitas em **pontos percentuais**.

### Matriz de confusão — teste (1584 simulações)

| real ↓ / pred → | 50 | 55 | 60 | 65 | 70 | 75 | 80 | 85 | 90 | 95 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **50** | **95** | 31 | 13 | 4 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| **55** | 45 | **41** | 42 | 13 | 2 | 0 | 1 | 0 | 0 | 0 | 0 |
| **60** | 14 | 25 | **57** | 34 | 12 | 1 | 0 | 1 | 0 | 0 | 0 |
| **65** | 3 | 6 | 33 | **53** | 34 | 12 | 2 | 1 | 0 | 0 | 0 |
| **70** | 0 | 1 | 10 | 30 | **56** | 28 | 16 | 2 | 1 | 0 | 0 |
| **75** | 0 | 0 | 2 | 12 | 32 | **48** | 30 | 15 | 5 | 0 | 0 |
| **80** | 0 | 0 | 0 | 2 | 10 | 35 | **48** | 25 | 19 | 5 | 0 |
| **85** | 0 | 0 | 0 | 0 | 1 | 10 | 42 | **36** | 31 | 18 | 6 |
| **90** | 0 | 0 | 0 | 0 | 0 | 1 | 13 | 38 | **38** | 30 | 24 |
| **95** | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 15 | 34 | **34** | 59 |
| **100** | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 16 | 30 | **94** |

### Comparação entre as grades, com dados por classe igualados

| Configuração | Exato | ±5 pp | ±10 pp | ±15 pp | Erro médio | Ganho s/ acaso | Spearman |
|---|---|---|---|---|---|---|---|
| 10 pp / 6 classes (432 sims/classe) | **64,93 %** | 64,93 % | **99,07 %** | 99,07 % | **3,60 pp** | **5,40×** | 0,935 |
| 5 pp / 11 classes (288 sims/classe) | 30,40 % | 69,51 % | 86,74 % | 94,13 % | 6,03 pp | 3,02× | 0,861 |
| 5 pp / 11 classes (432 sims/classe) | 37,88 % | **81,31 %** | 96,97 % | **99,56 %** | 4,22 pp | 4,30× | 0,933 |

A terceira linha usa o **mesmo número de simulações de treino por classe** (432)
da grade de 10 pp, tornando a comparação limpa.

### Interpretação

**O passo de 5 pp não é resolvido de forma confiável** — apenas 37,9 % de acerto
exato. A explicação é física: pela Equação (7), 5 pp de degradação deslocam a
ressonância em ≈0,04 Hz na faixa central, **abaixo da resolução espectral de
0,2 Hz** dos quadros de 5 s usados no MFCC (Seção 4.1). O limite é da
representação, não do classificador.

**Mas a informação fina é aproveitada.** Na mesma tolerância física, a grade de
5 pp acerta **81,3 % dentro de ±5 pp**, contra 64,9 % da grade de 10 pp — que,
por construção, só acerta dentro de 5 pp quando crava exatamente o nível. O
modelo fino localiza a degradação com mais precisão na maior parte dos casos; ele
apenas erra mais quando erra, o que penaliza o erro médio (4,22 contra 3,60 pp)
pelas caudas nas classes centrais (85–95 %).

**A ordenação é equivalente:** Spearman 0,933 contra 0,935. As duas grades
ordenam a degradação igualmente bem — que é o objetivo declarado do trabalho. A
diferença está na calibração do valor absoluto, não na capacidade de ordenar.

**Dados seguem sendo o gargalo:** passar de 288 para 432 simulações por classe
reduziu o erro médio em 30 % (6,03 → 4,22 pp) e elevou o Spearman de 0,861 para
0,933. A curva não saturou.

> **Recomendação para o relatório.** Reportar a grade de 10 pp como configuração
> de operação e a de 5 pp como **estudo de sensibilidade/resolução**. O F1 macro
> de 0,3735 na grade fina não deve ser lido como piora: são 11 classes (acaso =
> 9,1 %), com desempenho 4,1× acima do acaso e ordenação praticamente idêntica.

---

## 6.4-c Comprimento do quadro MFCC — testando o limite de resolução

A Seção 6.4-b levantou a hipótese de que o limite do método seria a resolução
espectral do MFCC (0,2 Hz com quadros de 5 s). Para testá-la, os MFCCs foram
reextraídos com quadros de 10 s (0,1 Hz) e 15 s (0,067 Hz) **nas mesmas
simulações e nos mesmos perfis de via** — comparação pareada.

### Medição direta de sinal e ruído

Em ensaio controlado (via A, 60 km/h, 11 níveis × 4 perfis de via):

| Quadro | Sinal (separação de 5 pp) | Ruído (entre vias) | d′ = sinal/ruído |
|---|---|---|---|
| 5 s | 0,0654 | 0,1061 | 0,612 |
| 10 s | 0,0646 | 0,0960 | 0,687 |
| 15 s | 0,0648 | 0,0890 | 0,772 |

**A hipótese estava errada quanto ao mecanismo.** O sinal é praticamente
constante — quadros mais longos **não revelam mais informação de degradação**.
O que melhora é o ruído, que cai 16 %. A explicação correta: um quadro mais
longo coloca mais raias de FFT dentro de cada filtro mel, reduzindo a variância
da estimativa de energia por banda. É redução de variância, não resolução.

Coerente com isso, 5 pp de degradação deslocam a ressonância em ≈0,04 Hz —
abaixo de 0,067 Hz mesmo com quadros de 15 s. **Nenhum** dos comprimentos
resolve o deslocamento; todos apenas estimam a energia de banda com mais ou
menos variância.

### Efeito no desempenho (média ± desvio de 3 inicializações, grade de 5 pp)

| Config | Quadro 5 s | Quadro 10 s | Quadro 15 s |
|---|---|---|---|
| A — só CE | 4,74 ± 0,12 pp | **4,14 ± 0,18 pp** | 4,48 ± 0,10 pp |
| B — CE + ordinal | 4,69 ± 0,16 pp | **4,00 ± 0,04 pp** | 4,39 ± 0,10 pp |

Ótimo em **10 s**, com leve regressão em 15 s — quadros mais longos reduzem a
variância por banda, mas sobram menos quadros para promediar (3 contra 11), e as
features de desvio-padrão entre quadros perdem confiabilidade.

---

## 6.4-d Regressão × classificação — mudança do modelo recomendado

Ao investigar as features do quadro de 15 s, uma **regressão Ridge** usada como
sondagem superou a PINN por margem ampla. O teste foi formalizado
(`01_CODIGO/modelos/Regressao_Degradacao_Pipeline.py`) com **features idênticas**
e o **mesmo split por rodada**:

| Dataset | Modelo | F1 macro | Acurácia | Erro (p.p.) |
|---|---|---|---|---|
| 10 pp, quadro 5 s | PINN (6 classes) | 0,650 | 64,9 % | 3,60 |
| 10 pp, quadro 5 s | **Ridge** | **0,904** | **90,4 %** | **0,96** |
| 5 pp, quadro 10 s | PINN (11 classes) | 0,401 | 39,6 % | 4,14 |
| 5 pp, quadro 10 s | **Ridge** | **0,652** | **65,0 %** | **1,84** |

### Matriz de confusão — Ridge, grade de 10 pp, teste (864 simulações)

| real ↓ / pred → | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|
| **50** | **138** | 6 | 0 | 0 | 0 | 0 |
| **60** | 5 | **127** | 12 | 0 | 0 | 0 |
| **70** | 0 | 3 | **130** | 11 | 0 | 0 |
| **80** | 0 | 0 | 1 | **135** | 8 | 0 |
| **90** | 0 | 0 | 0 | 5 | **135** | 4 |
| **100** | 0 | 0 | 0 | 0 | 28 | **116** |

Acurácia 90,39 % | **100 % dentro de ±1 classe** | F1 macro 0,9043.

### A métrica que de fato importa

A regressão entrega uma estimativa **contínua** — e é ela a grandeza física de
interesse:

| Dataset | Erro absoluto médio | Mediana | Percentil 90 | R² | Spearman |
|---|---|---|---|---|---|
| 10 pp, quadro 5 s | 2,58 pp | 2,27 pp | 5,18 pp | 0,9645 | 0,9827 |
| 5 pp, quadro 5 s | 2,45 pp | — | — | — | 0,9833 |
| **5 pp, quadro 10 s** | **2,33 pp** | — | — | — | **0,9843** |
| 5 pp, quadro 15 s | 2,50 pp | — | — | — | 0,9820 |

**O erro contínuo é ≈2,3–2,6 pp em todas as configurações.** A acurácia de
classificação é apenas consequência de como esse valor é discretizado:
arredondar ±2,4 pp para uma grade de 10 pp quase sempre acerta (90 %); para uma
grade de 5 pp (meio passo = 2,5 pp, da ordem do erro) acerta ~65 %. As duas
acurácias descrevem **o mesmo estimador** — o que resolve a aparente
contradição entre as Seções 6.3 e 6.4-b.

**Por que a regressão vence:** a relação MFCC → degradação é suave e quase
monotônica (|r| até 0,999). Tratar o alvo como N classes independentes descarta
essa estrutura, exigindo aprender N−1 fronteiras de decisão a partir de dados
limitados. A regressão regularizada é o viés indutivo correto.

> **Recomendação para o relatório.** Reportar a **regressão como modelo final do
> Estágio 2**, com erro absoluto médio de 2,3–2,6 p.p. como métrica principal, e
> a classificação como forma de apresentar o resultado em faixas operacionais. O
> F1 depende arbitrariamente da grade escolhida; o erro contínuo, não.

---

## 6.5 Estudo de ablação — contribuição de cada termo da perda

Média ± desvio-padrão de **3 inicializações** (sementes 42, 43, 44), com a mesma
divisão de dados:

| Configuração | Val F1 | Teste F1 | Teste Acurácia | Teste ±1 | Erro ordinal |
|---|---|---|---|---|---|
| A — apenas ℒ_CE | 0,6352 ± 0,0059 | 0,6355 ± 0,0281 | 63,46 ± 2,82 % | 98,26 ± 0,25 % | 0,383 ± 0,026 |
| B — ℒ_CE + ℒ_ord | 0,6352 ± 0,0059 | 0,6355 ± 0,0281 | 63,46 ± 2,82 % | 98,26 ± 0,25 % | 0,383 ± 0,026 |
| **C — PINN completa** | **0,6406 ± 0,0061** | **0,6435 ± 0,0075** | 64,27 ± 0,77 % | 98,42 ± 0,52 % | **0,373 ± 0,010** |

As linhas A e B são idênticas porque a varredura selecionou *λ*_ord = 0 neste
regime de dados, fazendo B degenerar em A.

### Discussão — a perda ordinal

A varredura de *λ*_ord, avaliada na validação:

| *λ*_ord | Acurácia | ±1 classe | Erro ordinal | F1 macro |
|---|---|---|---|---|
| **0,0** | **64,35 %** | **97,92 %** | **0,377** | **0,6435** |
| 0,1 | 64,12 % | 96,76 % | 0,391 | 0,6419 |
| 0,3 | 63,08 % | 97,57 % | 0,394 | 0,6307 |
| 0,6 | 62,85 % | 97,57 % | 0,396 | 0,6275 |
| 1,0 | 64,00 % | 96,64 % | 0,394 | 0,6399 |

Com 30 campanhas, *λ*_ord = 0 vence **inclusive nas métricas ordinais** — a
conclusão não é um artefato de avaliar pelo F1.

Porém, no regime de **20 campanhas**, a mesma varredura selecionou *λ*_ord = 0,3,
e o termo melhorou todos os indicadores: F1 de 0,5085 para 0,5225, acurácia
tolerante de 91,5 % para 92,5 % e erro ordinal de 0,530 para 0,519.

> **Interpretação.** A perda ordinal funciona como um *a priori* estrutural: ela
> injeta a informação de que as classes são ordenadas. Esse conhecimento é
> valioso quando os dados são escassos, e torna-se redundante — ou levemente
> restritivo — quando a representação (MFCC) e o volume de dados já permitem que
> a ordenação **emerja espontaneamente** da entropia cruzada. A matriz de
> confusão tridiagonal da Seção 6.3 foi obtida **sem** penalidade ordinal
> explícita.

### Confirmação da hipótese na grade de 5 pp

A interpretação acima gerou uma previsão testável: se o termo ordinal é um
*a priori* útil apenas quando o problema é difícil, ele deveria **voltar a ser
selecionado** na grade refinada de 5 pp (Seção 6.4-b), que é substancialmente
mais difícil. A previsão se confirmou:

| Experimento | Dificuldade | λ_ord selecionado | Melhor configuração |
|---|---|---|---|
| 10 pp, 30 campanhas | menor | 0,0 | C (empatada com A) |
| 5 pp, 20 campanhas | maior | 0,3 | **B — CE + ordinal** |
| 5 pp, 30 campanhas | maior | **0,6** | **C — PINN completa** |

O peso ordinal selecionado **cresce com a dificuldade do problema**. Na grade de
5 pp com 30 campanhas, tanto o termo ordinal quanto os físicos contribuem, e a
PINN completa vence a ablação (val F1 = 0,3767 ± 0,0121 contra 0,3708 ± 0,0099 do
baseline; erro ordinal 0,929 contra 0,948).

Isso reforça a leitura geral: **o conhecimento estrutural embutido na função de
perda — ordem das classes e lei física — vale mais quanto menos o dado sozinho
resolve o problema.**

### Discussão — os termos physics-informed

A configuração C supera A na média por margem pequena (+0,005 em validação,
+0,008 em teste). O efeito mais expressivo está na **dispersão**:

| Métrica | Desvio em A | Desvio em C | Redução |
|---|---|---|---|
| Teste F1 macro | 0,0281 | 0,0075 | **3,7×** |
| Teste acurácia | 2,82 % | 0,77 % | **3,7×** |
| Erro ordinal | 0,026 | 0,010 | **2,6×** |

Os termos físicos atuam sobretudo como **regularizador que estabiliza o
treinamento**, e não como impulso de desempenho médio. Isso é operacionalmente
relevante: um modelo cujo desempenho depende pouco da inicialização é mais
confiável em produção e mais reprodutível.

> **Nota metodológica importante.** Em uma execução única, a diferença entre A e
> C na validação foi de apenas 0,003 — dentro do ruído de inicialização, o que
> chegou a fazer o protocolo selecionar A. Apenas com três repetições a vantagem
> de C tornou-se consistente. Comparações de arquitetura baseadas em uma única
> execução não sustentam conclusão.

---

## 6.6 Síntese comparativa final

| Abordagem | Representação | Alvo | F1 macro (teste) | ±1 classe |
|---|---|---|---|---|
| LSTM / NARX regressão | estatísticas de janela | contínuo | *R*² ≈ 0 | — |
| LSTM + perdas auxiliares | razões adimensionais | contínuo | *R*² = 0,02 | — |
| Ridge ordinal | estatísticas agregadas | 6 classes | 0,209 | 66,7 % |
| **PINN + MFCC** | **MFCC agregado** | **6 classes** | **0,650** | **99,1 %** |

O ganho de 0,209 para 0,650 (**3,1×**) decorreu, em ordem de importância:

1. **Representação** — substituir descritores estatísticos por espectrais (MFCC),
   conforme previsto pelas Equações (7) e (8);
2. **Delineamento experimental** — fixar o perfil de via dentro de cada grupo
   (via, velocidade), Equação (19);
3. **Volume de dados** — de 144 para 4320 simulações;
4. **Formulação da perda** — termos ordinal e físico, contribuição marginal.

---

## 6.7 Limitações

1. **Ausência de ruído de medição.** A única fonte estocástica é a fase do perfil
   de via. Os resultados são um limite superior otimista frente a um acelerômetro
   real.
2. **Validação exclusivamente numérica.** Não houve ensaio em veículo
   instrumentado.
3. **Degradação em uma única roda**, com rigidez e amortecimento degradando na
   mesma proporção — hipótese que simplifica o desgaste real, no qual o
   amortecedor tipicamente se degrada mais rápido que a mola.
4. **Regime estacionário.** Velocidade constante, sem curvas, frenagem ou
   aceleração.
5. **Anomalia herdada em K_v** (Seção 3.2), presente também no código MATLAB
   original, afetando o acoplamento de rigidez do eixo traseiro.
6. **Requisito de janela longa.** O modelo final precisa de ≈30 s de sinal
   agregado, sendo adequado a diagnóstico periódico e não a detecção instantânea.

---

## 6.8 Continuação

As validações externas — cadeia completa em simulações independentes e resposta a
graus de degradação **fora da grade de treino** (73 %, 81 %…) — estão em
**`14_resultados_finais.md`**, que fecha o capítulo de resultados.
