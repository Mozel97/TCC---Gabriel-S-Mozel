---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/Pipeline_SoAssento.py
  - 02-Scripts/Python/3_modelos/Regressao_Degradacao_Pipeline.py
modelos:
  - 02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/
  - 02-Scripts/Python/modelos_treinados/regressao_mfcc_vcont/
aliases:
  - Ridge
  - Regressão de Ridge
  - Estágio 2
tags:
  - tcc/modelo
---

## Definição

Regressão linear com penalização quadrática dos coeficientes ([[1970 - Hoerl - Ridge Regression|Hoerl e Kennard, 1970]]):

$$\min_{\beta}\ \lVert y - X\beta \rVert^2 + \alpha \lVert \beta \rVert^2$$

$X$ é a matriz dos atributos, $y$ o vetor das saídas de referência, $\beta$ o vetor dos coeficientes e $\alpha$ o parâmetro de regularização ([[Nomenclatura]]). A penalização reduz a variância do estimador quando os atributos são colineares, como os coeficientes cepstrais vizinhos ([[2009 - Hastie - Elements of Statistical Learning|Hastie, Tibshirani e Friedman, 2009]]). A saída é contínua.

## No trabalho

- **Papel.** Estágio 2 da cascata: estima a saúde a partir dos 22 atributos do Estágio 1 (20 cepstrais do assento, $v$ e $v^2$) e da classe de via predita em codificação *one-hot*, 26 atributos no total ([[4.4 Cascata e metricas]]).
- **Referência de dois sensores.** 40 cepstrais (assento e chassi), $v$, $v^2$ e a classe: 46 atributos.
- **Configuração** (`Pipeline_SoAssento.py`). Atributos padronizados com média e desvio do treino; $\alpha = 0{,}01$, escolhido pelo `RidgeCV` entre 20 valores de 0,01 a 1000 por validação cruzada dentro do treino; treinada com a classe real e avaliada com a classe predita, como em operação.
- **Quando é preciso uma classe**, a saída contínua é arredondada para o nível mais próximo da grade.

## Resultados

| Onde | Resultado |
|---|---|
| [[5.5 Sistema final]] | 3,19 p.p. e $R^2$ = 0,949 só com o assento; 2,26 p.p. e 0,973 com o chassi |
| [[5.4 Comparacao entre modelos]], Tabela 5 | 94,91 % de acerto exato, F1 macro 0,949, sobreajuste −0,018 |
| [[5.7 Saude fora da grade]] | 3,00 p.p.; produz 432 valores distintos para 432 registros |
| [[5.3 Efeito da representacao]], Tabela 4 | F1 macro 0,209 sobre descritores estatísticos e 0,904 sobre coeficientes cepstrais |

Por que um modelo linear vence os de maior capacidade: [[6.1 Desempenho da regressao regularizada]].

## Do diário de 15/09 (fora do texto do TCC)

Coeficientes da Ridge do sistema final, com atributos padronizados: `c0_mean` +187,5; `c1_mean` +124,7; $v$ −65,5; classe A e D +61,0 e −60,8; classe B e C +20,3 e −20,5; os dez `c*_std` somam 2,9 em módulo. O Estágio 2 lê sobretudo o nível do assento normalizado pela classe e pela velocidade, cerca de 15,6 p.p. por dB. Ver [[6.2 Alcance do descritor]] e a linha D de [[Sabatina]]. A tabela completa dos 26 coeficientes está no exemplo abaixo.

---

# Exemplo passo a passo

> [!tip] Roteiro
> 1. **Exemplo 1:** uma entrada e cinco pontos, para ver o que a penalidade faz com a reta.
> 2. **Exemplo 2:** duas entradas quase iguais, com a sequência inteira que o trabalho usa: padronizar, montar a matriz, somar $\alpha$, resolver, prever e escolher $\alpha$.
> 3. **No trabalho:** a mesma sequência com 26 atributos e 2 592 simulações, e uma simulação de teste calculada do começo ao fim, com os números do modelo treinado.

## Exemplo 1: uma entrada e cinco pontos

### Dados

| Ponto | $x$ | $y$ |
|---|---|---|
| 1 | 1 | 2 |
| 2 | 2 | 3 |
| 3 | 3 | 5 |
| 4 | 4 | 4 |
| 5 | 5 | 6 |

### O que o Ridge minimiza

Para uma reta $\hat y = b_0 + b\,x$:

$$J(b_0, b) = \underbrace{\sum_{i=1}^{5}\left(y_i - b_0 - b\,x_i\right)^2}_{\text{erro nos pontos}} + \underbrace{\alpha\, b^2}_{\text{penalidade}}$$

A primeira parcela quer a reta perto dos pontos. A segunda cobra um preço por inclinação grande. O intercepto $b_0$ não é penalizado. Com $\alpha = 0$, é a regressão linear comum (mínimos quadrados).

### Passo 1: centrar

Médias: $\bar x = 3$ e $\bar y = 4$.

| Ponto | $x - \bar x$ | $y - \bar y$ | $(x - \bar x)(y - \bar y)$ | $(x - \bar x)^2$ |
|---|---|---|---|---|
| 1 | −2 | −2 | 4 | 4 |
| 2 | −1 | −1 | 1 | 1 |
| 3 | 0 | 1 | 0 | 0 |
| 4 | 1 | 0 | 0 | 1 |
| 5 | 2 | 2 | 4 | 4 |
| **Soma** | | | $S_{xy} = 9$ | $S_{xx} = 10$ |

### Passo 2: a fórmula

Derivando $J$ em relação a $b_0$ e a $b$ e igualando a zero:

$$b = \frac{S_{xy}}{S_{xx} + \alpha} \qquad\qquad b_0 = \bar y - b\,\bar x$$

O $\alpha$ só aparece no denominador: quanto maior, menor a inclinação.

### Passo 3: resultado para quatro valores de $\alpha$

| $\alpha$ | $b$ | $b_0$ | Reta | Erro nos pontos | Penalidade $\alpha b^2$ |
|---|---|---|---|---|---|
| 0 | 9/10 = 0,900 | 1,30 | $\hat y = 1{,}30 + 0{,}900\,x$ | 1,90 | 0 |
| 1 | 9/11 = 0,818 | 1,55 | $\hat y = 1{,}55 + 0{,}818\,x$ | 1,97 | 0,67 |
| 10 | 9/20 = 0,450 | 2,65 | $\hat y = 2{,}65 + 0{,}450\,x$ | 3,93 | 2,03 |
| 100 | 9/110 = 0,082 | 3,75 | $\hat y = 3{,}75 + 0{,}082\,x$ | 8,59 | 0,67 |

Conferência para $\alpha = 1$: $b_0 = 4 - 0{,}818 \times 3 = 1{,}55$. No ponto 1, $\hat y = 1{,}55 + 0{,}818 \times 1 = 2{,}36$.

![[ridge_ex1_retas.png]]

**Leitura.** Todas as retas passam pelo ponto médio (3; 4). Com $\alpha$ crescendo, a reta gira em direção à horizontal $y = 4$: o erro nos pontos aumenta um pouco (de 1,90 para 1,97 com $\alpha = 1$), mas o coeficiente fica menor. O Ridge troca um pouco de viés por menos variância. Com uma entrada só, isso tem pouca vantagem; ela aparece quando as entradas são parecidas entre si, como no exemplo 2.

## Exemplo 2: duas entradas quase iguais

É o caso do trabalho: os coeficientes cepstrais vizinhos, a velocidade e o seu quadrado andam juntos. Aqui, dois "sensores" $x_1$ e $x_2$ medem quase a mesma coisa, e $y$ é uma saúde em %.

### Dados

| Ponto | $x_1$ | $x_2$ | $y$ (saúde, %) |
|---|---|---|---|
| 1 | 1,0 | 1,1 | 54 |
| 2 | 2,0 | 1,9 | 56 |
| 3 | 3,0 | 3,2 | 68 |
| 4 | 4,0 | 3,9 | 84 |
| 5 | 5,0 | 5,1 | 88 |

A correlação entre $x_1$ e $x_2$ é 0,996: os pontos ficam quase sobre a diagonal $x_1 = x_2$.

### Passo 1: padronizar as entradas

$$z = \frac{x - \text{média}}{\text{desvio padrão}}$$

O desvio é o populacional (divide por $n = 5$), como no `StandardScaler` usado no trabalho.

| | $x_1$ | $x_2$ |
|---|---|---|
| Média | 3,00 | 3,04 |
| Desvio padrão | 1,4142 | 1,4193 |

| Ponto | $z_1$ | $z_2$ |
|---|---|---|
| 1 | −1,4142 | −1,3669 |
| 2 | −0,7071 | −0,8032 |
| 3 | 0,0000 | 0,1127 |
| 4 | 0,7071 | 0,6059 |
| 5 | 1,4142 | 1,4514 |

Exemplo: $z_2$ do ponto 1 $= (1{,}1 - 3{,}04)/1{,}4193 = -1{,}3669$. Padronizar põe todas as entradas na mesma escala, e a penalidade passa a tratar todos os coeficientes por igual.

### Passo 2: centrar a saída

$\bar y = 70$, e $y - \bar y = -16,\ -14,\ -2,\ 14,\ 18$.

### Passo 3: montar $Z^\mathsf{T} Z$ e $Z^\mathsf{T}(y - \bar y)$

$$Z^\mathsf{T} Z = \begin{bmatrix} \sum z_1^2 & \sum z_1 z_2 \\ \sum z_1 z_2 & \sum z_2^2 \end{bmatrix} = \begin{bmatrix} 5{,}0000 & 4{,}9821 \\ 4{,}9821 & 5{,}0000 \end{bmatrix}$$

$$Z^\mathsf{T}(y - \bar y) = \begin{bmatrix} \sum z_1 (y - \bar y) \\ \sum z_2 (y - \bar y) \end{bmatrix} = \begin{bmatrix} 67{,}882 \\ 67{,}498 \end{bmatrix}$$

Conta da primeira linha: $(-1{,}4142)(-16) + (-0{,}7071)(-14) + 0 \cdot (-2) + 0{,}7071 \cdot 14 + 1{,}4142 \cdot 18 = 22{,}63 + 9{,}90 + 0 + 9{,}90 + 25{,}46 = 67{,}88$.

A diagonal vale $n = 5$ porque as entradas estão padronizadas. Fora da diagonal fica $5 \times 0{,}996 = 4{,}982$, quase igual à diagonal: a matriz está perto de não ter inversa.

### Passo 4: somar $\alpha$ na diagonal

$$A = Z^\mathsf{T} Z + \alpha I \qquad\qquad A^{-1} = \frac{1}{\det A}\begin{bmatrix} a_{22} & -a_{12} \\ -a_{12} & a_{11} \end{bmatrix}$$

| $\alpha$ | $A$ | $\det A$ | $A^{-1}$ |
|---|---|---|---|
| 0 | $\begin{bmatrix} 5 & 4{,}9821 \\ 4{,}9821 & 5 \end{bmatrix}$ | 0,179 | $\begin{bmatrix} 27{,}978 & -27{,}878 \\ -27{,}878 & 27{,}978 \end{bmatrix}$ |
| 1 | $\begin{bmatrix} 6 & 4{,}9821 \\ 4{,}9821 & 6 \end{bmatrix}$ | 11,18 | $\begin{bmatrix} 0{,}5367 & -0{,}4457 \\ -0{,}4457 & 0{,}5367 \end{bmatrix}$ |

Sem penalidade, o determinante é 0,179 e a inversa tem números da ordem de 28. Somar 1 na diagonal multiplica o determinante por mais de 60 e deixa a inversa comportada.

### Passo 5: resolver $\beta = A^{-1}\, Z^\mathsf{T}(y - \bar y)$

Com $\alpha = 1$:

$$\beta_1 = 0{,}5367 \times 67{,}882 - 0{,}4457 \times 67{,}498 \approx 36{,}43 - 30{,}08 = 6{,}35$$
$$\beta_2 = -0{,}4457 \times 67{,}882 + 0{,}5367 \times 67{,}498 \approx -30{,}25 + 36{,}23 = 5{,}98$$

Com $\alpha = 0$ (mínimos quadrados):

$$\beta_1 \approx 27{,}978 \times 67{,}882 - 27{,}878 \times 67{,}498 \approx 1899{,}2 - 1881{,}7 = 17{,}5$$
$$\beta_2 \approx -27{,}878 \times 67{,}882 + 27{,}978 \times 67{,}498 \approx -1892{,}4 + 1888{,}4 = -4{,}0$$

O valor exato de $\beta_2$ é −3,94. Sem penalidade, cada coeficiente é a diferença entre dois números grandes, e o arredondamento já muda o resultado. É o sintoma da colinearidade.

### Passo 6: intercepto

Como $z_1$ e $z_2$ têm média zero, o intercepto é a própria média da saída: $\beta_0 = \bar y = 70$.

$$\hat y = 70 + \beta_1 z_1 + \beta_2 z_2$$

### Passo 7: previsões nos pontos

| Ponto | $y$ | $\hat y$ com $\alpha = 0$ | $\hat y$ com $\alpha = 1$ |
|---|---|---|---|
| 1 | 54 | 50,63 | 52,85 |
| 2 | 56 | 60,79 | 60,71 |
| 3 | 68 | 69,56 | 70,67 |
| 4 | 84 | 79,99 | 78,11 |
| 5 | 88 | 89,03 | 87,66 |

Conta do ponto 1 com $\alpha = 1$: $70 + 6{,}35 \times (-1{,}4142) + 5{,}98 \times (-1{,}3669) = 70 - 8{,}98 - 8{,}17 = 52{,}85$.

Nos pontos de treino, as duas versões erram parecido. A diferença está nos coeficientes:

![[ridge_ex2_planos_3d.png]]

**Leitura do gráfico.** Os cinco pontos ficam quase sobre a diagonal $x_1 = x_2$, e o plano pode girar em torno dessa diagonal quase sem mudar o erro. Sem penalidade, o plano escolhe uma inclinação lateral forte ($\beta_1 = 17{,}50$ e $\beta_2 = -3{,}94$, com sinais opostos). Com Ridge, a penalidade escolhe o plano com os menores coeficientes: sobe ao longo da diagonal e quase não inclina para os lados ($\beta_1 = 6{,}35$ e $\beta_2 = 5{,}98$, o efeito dividido entre os dois sensores).

### Passo 8: por que isso importa

Mude um único valor: a saúde do ponto 3 passa de 68 para 71.

| | $\beta_1$ | $\beta_2$ |
|---|---|---|
| $\alpha = 0$, dados originais | 17,50 | −3,94 |
| $\alpha = 0$, ponto 3 com 71 | 8,08 | 5,52 |
| $\alpha = 1$, dados originais | 6,35 | 5,98 |
| $\alpha = 1$, ponto 3 com 71 | 6,20 | 6,16 |

Sem penalidade, três pontos de saúde em uma medida trocam o sinal de $\beta_2$ e cortam $\beta_1$ pela metade. Com Ridge, os coeficientes quase não se movem. Em dados com ruído, como os de vias com perfis diferentes, essa estabilidade é o que faz o modelo funcionar em perfis que não viu.

![[ridge_ex2_caminho_alfa.png]]

O gráfico mostra os coeficientes para cada $\alpha$. Com $\alpha$ muito pequeno, eles se separam (um sobe, o outro vira negativo). Por volta de $\alpha = 1$, dividem o efeito. Com $\alpha$ muito grande, os dois vão a zero e o modelo prevê só a média.

### Passo 9: escolher $\alpha$ por validação cruzada

O $\alpha$ não é escolhido olhando o erro nos pontos de treino, que sempre prefere $\alpha = 0$. A validação cruzada deixando um de fora (LOO) faz assim, para cada $\alpha$:

1. tira o ponto 1, padroniza e ajusta com os outros quatro, prevê o ponto 1 e guarda o erro;
2. repete tirando o ponto 2, depois o 3, o 4 e o 5;
3. calcula o erro quadrático médio dos cinco erros.

| $\alpha$ | Erros dos 5 pontos deixados de fora | Erro quadrático médio |
|---|---|---|
| 0 | 9,62; −11,19; −3,50; 9,38; −2,95 | 65,35 |
| 0,01 | 8,79; −8,41; −3,48; 8,25; −3,12 | 47,56 |
| 0,1 | 7,12; −6,16; −3,45; 7,46; −3,21 | 33,31 |
| 0,5 | 5,48; −6,30; −3,40; 7,79; −2,11 | 29,26 |
| **1** | **4,01; −6,87; −3,35; 8,31; −0,76** | **28,81** |
| 2 | 1,58; −7,91; −3,27; 9,22; 1,57 | 32,64 |
| 5 | −3,42; −10,11; −3,09; 11,13; 6,41 | 57,68 |
| 10 | −8,04; −12,16; −2,93; 12,90; 10,88 | 101,18 |

![[ridge_ex2_validacao_alfa.png]]

O menor erro em pontos não vistos fica em $\alpha = 1$, com 56 % menos erro que sem penalidade. Com $\alpha$ grande demais, o modelo se aproxima da média e volta a errar.

### Passo 10: prever uma medida nova

**Sensores que concordam**, $x = (3{,}5;\ 3{,}6)$:

- padronizar com a média e o desvio do treino: $z_1 = (3{,}5 - 3{,}00)/1{,}4142 = 0{,}3536$ e $z_2 = (3{,}6 - 3{,}04)/1{,}4193 = 0{,}3946$;
- somar: $\hat y = 70 + 6{,}35 \times 0{,}3536 + 5{,}98 \times 0{,}3946 = 70 + 2{,}25 + 2{,}36 = 74{,}60\ \%$.

Sem penalidade daria 74,63 %: quando a medida segue o padrão do treino, as duas versões concordam.

**Sensores que discordam**, $x = (4{,}0;\ 3{,}0)$, uma combinação que o treino não tem:

- $z_1 = 0{,}7071$ e $z_2 = (3{,}0 - 3{,}04)/1{,}4193 = -0{,}0282$;
- Ridge: $70 + 6{,}35 \times 0{,}7071 + 5{,}98 \times (-0{,}0282) = 70 + 4{,}49 - 0{,}17 = 74{,}32\ \%$;
- sem penalidade: $70 + 17{,}50 \times 0{,}7071 + (-3{,}94) \times (-0{,}0282) = 70 + 12{,}38 + 0{,}11 = 82{,}49\ \%$.

Os oito pontos de diferença vêm só da direção que os dados de treino não determinam. O Ridge não aposta nessa direção.

## Como foi feito no trabalho

### A mesma sequência, em escala maior

| Passo | Exemplo 2 | Estágio 2 do sistema final |
|---|---|---|
| Dados de treino | 5 pontos | 2 592 simulações: as 18 sementes de treino da [[Campanha C vcont]] × 144 |
| Entradas | $x_1$, $x_2$ | 26: média e desvio de $c_0$ a $c_9$ do assento (20), $v$, $v^2$ e a classe de via em *one-hot* (4) |
| Saída | saúde de 54 a 88 % | saúde de 50 a 100 %, em seis níveis |
| Padronização | média e desvio dos 5 pontos | média e desvio das 2 592 simulações de treino, aplicados também à validação e ao teste |
| Matriz | $Z^\mathsf{T} Z$ de 2 × 2 | $Z^\mathsf{T} Z$ de 26 × 26 |
| Escolha de $\alpha$ | LOO entre 8 valores: $\alpha = 1$ | `RidgeCV`, LOO dentro do treino, entre 20 valores de 0,01 a 1000: $\alpha = 0{,}01$ |
| Intercepto | $\bar y = 70$ | $\bar y = 75{,}00$, a saúde média do treino |
| Previsão | $70 + \beta_1 z_1 + \beta_2 z_2$ | $75 + \sum_{j=1}^{26} \beta_j z_j$ |

Conferência feita para esta nota: a fórmula $\beta = (Z^\mathsf{T} Z + \alpha I)^{-1} Z^\mathsf{T}(y - \bar y)$, aplicada às 2 592 simulações de treino, reproduz os 26 coeficientes do modelo salvo com diferença máxima de $5 \times 10^{-9}$, e o modelo dá 3,19 p.p. no teste.

![[ridge_tcc_dados_3d.png]]

**Leitura do gráfico.** Cada cor é uma classe de via, e as classes se separam ao longo de $c_0$, o nível de energia. Dentro de uma classe, os pontos se empilham em seis "andares", os seis níveis de saúde, e mudam pouco de lugar de um andar para o outro: a saúde move os atributos bem menos que a via e a velocidade. Por isso os coeficientes saem grandes e se compensam, e a Ridge precisa dos 26 atributos juntos para separar o efeito da saúde.

### Por que um $\alpha$ tão pequeno ainda é necessário

No exemplo, $\alpha = 1$ é 20 % da diagonal ($n = 5$). No trabalho, $\alpha = 0{,}01$ diante de uma diagonal de 2 592: com tantas simulações, os dados determinam bem quase todos os coeficientes. Mesmo assim, sem $\alpha$ a conta não fecha:

- **As quatro colunas da classe de via somam sempre 1.** Depois de padronizadas, a soma delas é zero em toda simulação. As 26 colunas têm só 25 direções independentes (posto 25), e $Z^\mathsf{T} Z$ não tem inversa: o número de condição é da ordem de $8 \times 10^{15}$.
- **Com $\alpha = 0{,}01$ na diagonal,** o número de condição cai para cerca de $2{,}3 \times 10^{6}$, e a solução existe e é única.
- **A Ridge divide o efeito da classe** de modo que os quatro coeficientes somem zero: $61{,}006 + 20{,}276 - 20{,}473 - 60{,}808 \approx 0$. É o mesmo comportamento do exemplo 2, em que o efeito foi dividido entre dois sensores parecidos.

### Os 26 coeficientes

![[ridge_tcc_coeficientes.png]]

Unidade: pontos percentuais de saúde por desvio padrão do atributo. Os maiores são os das médias de $c_0$ e $c_1$, da velocidade e da classe; os dez desvios padrão quase não pesam.

### Uma simulação de teste do começo ao fim

**A simulação.** Teste, semente 3500 (`sim_id` 250094): via C, 100,33 km/h, saúde real de 70 %. Nenhuma simulação dessa semente entrou no treino.

**Passo A: do sinal aos atributos.** O assento é simulado por 30 s a 1 kHz e dividido em 11 quadros de 5 s. Em cada quadro saem os 10 coeficientes cepstrais ([[3.5 MFCC]]), e a média e o desvio de cada um ao longo dos quadros dão os 20 atributos. Esta campanha guarda só os atributos (`dados/mfcc_vcont/mfcc_seed3500.csv`), não o sinal bruto.

**Passo B: Estágio 1, classe de via.** A [[Regressao Logistica|regressão logística]] recebe os 22 atributos padronizados e dá uma pontuação por classe, convertida em probabilidade pela função *softmax*:

| Classe | Pontuação | Probabilidade |
|---|---|---|
| A | −6,79 | 0,002 % |
| B | 1,21 | 6,3 % |
| C | 3,78 | **82,3 %** |
| D | 1,80 | 11,4 % |

Conta da classe C: $e^{3{,}78} / (e^{-6{,}79} + e^{1{,}21} + e^{3{,}78} + e^{1{,}80}) = 43{,}9 / 53{,}3 = 0{,}823$. A classe predita é C, a correta.

**Passo C: montar os 26 atributos.** Os 20 cepstrais, $v = 100{,}33$, $v^2 = 10\,065{,}3$ e a classe C em *one-hot*: (A, B, C, D) = (0, 0, 1, 0).

**Passo D: padronizar.** Para cada atributo, $z = (x - \text{média do treino}) / \text{desvio do treino}$. Exemplo: média de $c_0$, $z = (41{,}7567 - 29{,}9572)/13{,}5822 = 0{,}869$. Para a classe C, $z = (1 - 0{,}25)/0{,}4330 = 1{,}732$; para as outras classes, $z = (0 - 0{,}25)/0{,}4330 = -0{,}577$.

**Passo E: multiplicar pelos coeficientes e somar.** Cada linha contribui com $\beta_j z_j$ pontos percentuais. A tabela está ordenada pelo tamanho da contribuição.

| # | Atributo | Valor $x$ | Média do treino | Desvio do treino | $z$ | $\beta$ | Contribuição $\beta z$ (p.p.) |
|---|---|---|---|---|---|---|---|
| 1 | $c_0$ média | 41,7567 | 29,9572 | 13,5822 | 0,869 | 187,451 | 162,85 |
| 2 | $c_1$ média | 19,6093 | 27,7217 | 11,3161 | −0,717 | 124,707 | −89,40 |
| 3 | $v$ (km/h) | 100,3261 | 67,2437 | 27,7147 | 1,194 | −65,532 | −78,22 |
| 4 | $v^2$ | 10 065,3 | 5 289,8 | 3 877,7 | 1,232 | 31,946 | 39,34 |
| 5 | classe C | 1,0000 | 0,2500 | 0,4330 | 1,732 | −20,473 | −35,46 |
| 6 | classe A | 0,0000 | 0,2500 | 0,4330 | −0,577 | 61,006 | −35,22 |
| 7 | classe D | 0,0000 | 0,2500 | 0,4330 | −0,577 | −60,808 | 35,11 |
| 8 | $c_3$ média | 2,4865 | 4,5354 | 4,5174 | −0,454 | −27,362 | 12,41 |
| 9 | classe B | 0,0000 | 0,2500 | 0,4330 | −0,577 | 20,276 | −11,71 |
| 10 | $c_4$ média | 5,2016 | 2,6197 | 4,8992 | 0,527 | −19,988 | −10,53 |
| 11 | $c_7$ média | −1,5232 | 0,0592 | 2,5819 | −0,613 | −9,205 | 5,64 |
| 12 | $c_6$ média | −1,6866 | −1,8804 | 2,4311 | 0,080 | −12,335 | −0,98 |
| 13 | $c_8$ média | 0,2844 | −0,6248 | 2,1621 | 0,421 | −2,168 | −0,91 |
| 14 | $c_1$ desvio | 0,3306 | 0,8806 | 0,6485 | −0,848 | 0,996 | −0,84 |
| 15 | $c_5$ média | 3,3833 | 3,5497 | 3,3538 | −0,050 | −12,852 | 0,64 |
| 16 | $c_2$ média | −9,4064 | −15,1388 | 6,9215 | 0,828 | −0,666 | −0,55 |
| 17 | $c_4$ desvio | 0,4123 | 0,6042 | 0,2643 | −0,726 | 0,363 | −0,26 |
| 18 | $c_8$ desvio | 0,2377 | 0,4727 | 0,1761 | −1,334 | −0,124 | 0,17 |
| 19 | $c_6$ desvio | 0,4369 | 0,5115 | 0,1979 | −0,377 | 0,405 | −0,15 |
| 20 | $c_3$ desvio | 0,2951 | 0,6657 | 0,3170 | −1,169 | −0,105 | 0,12 |
| 21 | $c_0$ desvio | 0,4816 | 0,7426 | 0,5244 | −0,498 | 0,205 | −0,10 |
| 22 | $c_9$ média | 0,5549 | −0,1001 | 1,7975 | 0,364 | 0,198 | 0,07 |
| 23 | $c_2$ desvio | 0,3860 | 0,7617 | 0,4334 | −0,867 | 0,029 | −0,02 |
| 24 | $c_7$ desvio | 0,3153 | 0,4826 | 0,1680 | −0,996 | 0,015 | −0,02 |
| 25 | $c_5$ desvio | 0,5507 | 0,5383 | 0,2264 | 0,055 | 0,265 | 0,01 |
| 26 | $c_9$ desvio | 0,4563 | 0,4610 | 0,1686 | −0,028 | 0,438 | −0,01 |
| | **Soma** | | | | | | **−8,05** |

**Passo F: resultado.**

$$\hat s = 75{,}00 + (-8{,}05) = 66{,}95\ \%$$

A saúde real é 70 %: erro de 3,05 p.p., perto do erro médio do teste (3,19 p.p.). Discretizada em faixas de 10 p.p., a estimativa cai na faixa de 70 %, a correta.

![[ridge_tcc_contribuicoes.png]]

### O que a conta mostra

- **Parcelas grandes que se cancelam.** A média de $c_0$ soma +162,85 e a de $c_1$ tira 89,40; a velocidade tira 78,22 e o seu quadrado devolve 39,34; as quatro classes somam −47,28. Cada par mede quase a mesma coisa, como $x_1$ e $x_2$ no exemplo 2, e o resultado sai da diferença.
- **O modelo lê nível normalizado pela via e pela velocidade.** $c_0$ é o nível de energia do sinal. A via C e a velocidade alta aumentam esse nível sem mudar a suspensão, e as parcelas da classe e de $v$ descontam isso. É a origem da sensibilidade de cerca de 16 p.p./dB descrita em [[6.2 Alcance do descritor]].
- **Os desvios quase não pesam.** Os dez desvios padrão somam −1,11 p.p. nesta simulação. Quase toda a informação está nas médias.
- **A classe entra por inteiro.** Se o Estágio 1 tivesse escolhido a via D, as quatro parcelas da classe somariam −140,43 em vez de −47,28, e a estimativa cairia cerca de 93 pontos. É o que acontece nas duas condições a 20 km/h de [[6.4 Cadeia completa]], em que o erro passa de 90 p.p.

### Para refazer a conta

O trecho abaixo só lê arquivos do repositório. Roda da raiz, com o `.venv` do projeto, e imprime 66,95.

```python
import joblib, numpy as np, pandas as pd
M = "02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/"
sc1, clf = joblib.load(M + "estagio1_scaler.pkl"), joblib.load(M + "estagio1_pista.pkl")
sc2, reg = joblib.load(M + "estagio2_scaler.pkl"), joblib.load(M + "estagio2_degradacao.pkl")
ohe = joblib.load(M + "onehot_pista.pkl")
d = pd.read_csv("02-Scripts/Python/dados/mfcc_vcont/mfcc_seed3500.csv")
s = d[d.sim_id == 250094]                                      # via C, 100,33 km/h, saúde 70 %
cols = [c for c in d.columns if c.startswith("mfcc_") and "assento" in c]
x1 = np.hstack([s[cols].values, s[["vel_kmh"]].values, s[["vel_kmh"]].values ** 2])
classe = clf.predict(sc1.transform(x1))                        # Estágio 1: classe 3 (via C)
x2 = np.hstack([x1, ohe.transform(classe.reshape(-1, 1))])     # os 26 atributos
z = sc2.transform(x2)[0]                                       # padronização
print(reg.intercept_ + z @ reg.coef_)                          # 75 + soma de beta*z = 66,95
```

## Ligações

- Estágio anterior: [[Regressao Logistica]]
- Onde a cascata é descrita: [[4.4 Cascata e metricas]]; resultado em [[5.5 Sistema final]]
- Implementação: [[2011 - Pedregosa - Scikit-learn|scikit-learn]] (`RidgeCV`, `StandardScaler`)
