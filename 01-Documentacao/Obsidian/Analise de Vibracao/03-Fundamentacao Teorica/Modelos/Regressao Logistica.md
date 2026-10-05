---
tipo: conceito
capitulo: 3
secao: "3.6"
script:
  - 02-Scripts/Python/3_modelos/Pipeline_SoAssento.py
  - 02-Scripts/Python/3_modelos/Comparacao_Modelos.py
aliases:
  - Regressão logística
  - Regressão logística multinomial
  - Estágio 1
tags:
  - tcc/modelo
---

## Definição

A regressão logística multinomial estende o modelo linear a saídas categóricas: dá a probabilidade de cada classe e escolhe a mais provável.

## No trabalho

- **Papel.** Estágio 1 da cascata: identifica a classe de via (A a D) a partir dos 20 atributos cepstrais do assento, da velocidade e do seu quadrado, 22 atributos ([[4.4 Cascata e metricas]]).
- **Por que funciona.** Cada classe tem o quádruplo da densidade espectral da anterior ([[3.2 Perfil de via ISO 8608]]). Um degrau de classe desloca o $c_0$ de um valor proporcional a $\log 4$, e a velocidade entra para descontar a mudança de amplitude que ela própria causa.
- **Como classificador da saúde**, nas comparações, foi a formulação de pior acerto exato.

## Resultados

| Onde | Resultado |
|---|---|
| [[5.2 Estagio 1 - classe de via]], Tabela 3 | 100 % no teste de 864 simulações; 99,91 ± 0,15 % na validação cruzada agrupada |
| [[5.4 Comparacao entre modelos]], Tabela 5, saúde | 62,62 % de acerto exato, F1 macro 0,616, erro 4,14 p.p., sobreajuste 0,043 |
| [[5.8 Robustez e delineamento]] | no modelo de grade fixa, entre 25 e 35 km/h, erra a classe em todos os registros |
| [[6.4 Cadeia completa]] | erra a classe em duas condições a 20 km/h, origem de quase todo o erro da cadeia completa |

## Ligações

- Estágio seguinte: [[Regressao de Ridge]]
- Na defesa: linha D (a cascata) de [[Sabatina]]
- Implementação: [[2011 - Pedregosa - Scikit-learn|scikit-learn]]
