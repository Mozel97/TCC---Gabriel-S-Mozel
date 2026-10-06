---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/Pipeline_SoAssento.py
  - 02-Scripts/Python/3_modelos/Comparacao_Modelos.py
modelos:
  - 02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/estagio1_pista.pkl
  - 02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/estagio1_scaler.pkl
aliases:
  - Regressão logística
  - Regressão logística multinomial
  - Estágio 1
tags:
  - tcc/modelo
---

## Definição

Apesar do nome, a regressão logística é um classificador: dá a probabilidade de cada classe e escolhe a mais provável.

**Duas classes.** Uma combinação linear das entradas vira probabilidade pela função logística (sigmoide):

$$p = \sigma(b_0 + b_1 x_1 + \dots + b_n x_n), \qquad \sigma(t) = \frac{1}{1 + e^{-t}}$$

$\sigma$ leva qualquer número para o intervalo de 0 a 1 e vale 0,5 quando $t = 0$. O que é linear nas entradas é o logaritmo da razão de chances, $\ln\frac{p}{1-p} = b_0 + b_1 x_1 + \dots$

**Várias classes (multinomial).** Cada classe $k$ ganha uma pontuação linear, e a função *softmax* converte as pontuações em probabilidades que somam 1:

$$s_k = b_k + \sum_{j} w_{kj}\, x_j \qquad\qquad p_k = \frac{e^{s_k}}{\sum_{m} e^{s_m}}$$

**Treinamento.** Não há fórmula fechada, como na [[Regressao de Ridge]]. Os coeficientes saem de uma busca iterativa que minimiza a entropia cruzada (o erro de probabilidade) com uma penalidade quadrática, na forma usada pelo scikit-learn:

$$J = C \sum_{i} \left(-\ln p_{i,\,y_i}\right) + \tfrac{1}{2} \sum_{k,j} w_{kj}^2$$

$p_{i,y_i}$ é a probabilidade que o modelo dá à classe verdadeira do exemplo $i$. A penalidade tem o mesmo papel do $\alpha$ da Ridge, com a escala invertida: $C$ grande quer dizer penalidade pequena. Os interceptos $b_k$ não são penalizados.

## No trabalho

- **Papel.** Estágio 1 da cascata: identifica a classe de via (A a D) a partir dos 20 atributos cepstrais do assento, da velocidade e do seu quadrado, 22 atributos ([[4.4 Cascata e metricas]]).
- **Configuração** (`Pipeline_SoAssento.py`). Atributos padronizados com média e desvio do treino; `LogisticRegression(C=1.0, max_iter=5000)` do scikit-learn, o valor padrão de $C$, sem busca; o otimizador lbfgs convergiu em 77 iterações.
- **Por que funciona.** Cada classe tem o quádruplo da densidade espectral da anterior ([[3.2 Perfil de via ISO 8608]]). Um degrau de classe desloca o $c_0$ de um valor proporcional a $\log 4$, e a velocidade entra para descontar a mudança de nível que ela própria causa. O exemplo 2 abaixo mostra esse mecanismo em miniatura.
- **Como classificador da saúde**, nas comparações, foi a formulação de pior acerto exato.

## Resultados

| Onde | Resultado |
|---|---|
| [[5.2 Estagio 1 - classe de via]], Tabela 3 | 100 % no teste de 864 simulações; 99,91 ± 0,15 % na validação cruzada agrupada |
| [[5.4 Comparacao entre modelos]], Tabela 5, saúde | 62,62 % de acerto exato, F1 macro 0,616, erro 4,14 p.p., sobreajuste 0,043 |
| [[5.8 Robustez e delineamento]] | no modelo de grade fixa, entre 25 e 35 km/h, erra a classe em todos os registros |
| [[6.4 Cadeia completa]] | erra a classe em duas condições a 20 km/h, origem de quase todo o erro da cadeia completa |

---

# Exemplo passo a passo

> [!tip] Roteiro
> 1. **Exemplo 1:** duas classes e uma entrada, com a busca dos coeficientes feita à mão, iteração por iteração. Mostra também o que a penalidade faz e o que acontece quando as classes se separam perfeitamente.
> 2. **Exemplo 2:** três vias, duas entradas (velocidade e energia do sinal). É o Estágio 1 em miniatura: mostra por que a velocidade precisa entrar.
> 3. **No trabalho:** o Estágio 1 do sistema final, com 22 atributos e 4 classes, e a mesma simulação de teste da nota da Ridge calculada do começo ao fim.

## Exemplo 1: duas classes, uma entrada, oito pontos

Classificar a via em lisa (0) ou áspera (1) a partir de um nível de vibração $x$.

| Ponto | $x$ | $y$ (0 = lisa, 1 = áspera) |
|---|---|---|
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 3 | 0 |
| 4 | 4 | 0 |
| 5 | 5 | 1 |
| 6 | 6 | 0 |
| 7 | 7 | 1 |
| 8 | 8 | 1 |

Os pontos 5 e 6 se cruzam: nenhuma fronteira separa as classes sem erro.

### Passo 1: padronizar

Média 4,5 e desvio 2,2913: $z = (x - 4{,}5)/2{,}2913$. Os valores de $z$ estão na tabela do passo 4.

### Passo 2: o modelo

$$p = \sigma(b_0 + b_1 z)$$

Começa com $b_0 = b_1 = 0$: todo ponto recebe $p = 0{,}5$, um modelo que não sabe nada.

### Passo 3: o erro

A entropia cruzada soma, ponto a ponto, $-\ln$ da probabilidade dada à classe certa: $-\ln p$ se $y = 1$ e $-\ln(1-p)$ se $y = 0$. Com $p = 0{,}5$ em todos os pontos:

$$J_0 = 8 \times (-\ln 0{,}5) = 8 \times 0{,}693 = 5{,}545$$

Uma probabilidade alta na classe certa custa pouco ($-\ln 0{,}99 = 0{,}01$); uma probabilidade alta na classe errada custa muito ($-\ln 0{,}01 = 4{,}6$).

### Passo 4: o gradiente

As derivadas da entropia cruzada têm forma simples:

$$\frac{\partial J}{\partial b_0} = \sum_i (p_i - y_i) \qquad\qquad \frac{\partial J}{\partial b_1} = \sum_i (p_i - y_i)\, z_i$$

Na primeira iteração:

| Ponto | $x$ | $y$ | $z$ | $p$ | $p - y$ | $(p - y)\,z$ |
|---|---|---|---|---|---|---|
| 1 | 1 | 0 | −1,5275 | 0,5 | 0,5 | −0,7638 |
| 2 | 2 | 0 | −1,0911 | 0,5 | 0,5 | −0,5455 |
| 3 | 3 | 0 | −0,6547 | 0,5 | 0,5 | −0,3273 |
| 4 | 4 | 0 | −0,2182 | 0,5 | 0,5 | −0,1091 |
| 5 | 5 | 1 | 0,2182 | 0,5 | −0,5 | −0,1091 |
| 6 | 6 | 0 | 0,6547 | 0,5 | 0,5 | 0,3273 |
| 7 | 7 | 1 | 1,0911 | 0,5 | −0,5 | −0,5455 |
| 8 | 8 | 1 | 1,5275 | 0,5 | −0,5 | −0,7638 |
| **Soma** | | | | | **1,0** | **−2,8368** |

$p - y$ é o quanto o modelo errou em cada ponto. A soma positiva em $b_0$ diz que o modelo está dando probabilidade demais para "áspera" (há mais zeros que uns). A soma negativa em $b_1$ diz que a inclinação deve crescer.

### Passo 5: atualizar

Anda-se contra o gradiente, com passo $\eta = 0{,}25$:

$$b_0 \leftarrow 0 - 0{,}25 \times 1{,}0 = -0{,}25 \qquad\qquad b_1 \leftarrow 0 - 0{,}25 \times (-2{,}8368) = 0{,}709$$

### Passo 6: repetir até parar de mudar

| Iteração | $b_0$ | $b_1$ | Entropia cruzada |
|---|---|---|---|
| 0 | 0 | 0 | 5,545 |
| 1 | −0,250 | 0,709 | 3,824 |
| 2 | −0,389 | 1,092 | 3,279 |
| 3 | −0,488 | 1,343 | 3,025 |
| 5 | −0,633 | 1,674 | 2,788 |
| 10 | −0,854 | 2,117 | 2,597 |
| 20 | −1,066 | 2,506 | 2,517 |
| 50 | −1,243 | 2,823 | 2,495 |
| 100 | −1,279 | 2,888 | 2,495 |
| 200 | −1,282 | 2,892 | 2,495 |

O scikit-learn, sem penalidade, chega aos mesmos $b_0 = -1{,}282$ e $b_1 = 2{,}892$. O lbfgs usado no trabalho faz a mesma descida, só que escolhe a direção e o tamanho do passo de forma mais esperta.

![[logistica_ex1_convergencia.png]]

O lado esquerdo é esta tabela em gráfico. O lado direito é o passo 9.

### Passo 7: o resultado

| Ponto | $x$ | $y$ | $p$ (áspera) | Classe prevista ($p \ge 0{,}5$) |
|---|---|---|---|---|
| 1 | 1 | 0 | 0,003 | 0 |
| 2 | 2 | 0 | 0,012 | 0 |
| 3 | 3 | 0 | 0,040 | 0 |
| 4 | 4 | 0 | 0,129 | 0 |
| 5 | 5 | 1 | 0,343 | 0 (erro) |
| 6 | 6 | 0 | 0,648 | 1 (erro) |
| 7 | 7 | 1 | 0,867 | 1 |
| 8 | 8 | 1 | 0,958 | 1 |

**Fronteira.** $p = 0{,}5$ quando $b_0 + b_1 z = 0$, isto é, $z = 1{,}282/2{,}892 = 0{,}443$, ou $x = 4{,}5 + 0{,}443 \times 2{,}2913 = 5{,}52$. Os dois erros são justamente os pontos que se cruzam.

### Passo 8: a penalidade

Com a penalidade, a função passa a ser $J = C \cdot \text{entropia cruzada} + \tfrac12 b_1^2$:

| Ajuste | $b_0$ | $b_1$ | Fronteira em $x$ | Probabilidades |
|---|---|---|---|---|
| sem penalidade | −1,282 | 2,892 | 5,52 | de 0,003 a 0,958 |
| $C = 1$ | −0,651 | 1,088 | 5,87 | de 0,090 a 0,733 |
| $C = 0{,}1$ | −0,518 | 0,239 | 9,46 | de 0,29 a 0,46, quase planas |

![[logistica_ex1_sigmoide.png]]

A penalidade achata a curva: as probabilidades ficam mais moderadas. Com $C = 0{,}1$, a curva fica tão plana que a fronteira sai da faixa dos dados e tudo vira "lisa": penalidade demais.

### Passo 9: classes que se separam perfeitamente

Troque o ponto 6 para $y = 1$: agora $y = 0, 0, 0, 0, 1, 1, 1, 1$, e a fronteira entre 4 e 5 acerta tudo.

| Iterações, sem penalidade | $b_1$ | Entropia cruzada |
|---|---|---|
| 10 | 3,00 | 1,194 |
| 100 | 6,82 | 0,432 |
| 1 000 | 14,72 | 0,079 |
| 10 000 | 25,06 | 0,008 |
| com $C = 1$ (para) | 1,34 | |

Sem penalidade, sempre dá para diminuir o erro deixando a curva mais íngreme: $b_1$ cresce sem fim e a curva vira um degrau (lado direito da figura do passo 6). A penalidade faz a busca parar num valor finito. **É o caso do Estágio 1:** as 2 592 simulações de treino podem ser separadas por fronteiras lineares (com $C$ de 10 para cima, o acerto no treino chega a 100 %), e é o $C = 1$ que mantém os coeficientes finitos.

## Exemplo 2: três vias, duas entradas (o Estágio 1 em miniatura)

Três vias (A lisa, B média, C áspera), medidas a quatro velocidades. A energia do sinal cresce com a rugosidade da via, mas também com a velocidade.

| Ponto | $x_1$: velocidade (km/h) | $x_2$: energia | Via |
|---|---|---|---|
| 1 | 20 | 1,7 | A |
| 2 | 50 | 3,1 | A |
| 3 | 80 | 4,2 | A |
| 4 | 110 | 5,2 | A |
| 5 | 20 | 3,9 | B |
| 6 | 50 | 4,8 | B |
| 7 | 80 | 6,3 | B |
| 8 | 110 | 7,3 | B |
| 9 | 20 | 6,1 | C |
| 10 | 50 | 7,2 | C |
| 11 | 80 | 8,0 | C |
| 12 | 110 | 9,5 | C |

### Passo 1: só a energia não basta

Um modelo treinado só com a energia acerta 8 dos 12 pontos (66,7 %). Erra a via A a 110 km/h (energia 5,2, lida como B), a via B a 20 km/h (3,9, lida como A), a via B a 110 km/h (lida como C) e a via C a 20 km/h (lida como B). Uma via lisa em alta velocidade vibra tanto quanto uma via média em baixa velocidade.

![[logistica_ex2_regioes.png]]

À direita, só a energia: as faixas das três vias se sobrepõem. À esquerda, com a velocidade: cada via vira uma faixa inclinada, e as fronteiras do modelo (as cores de fundo) seguem essa inclinação.

### Passo 2: padronizar

| | Velocidade | Energia |
|---|---|---|
| Média | 65 km/h | 5,608 |
| Desvio padrão | 33,541 | 2,1266 |

### Passo 3: treinar

Uma pontuação por via, $s_k = b_k + w_{k1} z_1 + w_{k2} z_2$, com $C = 10$. Com só 12 pontos, $C = 1$ pesaria demais; a força da penalidade depende do número de pontos, e com as 2 592 simulações do trabalho $C = 1$ é uma penalidade leve.

| Via | $b_k$ | $w_{k1}$ (velocidade) | $w_{k2}$ (energia) |
|---|---|---|---|
| A | −0,619 | 2,084 | −3,800 |
| B | 1,189 | −0,033 | 0,014 |
| C | −0,569 | −2,051 | 3,786 |
| **Soma** | 0,000 | 0,000 | 0,000 |

- **A** ganha pontos com velocidade alta e perde com energia alta; **C**, o contrário. **B** quase não depende das entradas: vence no meio, pelo intercepto, quando A e C pontuam pouco.
- Cada coluna soma zero. Somar o mesmo número a todas as pontuações não muda o *softmax*, e a penalidade escolhe a versão equilibrada.
- **O que o modelo aprendeu.** Em unidades originais, $s_A$ depende de $0{,}062\,v - 1{,}787\,e$, isto é, de $-1{,}787\,(e - 0{,}035\,v)$: o modelo compara a energia **descontada da velocidade**. Os dados foram construídos com a energia subindo 0,04 por km/h, e o modelo achou 0,035 sozinho.

### Passo 4: probabilidades nos pontos de treino

| Ponto | Via | $p_A$ | $p_B$ | $p_C$ |
|---|---|---|---|---|
| 1 | A | 0,914 | 0,086 | 0,000 |
| 2 | A | 0,851 | 0,149 | 0,001 |
| 3 | A | 0,840 | 0,159 | 0,001 |
| 4 | A | 0,853 | 0,146 | 0,001 |
| 5 | B | 0,154 | 0,752 | 0,094 |
| 6 | B | 0,198 | 0,729 | 0,074 |
| 7 | B | 0,090 | 0,735 | 0,175 |
| 8 | B | 0,099 | 0,732 | 0,169 |
| 9 | C | 0,001 | 0,139 | 0,860 |
| 10 | C | 0,000 | 0,123 | 0,877 |
| 11 | C | 0,001 | 0,170 | 0,829 |
| 12 | C | 0,000 | 0,080 | 0,919 |

Os 12 pontos são classificados corretamente. As probabilidades nunca chegam a 1: é o efeito da penalidade.

### Passo 5: classificar uma medida nova

**Medida 1: 70 km/h, energia 5,8.**

1. Padronizar: $z_1 = (70 - 65)/33{,}541 = 0{,}149$ e $z_2 = (5{,}8 - 5{,}608)/2{,}1266 = 0{,}090$.
2. Pontuações:
   - $s_A = -0{,}619 + 2{,}084 \times 0{,}149 - 3{,}800 \times 0{,}090 = -0{,}651$
   - $s_B = 1{,}189 - 0{,}033 \times 0{,}149 + 0{,}014 \times 0{,}090 = 1{,}185$
   - $s_C = -0{,}569 - 2{,}051 \times 0{,}149 + 3{,}786 \times 0{,}090 = -0{,}534$
3. Exponenciais: $e^{-0{,}651} = 0{,}521$; $e^{1{,}185} = 3{,}271$; $e^{-0{,}534} = 0{,}586$. Soma: 4,379.
4. *Softmax*: $p_A = 0{,}521/4{,}379 = 11{,}9\ \%$; $p_B = 3{,}271/4{,}379 = 74{,}7\ \%$; $p_C = 0{,}586/4{,}379 = 13{,}4\ \%$. **Via B.**

**Medida 2: 110 km/h, a mesma energia 5,8.**

1. $z_1 = (110 - 65)/33{,}541 = 1{,}342$ e $z_2 = 0{,}090$.
2. $s_A = 1{,}834$; $s_B = 1{,}146$; $s_C = -2{,}980$.
3. Exponenciais: 6,260; 3,144; 0,051. Soma: 9,454.
4. $p_A = 66{,}2\ \%$; $p_B = 33{,}3\ \%$; $p_C = 0{,}5\ \%$. **Via A.**

Mesma energia, via diferente: a 110 km/h, uma energia de 5,8 é o esperado de uma via lisa; a 70 km/h, de uma via média. As duas estrelas da figura do passo 1 são essas medidas.

![[logistica_ex2_prob_3d.png]]

As superfícies mostram a probabilidade de cada via em cada ponto do plano (velocidade, energia). A da via B é uma crista inclinada que acompanha a faixa B; a da via C sobe para energia alta, e sobe mais cedo quando a velocidade é baixa.

## Como foi feito no trabalho

### A mesma sequência, em escala maior

| Passo | Exemplo 2 | Estágio 1 do sistema final |
|---|---|---|
| Dados de treino | 12 pontos | 2 592 simulações (as 18 sementes de treino da [[Campanha C vcont]]), 648 por via |
| Entradas | velocidade e energia | 22: média e desvio de $c_0$ a $c_9$ do assento, $v$ e $v^2$ |
| Classes | 3 | 4, vias A a D |
| Padronização | média e desvio dos 12 pontos | média e desvio do treino (`StandardScaler`) |
| Pontuações | $s_k = b_k + w_{k1} z_1 + w_{k2} z_2$ | $s_k = b_k + \sum_{j=1}^{22} w_{kj} z_j$ |
| Penalidade | $C = 10$ | $C = 1$, o padrão do scikit-learn |
| Otimização | descida do gradiente | lbfgs, 77 iterações |
| Acerto | 12 de 12 | treino 99,96 % (uma simulação da via C lida como B), validação 100 %, teste 100 % |

![[logistica_tcc_dados.png]]

**Leitura do gráfico.** É o exemplo 2 com dados reais. Cada via é uma faixa no plano (velocidade, $c_0$), e o $c_0$ sobe com a velocidade em todas elas. Sozinho, o $c_0$ mistura as vias (à direita); com a velocidade, as faixas se separam. Abaixo de 30 km/h as faixas sobem depressa: poucos km/h mudam o $c_0$ tanto quanto um degrau de via. É nessa região que ficam os dois erros de via da [[6.4 Cadeia completa|cadeia completa]], a 20 km/h. A estrela é a simulação calculada abaixo.

![[logistica_tcc_3d.png]]

### O que os coeficientes dizem

Unidade: pontos de pontuação por desvio padrão do atributo.

| Atributo | Via A | Via B | Via C | Via D |
|---|---|---|---|---|
| $c_0$ média (nível de energia) | −15,32 | −4,70 | 4,68 | 15,34 |
| $v$ | 2,16 | 0,60 | −0,71 | −2,05 |
| $v^2$ | 0,53 | 0,33 | −0,21 | −0,65 |
| Intercepto | −2,65 | 2,66 | 2,65 | −2,65 |

- **$c_0$** faz o papel da energia no exemplo 2: mais energia, via mais áspera, em ordem de A a D.
- **$v$ e $v^2$** fazem o papel da velocidade: descontam a energia que vem da velocidade, empurrando para A quando a velocidade é alta.
- **Os interceptos** favorecem as vias do meio, B e C, como o intercepto da via B no exemplo 2.
- **Os quatro coeficientes de cada atributo somam zero**, e os interceptos também, como no exemplo.

> [!example]- Os 22 × 4 coeficientes (clique para abrir)
> Ordenados pelo maior valor absoluto. Atributos padronizados.
>
> | Atributo | Via A | Via B | Via C | Via D |
> |---|---|---|---|---|
> | $c_0$ média | −15,324 | −4,701 | 4,684 | 15,341 |
> | $c_1$ média | −5,432 | −1,419 | 1,602 | 5,249 |
> | $c_2$ média | 3,822 | 1,167 | −0,993 | −3,995 |
> | $c_4$ média | −3,204 | −1,100 | 0,906 | 3,398 |
> | $c_8$ média | −2,131 | −0,751 | 0,695 | 2,188 |
> | $v$ (km/h) | 2,159 | 0,602 | −0,708 | −2,053 |
> | $c_7$ média | −1,383 | −0,474 | 0,439 | 1,418 |
> | $v^2$ | 0,534 | 0,330 | −0,211 | −0,653 |
> | $c_9$ média | −0,578 | −0,196 | 0,227 | 0,546 |
> | $c_1$ desvio | −0,573 | 0,200 | −0,056 | 0,429 |
> | $c_3$ média | 0,519 | 0,065 | −0,075 | −0,509 |
> | $c_0$ desvio | −0,167 | −0,271 | 0,358 | 0,080 |
> | $c_2$ desvio | 0,062 | −0,252 | −0,018 | 0,209 |
> | $c_6$ média | 0,208 | 0,110 | −0,069 | −0,249 |
> | $c_3$ desvio | −0,225 | 0,035 | 0,196 | −0,007 |
> | $c_4$ desvio | −0,138 | −0,061 | 0,018 | 0,181 |
> | $c_5$ média | 0,135 | 0,156 | −0,168 | −0,123 |
> | $c_5$ desvio | 0,076 | −0,072 | −0,158 | 0,154 |
> | $c_8$ desvio | −0,122 | 0,008 | 0,059 | 0,055 |
> | $c_6$ desvio | −0,060 | −0,033 | 0,074 | 0,019 |
> | $c_9$ desvio | −0,032 | 0,011 | −0,030 | 0,051 |
> | $c_7$ desvio | 0,019 | −0,050 | 0,008 | 0,023 |
> | **Intercepto** | −2,654 | 2,656 | 2,650 | −2,652 |

### A penalidade no Estágio 1

Os dados de treino são separáveis, como no passo 9 do exemplo 1. Para ver o papel de $C$, o ajuste foi refeito só para esta nota, sobre o mesmo treino, com outros valores; o modelo salvo não muda.

| $C$ | Tamanho dos coeficientes $\lVert W \rVert$ | Acerto no treino | Acerto no teste | Probabilidade média da classe escolhida (teste) |
|---|---|---|---|---|
| 0,01 | 2,9 | 79,2 % | 74,5 % | 0,44 |
| 0,1 | 9,7 | 98,2 % | 96,5 % | 0,63 |
| **1 (usado)** | **25,7** | **99,96 %** | **100 %** | **0,88** |
| 10 | 46,1 | 100 % | 100 % | 0,98 |
| 100 | 69,3 | 100 % | 100 % | 0,995 |
| 1 000 | 117,4 | 100 % | 100 % | 0,998 |

![[logistica_tcc_regularizacao.png]]

- Com $C$ pequeno demais, o modelo fica achatado e erra, como o $C = 0{,}1$ do exemplo 1.
- A partir de $C = 1$, o acerto no teste é de 100 %. Aumentar $C$ só deixa as probabilidades mais próximas de 1 e os coeficientes maiores, sem limite, como no caso separável do exemplo 1.
- Com $C = 1$, as probabilidades ficam moderadas: no teste, a classe escolhida recebe em média 0,88 e no mínimo 0,58. A cascata usa só a classe escolhida, mas essa probabilidade é uma medida de confiança. A opção de rejeitar diagnósticos de baixa confiança aparece na linha D de [[Sabatina]].

### Uma simulação de teste do começo ao fim

**A simulação.** A mesma da nota da [[Regressao de Ridge]]: teste, semente 3500 (`sim_id` 250094), via C, 100,33 km/h, saúde real de 70 %.

**Passo A: os 22 atributos.** Os 20 cepstrais do assento ([[3.5 MFCC]]), $v = 100{,}33$ e $v^2 = 10\,065{,}3$, padronizados com a média e o desvio do treino. As médias e os desvios são os mesmos da tabela da nota da Ridge.

**Passo B: as quatro pontuações.** Cada atributo contribui com $w_{kj} z_j$ para a pontuação de cada via. A tabela está ordenada pela maior contribuição.

| # | Atributo | Valor $x$ | $z$ | Via A | Via B | Via C | Via D |
|---|---|---|---|---|---|---|---|
| 1 | $c_0$ média | 41,7567 | 0,869 | −13,31 | −4,08 | 4,07 | 13,33 |
| 2 | $c_1$ média | 19,6093 | −0,717 | 3,89 | 1,02 | −1,15 | −3,76 |
| 3 | $c_2$ média | −9,4064 | 0,828 | 3,17 | 0,97 | −0,82 | −3,31 |
| 4 | $v$ (km/h) | 100,3261 | 1,194 | 2,58 | 0,72 | −0,85 | −2,45 |
| 5 | $c_4$ média | 5,2016 | 0,527 | −1,69 | −0,58 | 0,48 | 1,79 |
| 6 | $c_8$ média | 0,2844 | 0,421 | −0,90 | −0,32 | 0,29 | 0,92 |
| 7 | $c_7$ média | −1,5232 | −0,613 | 0,85 | 0,29 | −0,27 | −0,87 |
| 8 | $v^2$ | 10 065,3 | 1,232 | 0,66 | 0,41 | −0,26 | −0,80 |
| 9 | $c_1$ desvio | 0,3306 | −0,848 | 0,49 | −0,17 | 0,05 | −0,36 |
| 10 | $c_3$ desvio | 0,2951 | −1,169 | 0,26 | −0,04 | −0,23 | 0,01 |
| 11 | $c_3$ média | 2,4865 | −0,454 | −0,24 | −0,03 | 0,03 | 0,23 |
| 12 | $c_2$ desvio | 0,3860 | −0,867 | −0,05 | 0,22 | 0,02 | −0,18 |
| 13 | $c_9$ média | 0,5549 | 0,364 | −0,21 | −0,07 | 0,08 | 0,20 |
| 14 | $c_0$ desvio | 0,4816 | −0,498 | 0,08 | 0,13 | −0,18 | −0,04 |
| 15 | $c_8$ desvio | 0,2377 | −1,334 | 0,16 | −0,01 | −0,08 | −0,07 |
| 16 | $c_4$ desvio | 0,4123 | −0,726 | 0,10 | 0,04 | −0,01 | −0,13 |
| 17 | $c_7$ desvio | 0,3153 | −0,996 | −0,02 | 0,05 | −0,01 | −0,02 |
| 18 | $c_6$ desvio | 0,4369 | −0,377 | 0,02 | 0,01 | −0,03 | −0,01 |
| 19 | $c_6$ média | −1,6866 | 0,080 | 0,02 | 0,01 | −0,01 | −0,02 |
| 20 | $c_5$ desvio | 0,5507 | 0,055 | 0,00 | 0,00 | −0,01 | 0,01 |
| 21 | $c_5$ média | 3,3833 | −0,050 | −0,01 | −0,01 | 0,01 | 0,01 |
| 22 | $c_9$ desvio | 0,4563 | −0,028 | 0,00 | 0,00 | 0,00 | 0,00 |
| | **Soma dos 22 atributos** | | | −4,14 | −1,45 | 1,13 | 4,45 |
| | **Intercepto** | | | −2,65 | 2,66 | 2,65 | −2,65 |
| | **Pontuação $s_k$** | | | **−6,79** | **1,21** | **3,78** | **1,80** |

**Passo C: *softmax*.**

| | Via A | Via B | Via C | Via D | Soma |
|---|---|---|---|---|---|
| Pontuação $s_k$ | −6,79 | 1,21 | 3,78 | 1,80 | |
| $e^{s_k}$ | 0,0011 | 3,354 | 43,91 | 6,062 | 53,33 |
| Probabilidade | 0,002 % | 6,3 % | **82,3 %** | 11,4 % | 100 % |

Conta da via C: $43{,}91/53{,}33 = 0{,}823$.

**Passo D: decisão.** Via C, a correta. A disputa real é entre C e D. A razão entre as duas probabilidades é $e^{3{,}78 - 1{,}80} = e^{1{,}98} = 7{,}2$: o modelo acha C sete vezes mais provável que D.

![[logistica_tcc_c_contra_d.png]]

**Por que C e não D.** A simulação está a 100 km/h, e o $c_0$ é alto. Sozinho, o $c_0$ empurra 9,26 pontos para D. Isso é compensado por três parcelas:

- a velocidade e o seu quadrado, que descontam a energia que vem da velocidade (+1,61 e +0,54 para C);
- a forma do espectro, nas médias de $c_1$ e $c_2$ (+2,62 e +2,49);
- os interceptos (+5,30 para C).

Ao todo, $s_C - s_D = 5{,}30 - 3{,}32 = 1{,}98$.

**Passo E: o que acontece depois.** A classe C vai, em *one-hot*, para o Estágio 2, a [[Regressao de Ridge]], que estima a saúde em 66,95 % (real: 70 %). Se o Estágio 1 tivesse escolhido D, a estimativa da saúde cairia cerca de 93 pontos.

### Onde o Estágio 1 falha

- **Velocidade baixa.** Na cadeia completa, as duas condições a 20 km/h tiveram a via trocada (C por B e D por C), e o Estágio 2 errou mais de 90 p.p. em cada uma ([[6.4 Cadeia completa]]). No gráfico real, é a região em que as faixas mais se inclinam.
- **Velocidade entre os pontos de uma grade fixa.** O modelo treinado só com seis velocidades erra a via em todos os registros entre 25 e 35 km/h ([[6.3 Implicacoes do delineamento]]).
- **Rugosidade entre duas classes.** O treino só tem as quatro classes exatas. Uma via a meio caminho entre B e C cai numa das duas, e o erro passa para o Estágio 2 (linha D de [[Sabatina]]).

### Para refazer a conta

O trecho abaixo só lê arquivos do repositório. Roda da raiz, com o `.venv` do projeto, e imprime as pontuações e as probabilidades.

```python
import joblib, numpy as np, pandas as pd
M = "02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/"
sc1, clf = joblib.load(M + "estagio1_scaler.pkl"), joblib.load(M + "estagio1_pista.pkl")
d = pd.read_csv("02-Scripts/Python/dados/mfcc_vcont/mfcc_seed3500.csv")
s = d[d.sim_id == 250094]                                    # via C, 100,33 km/h, saúde 70 %
cols = [c for c in d.columns if c.startswith("mfcc_") and "assento" in c]
x = np.hstack([s[cols].values, s[["vel_kmh"]].values, s[["vel_kmh"]].values ** 2])[0]
z = (x - sc1.mean_) / sc1.scale_                             # padronização
s_k = clf.intercept_ + clf.coef_ @ z                         # quatro pontuações
p = np.exp(s_k) / np.exp(s_k).sum()                          # softmax
print(s_k.round(2), (100 * p).round(1))                      # [-6.79 1.21 3.78 1.8] [0. 6.3 82.3 11.4]
```

## Ligações

- Estágio seguinte: [[Regressao de Ridge]]
- Onde a cascata é descrita: [[4.4 Cascata e metricas]]; resultado em [[5.2 Estagio 1 - classe de via]]
- Na defesa: linha D (a cascata) de [[Sabatina]]
- Implementação: [[2011 - Pedregosa - Scikit-learn|scikit-learn]] (`LogisticRegression`, `StandardScaler`)
