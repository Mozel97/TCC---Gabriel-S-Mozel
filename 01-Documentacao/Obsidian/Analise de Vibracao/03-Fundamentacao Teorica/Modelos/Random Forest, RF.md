---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/Comparacao_Modelos.py
  - 02-Scripts/Python/3_modelos/comparacao_so_assento.py
aliases:
  - Random Forest
  - Floresta aleatória
tags:
  - tcc/modelo
---

## Definição

Conjunto de árvores de decisão em que cada árvore é ajustada sobre uma amostra e um subconjunto aleatório de atributos. A predição combina as árvores: voto da maioria na classificação, média na regressão ([[2009 - Hastie - Elements of Statistical Learning|Hastie, Tibshirani e Friedman, 2009]]).

## No trabalho

Avaliado nas duas formulações, classificação e regressão, sobre os mesmos 46 atributos cepstrais, a mesma partição e o mesmo teste da Ridge. Os scripts de comparação não gravam os modelos.

## Resultados

| Onde | Classificação | Regressão |
|---|---|---|
| [[5.4 Comparacao entre modelos]], Tabela 5, acerto exato | 69,21 % | 67,94 % |
| Dentro de ±1 faixa | 96,64 % | 98,50 % |
| F1 macro | 0,687 | 0,683 |
| Erro após discretização (p.p.) | 3,45 | 3,36 |
| Sobreajuste (F1 de treino menos F1 de teste) | 0,313 | 0,306 |

O classificador vai de F1 1,000 no treino a 0,687 no teste: ajusta as particularidades das realizações de perfil do treino. Ver [[6.1 Desempenho da regressao regularizada]].

Do repositório (`metodo/04`, Seção 4.3): com só o assento, acerto exato de 72,11 % (classificação) e 68,52 % (regressão); na grade de 5 p.p., 48,42 % e 50,51 %.

## Do cofre antigo (2024)

A nota antiga, montada a partir de Folz (2021), registrava a origem do método: Ho (1995) propôs as florestas aleatórias por subespaço aleatório, e Breiman (2001) as definiu como uma combinação de árvores de decisão em que cada árvore depende de um conjunto de entrada independente e de mesma distribuição. Horning (2010) observa que o desempenho é pouco sensível aos parâmetros; os mais testados são o número de árvores e a profundidade máxima. Essas obras não estão na lista de referências do TCC.

## Ligações

- Uso anterior no grupo de pesquisa: [[2021 - Menegazzo - Deteccao de Falhas por Analise Sonora|Menegazzo (2021)]] e [[2021 - Folz - Aprendizado de Maquina para Deteccao de Anomalias|Folz (2021)]], ambos com coeficientes cepstrais
- Implementação: [[2011 - Pedregosa - Scikit-learn|scikit-learn]]
