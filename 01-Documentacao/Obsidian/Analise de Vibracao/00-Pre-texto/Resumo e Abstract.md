---
tipo: pre-texto
fonte:
  - 01-Documentacao/LaTeX/1-pre-texto/02-resumo.tex
  - 01-Documentacao/LaTeX/1-pre-texto/03-abstract.tex
aliases:
  - Resumo
  - Abstract
tags:
  - tcc/pre-texto
---

> [!abstract] TCC, pré-texto
> **Resumo** e **Abstract**
> `1-pre-texto/02-resumo.tex` · `1-pre-texto/03-abstract.tex`

## Resumo

A degradação de molas e amortecedores é gradual e silenciosa, levando à substituição prematura de componentes operacionais ou ao uso de conjuntos comprometidos. Como qualquer smartphone contém um acelerômetro, este trabalho estima o grau de degradação da suspensão dianteira esquerda de veículos em movimento a partir de um único acelerômetro no assento, sem conhecimento prévio da via. A degradação, quantificada pela redução proporcional de rigidez e amortecimento, desloca a resposta em frequência sem alterar sua amplitude. Um modelo de 20 graus de liberdade, que acopla veículo completo e biodinâmica do condutor, gera 14 400 simulações sobre perfis de via da ISO 8608. O sinal é descrito por coeficientes cepstrais em escala mel entre 0,5 e 50 Hz e processado em cascata: regressão logística identifica a classe de rugosidade da via e regressão de Ridge estima a degradação, condicionada à classe predita. Em 864 simulações com perfis e velocidades inéditos, a via é identificada com 99,9 % de acurácia e a degradação com erro absoluto médio de 3,19 pontos percentuais, com todas as predições dentro de uma faixa de 10 pontos percentuais. A cascata supera Random Forest, LSTM, NARX e redes informadas pela física.

**Palavras-chave:** manutenção preditiva; dinâmica veicular; MFCC; aprendizado de máquina; ISO 8608.

## Abstract

Spring and damper degradation is gradual and silent, leading to the premature replacement of serviceable components or to the continued use of compromised assemblies. Since every smartphone contains an accelerometer, this work estimates the degradation level of the front-left suspension of moving vehicles from a single accelerometer on the occupant seat, with no prior knowledge of the road profile. Degradation, quantified as a proportional reduction of stiffness and damping, shifts the frequency response without changing its amplitude. A twenty degree-of-freedom model, coupling a full vehicle to the biodynamics of the driver, generates 14 400 simulations over road profiles synthesised according to ISO 8608. The signal is described by cepstral coefficients on a mel scale between 0.5 and 50 Hz and processed as a cascade: logistic regression identifies the road roughness class and ridge regression estimates degradation, conditioned on the predicted class. Over 864 simulations with unseen profiles and speeds, road class is identified with 99.9 % accuracy and degradation with a mean absolute error of 3.19 percentage points, with every prediction falling within a 10 percentage point band. The cascade outperforms Random Forest, LSTM, NARX and physics-informed networks.

**Keywords:** predictive maintenance; vehicle dynamics; MFCC; machine learning; ISO 8608.

## Onde cada afirmação se apoia

| Afirmação do resumo | Nota |
|---|---|
| modelo de 20 graus de liberdade, veículo e ocupante | [[3.1 Modelo de 20 GL]] |
| 14 400 simulações sobre perfis da ISO 8608 | [[3.2 Perfil de via ISO 8608]], [[4.2 Geracao dos dados e delineamento]] |
| a degradação desloca a resposta em frequência sem alterar a amplitude | [[3.4 Degradacao e assinatura espectral]], [[5.1 Assinatura espectral]] |
| coeficientes cepstrais entre 0,5 e 50 Hz | [[3.5 MFCC]] |
| cascata de regressão logística e Ridge | [[4.4 Cascata e metricas]] |
| 99,9 % de acurácia na via | [[5.2 Estagio 1 - classe de via]] |
| 3,19 p.p. e todas as predições dentro de uma faixa | [[5.5 Sistema final]] |
| supera Random Forest, LSTM, NARX e redes informadas pela física | [[5.3 Efeito da representacao]], [[5.4 Comparacao entre modelos]] |

> [!warning] Apontamentos da banca
> Itens 6, 13, 14, 15, 44 e 45 de [[Apontamentos da banca]] tratam do resumo, do abstract e da referência que os antecede. O item 15 lembra que a comparação com LSTM e NARX (Tabela 4) usa o simulador anterior à correção.
