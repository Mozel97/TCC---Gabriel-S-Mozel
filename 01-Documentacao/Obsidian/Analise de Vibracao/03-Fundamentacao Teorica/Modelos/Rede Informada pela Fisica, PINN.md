---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/PINN_Degradacao_Pipeline.py
modelos:
  - 02-Scripts/Python/modelos_treinados/pinn_degradacao_mfcc/
metricas:
  - 03-QA/metricas/resultados_pinn.json
aliases:
  - PINN
  - Rede informada pela física
tags:
  - tcc/modelo
---

## Definição

Rede neural cujo treinamento penaliza, além do erro de predição, a violação de uma relação física conhecida ([[2019 - Raissi - Physics-informed Neural Networks|Raissi, Perdikaris e Karniadakis, 2019]]; [[2021 - Karniadakis - Physics-informed Machine Learning|Karniadakis et al., 2021]]). No diagnóstico de amortecedores, [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]] fazem isso com perdas auxiliares.

## No trabalho

A rede do TCC penaliza estimativas incompatíveis com a relação esperada entre saúde e frequência ([[3.6 Modelos avaliados]]). Do repositório (`metodo/03`, Seção 3.4):

- **Arquitetura.** Codificador 64-32 com duas cabeças: uma de classe de saúde e uma física, que estima $\sqrt{s}$.
- **Perda.** $\mathcal{L} = \mathcal{L}_{CE} + \lambda_{ord}\mathcal{L}_{ord} + \lambda_{phys}\mathcal{L}_{phys} + \lambda_{res}\mathcal{L}_{res}$: entropia cruzada, distância ordinal entre classes, erro da cabeça física e coerência entre as duas cabeças. Os pesos saem de uma varredura pelo F1 macro de validação.
- **Entrada.** 40 coeficientes cepstrais, $v$, $v^2$ e a classe de via.
- **Treino.** Até 400 épocas, com parada antecipada.

## Resultados

| Onde | Resultado |
|---|---|
| [[5.4 Comparacao entre modelos]], Tabela 5 | 66,09 % de acerto exato, F1 macro 0,659, erro 3,68 p.p., sobreajuste 0,204 |
| Tabela 6, campanha fatorial | 6,76 p.p. (assento e chassi, grade fixa) |
| [[5.7 Saude fora da grade]], Figura 6 | como classificador, devolve só os 6 rótulos do treino para níveis que não viu |

Como é um classificador, não estima níveis entre os rótulos de treino. Por isso a formulação por regressão foi a escolhida ([[6.1 Desempenho da regressao regularizada]]).

## Ligações

- Perdas auxiliares: [[2023 - Sheth - Auxiliary Losses for Concept-based Models|Sheth e Ebrahimi Kahou (2023)]]
- Implementação: [[2019 - Paszke - PyTorch|PyTorch]]
