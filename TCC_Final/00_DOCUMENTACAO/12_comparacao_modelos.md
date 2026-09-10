# 12 — Comparação Sistemática de Todos os Modelos

> **ATUALIZADO EM 10/09/2026.** Tabelas regeradas após as correções de `Kv` e
> `m13`. Na grade de 10 p.p. a Ridge foi de F1 0,904 para **0,949** e de 2,58
> para **2,25 p.p.** de erro contínuo. Uma comparação equivalente **na
> configuração de sensor único** passou a existir — ver a nota no arquivo 13.
> Ver `04_DIARIO/2026-09-10_correcoes_simulador_e_grade_de_velocidades.md`.

> Material de base para o capítulo **4. RESULTADOS**.
> Reprodução: `01_CODIGO/analise/Comparacao_Modelos.py`
> Dados brutos da tabela: `03_RESULTADOS/metricas/comparacao_modelos.csv`
> Figuras: `03_RESULTADOS/figuras/`

---

## 12.1 Protocolo da comparação

Todos os modelos desta seção foram avaliados sob condições **idênticas**, de modo
que a única variável é o modelo:

| Item | Configuração |
|---|---|
| Features | as mesmas 46 (40 MFCC + *V* + *V*² + via em *one-hot*) |
| Split | por rodada: 60 % treino / 20 % validação / 20 % teste |
| Normalização | `StandardScaler` ajustado só no treino |
| Conjunto de teste | rodadas com perfis de via nunca vistos |
| Grade de 10 p.p. | 30 campanhas, 4320 sims (2592/864/864) |
| Grade de 5 p.p. | 30 campanhas, 7920 sims (4752/1584/1584) |

### As duas formas de reportar acerto

| Métrica | Definição | Interpretação |
|---|---|---|
| **Acerto exato** | predição na classe correta | rigor máximo |
| **Dentro de ±1 classe** | predição correta ou em classe adjacente | tolerância operacional |

Na grade de 10 p.p., "±1 classe" equivale a **±10 pontos percentuais**; na de
5 p.p., a **±5 p.p.** — por isso as duas grades **não** podem ser comparadas por
essa métrica diretamente. Para comparação entre grades usa-se o **erro médio em
pontos percentuais**, que é a mesma grandeza física em ambas.

---

## 12.2 Resultado — grade de 10 p.p. (6 classes)

Acaso: 16,7 % exato.

| Modelo | Exato | **±1 classe** | F1 macro | Erro médio | Spearman |
|---|---|---|---|---|---|
| **Ridge (regressão)** | **90,39 %** | **100,00 %** | **0,904** | **0,96 p.p.** | **0,983** |
| PINN (classificação) | 64,93 % | 99,07 % | 0,650 | 3,60 p.p. | — |
| Random Forest (class.) | 62,27 % | 95,37 % | 0,618 | 4,32 p.p. | 0,907 |
| Random Forest (regr.) | 61,81 % | 96,76 % | 0,621 | 4,18 p.p. | 0,928 |
| Regressão logística | 59,14 % | 93,75 % | 0,582 | 4,79 p.p. | 0,898 |

![Comparação de modelos, grade de 10 p.p.](../03_RESULTADOS/figuras/fig1_comparacao_modelos_10pp.png)

**Leitura.** Todos os modelos superam largamente o acaso, e todos acertam acima de
93 % dentro de ±1 classe — ou seja, **todos ordenam bem a degradação**. A
diferença aparece no acerto exato: a Ridge crava a classe em 90,4 % dos casos,
enquanto os demais ficam em torno de 60 %. Traduzindo em uso prático: com a
Ridge, o diagnóstico "a suspensão está em 80 %" é confiável; com os outros, só a
faixa é.

O caso da Ridge com **100 % dentro de ±1 classe** merece destaque: em 864
simulações de teste, **nenhuma** predição errou por mais de uma faixa de 10 p.p.

---

## 12.3 Resultado — grade de 5 p.p. (11 classes)

Acaso: 9,1 % exato.

| Modelo | Exato | **±1 classe** | F1 macro | Erro médio | Spearman |
|---|---|---|---|---|---|
| **Ridge (regressão)** | **65,03 %** | **98,11 %** | **0,652** | **1,84 p.p.** | **0,984** |
| Random Forest (regr.) | 41,41 % | 85,54 % | 0,412 | 3,90 p.p. | 0,937 |
| PINN (classificação) | 39,58 % | 83,02 % | 0,394 | 4,37 p.p. | — |
| Random Forest (class.) | 37,88 % | 78,60 % | 0,361 | 4,91 p.p. | 0,900 |
| Regressão logística | 31,06 % | 70,39 % | 0,286 | 5,88 p.p. | 0,883 |

![Comparação de modelos, grade de 5 p.p.](../03_RESULTADOS/figuras/fig2_comparacao_modelos_5pp.png)

**Leitura.** A ordem entre modelos se mantém, e as distâncias **aumentam** — o
problema mais difícil separa melhor os modelos. A Ridge acerta exatamente
65,0 % com passo de apenas 5 p.p., patamar que os concorrentes não alcançam nem
na grade grosseira.

---

## 12.4 A métrica comparável entre grades

![Erro em pontos percentuais](../03_RESULTADOS/figuras/fig3_erro_pontos_percentuais.png)

| Modelo | Erro — grade 10 p.p. | Erro — grade 5 p.p. |
|---|---|---|
| **Ridge (regressão)** | **0,96 p.p.** | **1,84 p.p.** |
| PINN | 3,60 p.p. | 4,37 p.p. |
| Random Forest (regr.) | 4,18 p.p. | 3,90 p.p. |
| Random Forest (class.) | 4,32 p.p. | 4,91 p.p. |
| Regressão logística | 4,79 p.p. | 5,88 p.p. |

A Ridge apresenta erro **3,7 a 4,5 vezes menor** que qualquer alternativa.

Observação metodológica relevante: o erro da Ridge *após* o arredondamento
(0,96 p.p. na grade de 10 p.p.) é **menor** que o erro da sua estimativa contínua
(2,58 p.p.). Não há contradição — a discretização atua como filtro: um desvio de
2,5 p.p. em torno do valor verdadeiro ainda arredonda para a classe correta
quando o passo é 10 p.p. Esse é exatamente o mecanismo que faz a mesma estimativa
render 90 % de acerto em faixas de 10 p.p. e 65 % em faixas de 5 p.p.

---

## 12.5 Diagnóstico de sobreajuste

![Treino versus teste](../03_RESULTADOS/figuras/fig4_treino_vs_teste.png)

| Modelo | F1 treino | F1 teste | Queda |
|---|---|---|---|
| **Ridge (regressão)** | 0,907 | **0,904** | **0,003** |
| Regressão logística | 0,604 | 0,582 | 0,022 |
| PINN | 0,943 | 0,650 | 0,293 |
| Random Forest (regr.) | 0,983 | 0,621 | 0,362 |
| Random Forest (class.) | **1,000** | 0,618 | **0,382** |

Esta é a tabela mais informativa do conjunto. O Random Forest classificador
atinge F1 = 1,000 no treino — **memoriza integralmente** as 2592 simulações — e
desaba para 0,618 no teste. A Ridge cai 0,003: praticamente não há sobreajuste.

A explicação está na capacidade de cada família. Com 46 preditores e 2592
observações, um ensemble de 400 árvores encontra combinações de divisões que
separam perfeitamente o treino sem qualquer significado físico. A penalização L2
da Equação (47) impede exatamente isso.

Há ainda um agravante estrutural contra os modelos baseados em árvores: eles
**não extrapolam**. Uma árvore só devolve médias de folhas vistas no treino.
Como o split é por rodada — o teste usa perfis de via inéditos —, a incapacidade
de extrapolar é penalizada diretamente.

---

## 12.6 Matrizes de confusão

### Ridge — grade de 10 p.p.

![Matriz de confusão Ridge 10 p.p.](../03_RESULTADOS/figuras/fig5_matriz_ridge_10pp.png)

Matriz estritamente **tridiagonal** e fortemente concentrada na diagonal. O único
ponto fraco é a classe de 100 % (28 predições caem em 90 %), efeito de borda: o
estimador contínuo não pode exceder 100 %, então erros nessa classe só podem cair
para baixo.

### Random Forest — grade de 10 p.p.

![Matriz de confusão Random Forest 10 p.p.](../03_RESULTADOS/figuras/fig6_matriz_rf_10pp.png)

Mesma estrutura tridiagonal, porém com massa muito mais espalhada para as
adjacentes — a assinatura visual do sobreajuste da tabela anterior.

### Ridge — grade de 5 p.p.

![Matriz de confusão Ridge 5 p.p.](../03_RESULTADOS/figuras/fig10_matriz_ridge_5pp.png)

Com passo de 5 p.p. a diagonal permanece dominante, mas a dispersão para as
vizinhas aumenta — coerente com um erro contínuo de ≈2,3 p.p. contra um meio
passo de 2,5 p.p.

---

## 12.7 A estimativa contínua da Ridge

![Dispersão e erro da Ridge](../03_RESULTADOS/figuras/fig9_ridge_dispersao_erro.png)

O gráfico de dispersão mostra os pontos agrupados em torno da diagonal ideal, com
*R*² = 0,965. O histograma revela a distribuição do erro absoluto:

| Estatística | Valor |
|---|---|
| Erro médio | 2,58 p.p. |
| Erro mediano | 2,27 p.p. |
| Percentil 90 | 5,18 p.p. |

A distribuição é assimétrica, concentrada em erros pequenos, com cauda curta —
90 % das simulações são diagnosticadas com erro inferior a 5,2 p.p.

---

## 12.8 Contexto: os demais experimentos

Os modelos acima compartilham features e protocolo. Para completude, os
resultados obtidos ao longo do desenvolvimento com **outras representações**:

| Modelo | Features | Alvo | Resultado | Seção |
|---|---|---|---|---|
| LSTM | 6 features de janela | via (4 classes) | F1 = 0,990 | 6.1 |
| NARX | idem | via (4 classes) | F1 = 0,898 | 6.1 |
| LSTM / NARX | estatísticas de janela | degradação contínua | *R*² ≈ 0 | 6.2 |
| LSTM + perdas auxiliares | razões adimensionais | degradação contínua | *R*² = 0,02 | 6.2 |
| Ridge | estatísticas agregadas | 6 classes | F1 = 0,209 | 6.2 |
| **Ridge** | **MFCC agregado** | **contínuo** | **F1 = 0,904** | 12.2 |

O contraste entre as duas últimas linhas isola o efeito da representação: **o
mesmo modelo**, sobre features espectrais em vez de estatísticas, salta de
F1 = 0,209 para 0,904.

---

## 12.9 Curva de escala

![Curva de escala de dados](../03_RESULTADOS/figuras/fig7_curva_escala_dados.png)

| Campanhas | Sims de treino | F1 (PINN) | ±1 classe |
|---|---|---|---|
| 10 | 864 | 0,478 | 85,8 % |
| 20 | 1728 | 0,554 | 92,5 % |
| 30 | 2592 | 0,650 | 99,1 % |

Cada duplicação aproximada do conjunto de treino acrescentou 0,08 a 0,10 ao F1.
A curva **não saturou** — ampliar o conjunto de dados segue sendo a intervenção
de maior retorno esperado.

---

## 12.10 Síntese

1. **A Ridge domina em todas as métricas e nas duas grades**, com margem de 3,7 a
   4,5× no erro. Não é um empate técnico.
2. **Todos os modelos ordenam bem** (≥ 93 % dentro de ±1 classe na grade de
   10 p.p.). A diferença está na **calibração** do valor absoluto.
3. **Modelos de alta capacidade memorizam.** Random Forest e PINN perdem de 0,29
   a 0,38 de F1 entre treino e teste; a Ridge perde 0,003.
4. **A representação pesa mais que o modelo.** Trocar features estatísticas por
   MFCC valeu mais (0,209 → 0,904) do que qualquer troca de arquitetura.
5. **A métrica a reportar é o erro em pontos percentuais.** O F1 e a acurácia
   dependem da grade escolhida e não são comparáveis entre experimentos com
   discretizações diferentes.
