---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/NARX_Pipeline.py
modelos:
  - 02-Scripts/Python/modelos_treinados/narx_*.pt
aliases:
  - NARX
  - Modelo autorregressivo não linear com entrada exógena
tags:
  - tcc/modelo
---

## Definição

Modelo autorregressivo não linear com entrada exógena: a saída em cada instante é uma função não linear das saídas e das entradas em instantes anteriores ([[1985 - Leontaritis - Input-output Models for Non-linear Systems|Leontaritis e Billings, 1985]]). Aqui a função é uma rede neural.

## No trabalho

- **Primeira abordagem (abril),** junto com a [[Long Short-Term Memory, LSTM|LSTM]], sobre os descritores estatísticos de janela.
- **Configuração** (`metodo/03`, Seção 3.4). Dois atrasos e ativação tangente hiperbólica. Atributos escalados para [−1, 1], como o `mapminmax` do MATLAB. Treinado nas sementes 1, 15 e 35 de fase variável, com o simulador anterior à correção.

## Resultados

| Onde | Entrada | Alvo | Resultado |
|---|---|---|---|
| [[5.3 Efeito da representacao]], Tabela 4 | descritores estatísticos de janela | classe de via | F1 macro 0,898 |
| Tabela 4 | descritores estatísticos de janela | saúde contínua | $R^2 \approx 0$ |

> [!warning] Ressalva
> Simulador anterior à correção de 10/09. Ver o item 15 de [[Apontamentos da banca]].

## Ligações

- Linha do tempo: fase 1 (abril) em [[Linha do tempo]]
- Implementação: [[2019 - Paszke - PyTorch|PyTorch]]
