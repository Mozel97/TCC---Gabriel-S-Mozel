---
tipo: capitulo
capitulo: 3
fonte: 01-Documentacao/LaTeX/2-capitulos/03-fundamentacao.tex
aliases:
  - Fundamentação teórica
  - Capítulo 3
tags:
  - tcc/fundamentacao
---

> [!abstract] TCC, Capítulo 3
> **Fundamentação teórica**
> `2-capitulos/03-fundamentacao.tex` · Equações 1 a 6 · Figuras 1 e 2 · Tabela 2

O capítulo vai do modelo físico que gera os dados até o descritor e os modelos de estimativa. Cada seção tem uma nota, e cada modelo de aprendizado tem a sua nota em `Modelos/`.

## Seções

| Seção | Nota | O que traz |
|---|---|---|
| 3.1 | [[3.1 Modelo de 20 GL]] | veículo completo e ocupante, Equação 1, Figura 1 |
| 3.2 | [[3.2 Perfil de via ISO 8608]] | densidade espectral da via, classes A a D, Equação 2 |
| 3.3 | [[3.3 Integracao de Newmark]] | método de Newmark, passo de 1 ms e o efeito do passo |
| 3.4 | [[3.4 Degradacao e assinatura espectral]] | modelo de degradação, modos que se deslocam, Equações 3 a 5, Tabela 2 |
| 3.5 | [[3.5 MFCC]] | coeficientes cepstrais em escala mel reescalada, Equação 6, Figura 2 |
| 3.6 | [[3.6 Modelos avaliados]] | Ridge, regressão logística e as alternativas |

## Modelos

- [[Regressao de Ridge]], Estágio 2 do sistema final, com um exemplo de cálculo passo a passo e uma simulação do teste calculada do começo ao fim
- [[Regressao Logistica]], Estágio 1 do sistema final, com o mesmo tipo de exemplo passo a passo e a mesma simulação do teste
- [[Random Forest, RF]]
- [[Long Short-Term Memory, LSTM]]
- [[Autorregressivo Nao Linear, NARX]]
- [[Rede Informada pela Fisica, PINN]]

## Equações

| Equação | Expressão | Nota |
|---|---|---|
| 1 | $[M]\{\ddot{q}\} + [C]\{\dot{q}\} + [K]\{q\} = \{F(t)\}$ | [[3.1 Modelo de 20 GL]] |
| 2 | $G_d(n) = G_d(n_0)\,(n/n_0)^{-w}$ | [[3.2 Perfil de via ISO 8608]] |
| 3 | $k_1 = k_{1,\mathrm{nom}}\,s/100$ e $c_1 = c_{1,\mathrm{nom}}\,s/100$ | [[3.4 Degradacao e assinatura espectral]] |
| 4 | $[K]\{\varphi\} = \omega^2 [M]\{\varphi\}$ | [[3.4 Degradacao e assinatura espectral]] |
| 5 | $f_{\mathrm{roda}} \approx \frac{1}{2\pi}\sqrt{(k_1 + k_t)/m_1}$ | [[3.4 Degradacao e assinatura espectral]] |
| 6 | $c_q = \sum_{m=1}^{M} \log(E_m + \varepsilon)\cos\left[\frac{\pi q (2m-1)}{2M}\right]$ | [[3.5 MFCC]] |

Símbolos e unidades em [[Nomenclatura]].

> [!warning] Apontamentos da banca
> Itens 20 (Figura 2 sem discussão), 21 (símbolos da Figura 1), 26 (repetição com a Seção 2.3), 37 e 38 (Tabela 2). O item 8 (equações sem a descrição dos termos com unidade) foi resolvido em 05/10. Ver [[Apontamentos da banca]].
