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
- **Configuração** (`metodo/03`, Seção 3.3). $\alpha = 0{,}01$; atributos padronizados com média e desvio do treino; treinada com a classe real e avaliada com a classe predita, como em operação.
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

Coeficientes da Ridge do sistema final, com atributos padronizados: `c0_mean` +187,5; `c1_mean` +124,7; $v$ −65,5; classe A e D +61,0 e −60,8; classe B e C +20,3 e −20,5; os dez `c*_std` somam 2,9 em módulo. O Estágio 2 lê sobretudo o nível do assento normalizado pela classe e pela velocidade, cerca de 15,6 p.p. por dB. Ver [[6.2 Alcance do descritor]] e a linha D de [[Sabatina]].

## Ligações

- Estágio anterior: [[Regressao Logistica]]
- Implementação: [[2011 - Pedregosa - Scikit-learn|scikit-learn]]
