---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/LSTM_Pipeline.py
  - 02-Scripts/Python/3_modelos/LSTM_PhysicsAux_Pipeline.py
modelos:
  - 02-Scripts/Python/modelos_treinados/lstm_*.pt
  - 02-Scripts/Python/modelos_treinados/physics_aux/
aliases:
  - LSTM
  - Rede de memória de longo e curto prazo
tags:
  - tcc/modelo
---

## Definição

Rede neural recorrente com células de memória e portas que controlam o que entra, o que é esquecido e o que sai a cada passo, o que permite aprender dependências longas em sequências ([[1997 - Hochreiter - Long Short-Term Memory|Hochreiter e Schmidhuber, 1997]]).

## No trabalho

- **Primeira abordagem (abril).** Recebia a sequência de descritores estatísticos de janela (valor eficaz, pico, curtose, fator de crista e razões entre assento e chassi), em janelas de 1 s com passo de 0,5 s.
- **Configuração** (`metodo/03`, Seção 3.4). Duas camadas de 32 unidades, *dropout* 0,2, Adam com taxa de aprendizado $10^{-3}$, parada antecipada pelo F1 macro de validação.
- **Variante com perdas auxiliares**, inspirada em [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]], sobre razões adimensionais.

## Resultados

| Onde | Entrada | Alvo | Resultado |
|---|---|---|---|
| [[5.3 Efeito da representacao]], Tabela 4 | descritores estatísticos de janela | classe de via | F1 macro 0,990 |
| Tabela 4 | descritores estatísticos de janela | saúde contínua | $R^2 \approx 0$ |
| Tabela 4, com perdas auxiliares | razões adimensionais | saúde contínua | $R^2$ = 0,02 |
| [[5.4 Comparacao entre modelos]], Tabela 6, com perdas auxiliares | assento e chassi, grade fixa | saúde | 13,91 p.p. |

A classe de via sai até de descritores estatísticos; a saúde não sai, nem com redes recorrentes. A limitação estava na representação, e não na capacidade do modelo.

> [!warning] Ressalva
> Todas as linhas da Tabela 4 foram obtidas com o simulador anterior à correção de 10/09 ([[4.1 Verificacao do simulador]]). O item 15 de [[Apontamentos da banca]] aponta que a comparação com LSTM e NARX não é equivalente à da Tabela 5.

## Ligações

- [[Autorregressivo Nao Linear, NARX]], a outra alternativa recorrente
- Perdas auxiliares: [[2023 - Sheth - Auxiliary Losses for Concept-based Models|Sheth e Ebrahimi Kahou (2023)]]
- Implementação: [[2019 - Paszke - PyTorch|PyTorch]]
