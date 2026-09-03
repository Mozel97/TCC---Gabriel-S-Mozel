# 11 — O Método Ridge: Fundamentação e Justificativa de Escolha

> Material de base para o capítulo **3. CASO DE ESTUDO**, seção de modelagem.
> Equações numeradas de (44) a (56).
> Implementação: `01_CODIGO/modelos/Regressao_Degradacao_Pipeline.py`.

---

## 11.1 Formulação

### Ponto de partida: mínimos quadrados ordinários

Dado um conjunto de *n* observações com *p* preditores, organizadas na matriz
**X** ∈ ℝ^(n×p) e no vetor resposta **y** ∈ ℝⁿ, o modelo linear postula

$$y_i = \beta_0 + \sum_{j=1}^{p}\beta_j x_{ij} + \varepsilon_i \tag{44}$$

com *ε*ᵢ o erro aleatório. A estimativa por mínimos quadrados ordinários (MQO)
minimiza a soma dos quadrados dos resíduos:

$$\hat{\boldsymbol{\beta}}^{\text{MQO}} = \arg\min_{\boldsymbol{\beta}}\; \left\|\mathbf{y}-\mathbf{X}\boldsymbol{\beta}\right\|_2^{2} \tag{45}$$

cuja solução, quando **X**ᵀ**X** é inversível, é

$$\hat{\boldsymbol{\beta}}^{\text{MQO}} = \left(\mathbf{X}^{\mathsf T}\mathbf{X}\right)^{-1}\mathbf{X}^{\mathsf T}\mathbf{y} \tag{46}$$

O MQO é o estimador linear não-viesado de menor variância (teorema de
Gauss-Markov). O problema aparece quando as colunas de **X** são **fortemente
correlacionadas** — situação exata deste trabalho, pois coeficientes cepstrais
vizinhos e as estatísticas de média/desvio do mesmo coeficiente carregam
informação redundante. Sob multicolinearidade, **X**ᵀ**X** fica mal condicionada,
sua inversa amplifica ruído e os coeficientes estimados assumem valores grandes e
de sinais alternados, com variância elevada.

### A penalização de Ridge

A regressão de cume (*ridge regression*), introduzida por Hoerl e Kennard (1970),
acrescenta ao critério (45) uma penalização proporcional à norma L2 dos
coeficientes:

$$\hat{\boldsymbol{\beta}}^{\text{Ridge}} = \arg\min_{\boldsymbol{\beta}}\; \left\{ \underbrace{\left\|\mathbf{y}-\mathbf{X}\boldsymbol{\beta}\right\|_2^{2}}_{\text{ajuste aos dados}} + \underbrace{\alpha\left\|\boldsymbol{\beta}\right\|_2^{2}}_{\text{penalização}} \right\} \tag{47}$$

sendo *α* ≥ 0 o hiperparâmetro de regularização. O intercepto *β*₀ **não** é
penalizado — penalizá-lo tornaria a solução dependente da origem escolhida para
**y**.

A solução também é fechada, e é o ponto central do método:

$$\hat{\boldsymbol{\beta}}^{\text{Ridge}} = \left(\mathbf{X}^{\mathsf T}\mathbf{X} + \alpha\mathbf{I}\right)^{-1}\mathbf{X}^{\mathsf T}\mathbf{y} \tag{48}$$

O termo *α***I** soma *α* a cada elemento da diagonal de **X**ᵀ**X** — daí o nome
"cume". Duas consequências:

1. **A matriz passa a ser sempre inversível** para *α* > 0, mesmo com *p* > *n* ou
   colinearidade perfeita. O número de condição cai, estabilizando a solução.
2. **Os coeficientes são encolhidos** em direção a zero, sem nunca chegarem
   exatamente a zero (diferente da regressão LASSO, de penalização L1).

### Interpretação geométrica

O problema (47) é equivalente à forma restrita

$$\min_{\boldsymbol{\beta}} \left\|\mathbf{y}-\mathbf{X}\boldsymbol{\beta}\right\|_2^{2} \quad \text{sujeito a} \quad \left\|\boldsymbol{\beta}\right\|_2^{2} \le t \tag{49}$$

com correspondência biunívoca entre *α* e *t*. A solução é o ponto em que as
elipses de nível do erro quadrático tangenciam a **esfera** de raio √*t*. Como a
esfera não tem quinas, a tangência ocorre genericamente fora dos eixos — por isso
Ridge encolhe todos os coeficientes mas não zera nenhum.

### Efeito no espectro da matriz

Escrevendo a decomposição em valores singulares **X** = **UDV**ᵀ, com
*d*₁ ≥ *d*₂ ≥ … ≥ *d*ₚ, os valores ajustados são

$$\hat{\mathbf{y}}^{\text{Ridge}} = \sum_{j=1}^{p} \mathbf{u}_j \frac{d_j^{2}}{d_j^{2}+\alpha}\,\mathbf{u}_j^{\mathsf T}\mathbf{y} \tag{50}$$

O fator *d*ⱼ²/(*d*ⱼ²+*α*) ∈ (0,1] atua como **filtro**: direções de alta variância
(*d*ⱼ grande) passam quase intactas, enquanto direções de baixa variância — que
são justamente as mal determinadas pelos dados e as que amplificam ruído — são
fortemente atenuadas. Ridge é, nesse sentido, um encolhimento seletivo no espaço
das componentes principais.

### Compromisso viés-variância

Ridge é um estimador **viesado**. Sua vantagem está no erro quadrático médio
total:

$$\text{EQM}(\hat{\beta}) = \underbrace{\left[\mathbb{E}(\hat{\beta})-\beta\right]^{2}}_{\text{viés}^2} + \underbrace{\text{Var}(\hat{\beta})}_{\text{variância}} \tag{51}$$

Aumentar *α* eleva o viés e reduz a variância. Hoerl e Kennard demonstraram que
**sempre existe algum *α* > 0 para o qual o EQM da Ridge é menor que o do MQO** —
resultado que justifica seu uso mesmo quando o MQO é viável. O valor ótimo de *α*
é específico do conjunto de dados e precisa ser estimado empiricamente.

### Escolha de *α* por validação cruzada

Adota-se `RidgeCV` do scikit-learn, que varre *α* ∈ [10⁻², 10³] em 20 pontos
log-espaçados e escolhe o que minimiza o erro de **validação cruzada
leave-one-out**, calculada em forma fechada pelo truque do resíduo:

$$\text{EQM}_{\text{LOO}}(\alpha) = \frac{1}{n}\sum_{i=1}^{n}\left(\frac{y_i-\hat{y}_i(\alpha)}{1-H_{ii}(\alpha)}\right)^{2},\qquad \mathbf{H}(\alpha)=\mathbf{X}\left(\mathbf{X}^{\mathsf T}\mathbf{X}+\alpha\mathbf{I}\right)^{-1}\mathbf{X}^{\mathsf T} \tag{52}$$

Ou seja, o LOO completo sai **sem re-ajustar o modelo *n* vezes**, ao custo de um
único ajuste. Importante para a validade do protocolo: essa validação cruzada
ocorre **inteiramente dentro do conjunto de treino** — os conjuntos de validação e
teste não participam da escolha de *α*.

### Padronização é obrigatória

A penalização ‖**β**‖² não é invariante à escala: uma variável medida em unidades
menores recebe coeficiente maior e é punida com mais força, sem justificativa.
Por isso todos os preditores são padronizados com média e desvio **do conjunto de
treino**:

$$\tilde{x}_{ij} = \frac{x_{ij}-\bar{x}_j^{\,\text{treino}}}{s_j^{\,\text{treino}}} \tag{53}$$

---

## 11.2 Aplicação a este trabalho

### Vetor de preditores

Para cada simulação, monta-se um vetor de **46 preditores**:

| Bloco | Nº | Descrição |
|---|---|---|
| MFCC do assento | 20 | 10 coeficientes × {média, desvio} entre quadros |
| MFCC do chassi | 20 | idem |
| Velocidade | 2 | *V* e *V*² |
| Classe da via | 4 | codificação *one-hot* de `pista_cn` |

O termo **quadrático da velocidade** não é um detalhe: a amplitude de vibração
não escala linearmente com *V* (verificado nos dados — a RMS do assento da via A
vai de 0,17 a 0,38 m/s² entre 20 e 120 km/h, com forte curvatura). Sem ele,
nenhum modelo linear generaliza.

### Alvo e discretização

O alvo é o grau de saúde `deg_pct` tratado como **variável contínua**:

$$\hat{d}(\mathbf{x}) = \hat{\beta}_0 + \sum_{j=1}^{46}\hat{\beta}_j \tilde{x}_j \tag{54}$$

Quando se deseja uma resposta em faixas discretas, projeta-se na grade:

$$\hat{d}_{\text{classe}} = \arg\min_{k \in \mathcal{D}} \left| k - \hat{d}(\mathbf{x}) \right|,\qquad \mathcal{D}=\{50,60,\dots,100\} \tag{55}$$

Esta é a diferença conceitual decisiva frente aos classificadores: **a
discretização é um passo de apresentação, aplicado depois da estimativa**, e não
a formulação do problema de aprendizado.

### Por que a regressão é o viés indutivo correto aqui

Três argumentos, todos verificáveis nos dados deste trabalho:

**(a) A relação é suave e quase monotônica.** Em ensaio controlado (mesma via,
mesma velocidade, mesmo perfil de estrada, variando só a degradação), os
coeficientes cepstrais correlacionam com `deg_pct` com |*r*| até 0,999
(`04_metodologia_features.md`, Seção 4.3). Aproximar uma função quase linear por
*K*−1 fronteiras de decisão independentes desperdiça essa estrutura.

**(b) A classificação descarta a ordem.** A entropia cruzada trata as classes como
rótulos permutáveis: prever 90 % quando o real é 100 % custa exatamente o mesmo
que prever 50 %. A regressão incorpora a ordem **por construção**, sem precisar
de termo de perda adicional.

**(c) Economia de parâmetros.** Ridge estima 47 parâmetros (46 coeficientes + 1
intercepto). A PINN empregada estima 5.484 — **117 vezes mais** — a partir de
2.592 simulações de treino. No regime *p* comparável a *n*, o modelo de menor
variância tende a vencer, e foi o que se observou.

### A não-linearidade não desapareceu — mudou de lugar

Uma leitura apressada concluiria que o problema é linear. Não é. A cadeia
completa é fortemente não-linear:

```
aceleração  →  |FFT|²  →  banco de filtros mel  →  log  →  DCT-II  →  Ridge
               └──────────── não-linear ────────────────┘        └ linear ┘
```

A não-linearidade está na **extração de features**, e é **fisicamente motivada**:
o MFCC descreve o envelope espectral porque a degradação desloca e afina uma
ressonância, conforme as Equações (7) e (8). O termo *V*² tem a mesma natureza.

Isso caracteriza uma estratégia clássica de engenharia: **resolver a
não-linearidade pelo conhecimento do fenômeno, em vez de exigir que a rede a
aprenda a partir de dados escassos**. Feita a transformação correta, o que resta
é aproximadamente linear — e para o que é aproximadamente linear, um estimador
linear regularizado é ótimo.

### Relação com redes neurais

Formalmente, uma regressão Ridge **é** o caso degenerado de uma rede neural: um
único neurônio, ativação identidade, treinado com *weight decay* — que é
exatamente a penalização L2 da Equação (47). Não houve, portanto, troca de
família de modelos, e sim redução de **capacidade** dentro da mesma família.

| | Ridge | PINN |
|---|---|---|
| Parâmetros | 47 | 5.484 |
| Camadas ocultas | — | 2 (64 e 32) |
| Ativação não-linear | — | ReLU |
| Ajuste | forma fechada, Eq. (48) | Adam, ≤400 épocas |
| Determinístico | **sim** | não (depende da inicialização) |
| Erro de teste (10 p.p.) | **0,96 p.p.** | 3,60 p.p. |

### Interpretabilidade

Vantagem relevante para um trabalho de engenharia: os coeficientes são
diretamente inspecionáveis. Como os preditores estão padronizados pela
Equação (53), |*β*ⱼ| é comparável entre variáveis e indica **quais coeficientes
cepstrais mais pesam** no diagnóstico. Uma rede com duas camadas ocultas e ReLU
não oferece leitura equivalente sem métodos adicionais de atribuição.

---

## 11.3 Limitações do método

1. **Extrapolação linear.** Fora da faixa de treino (50–100 % de saúde) a
   predição continua linearmente, sem qualquer garantia física. Um modelo em
   produção deve saturar a saída no intervalo válido.
2. **Não modela interações não previstas.** Só existem no modelo as interações
   explicitamente construídas (aqui, *V*²). Uma interação relevante não antecipada
   passa despercebida — enquanto uma rede poderia, em princípio, descobri-la.
3. **Sensível a *outliers*.** A perda quadrática pune desvios grandes de forma
   quadrática. Havendo simulações anômalas, a perda de Huber seria mais robusta.
4. **Depende de features bem construídas.** Todo o desempenho repousa sobre a
   qualidade do MFCC. Sobre as features estatísticas iniciais, a mesma Ridge
   atingia apenas F1 = 0,209 (`06_resultados_e_validacao.md`, Seção 6.2).

---

## 11.4 Referências específicas

**HOERL, A. E.; KENNARD, R. W.** Ridge Regression: Biased Estimation for
Nonorthogonal Problems. **Technometrics**, v. 12, n. 1, p. 55–67, 1970.

**HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J.** **The Elements of Statistical
Learning**: Data Mining, Inference, and Prediction. 2. ed. New York: Springer,
2009. (Cap. 3 — *Linear Methods for Regression*.)

**GOLUB, G. H.; HEATH, M.; WAHBA, G.** Generalized Cross-Validation as a Method
for Choosing a Good Ridge Parameter. **Technometrics**, v. 21, n. 2, p. 215–223,
1979.

⚠ Conferir os dados destas três entradas antes da entrega — foram compiladas da
literatura canônica do método, sem consulta direta às fontes.
