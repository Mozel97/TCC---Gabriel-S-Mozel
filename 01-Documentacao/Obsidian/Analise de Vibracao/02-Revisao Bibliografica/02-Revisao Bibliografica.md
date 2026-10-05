---
tipo: capitulo
capitulo: 2
fonte: 01-Documentacao/LaTeX/2-capitulos/02-revisao-bibliografica.tex
aliases:
  - Revisão bibliográfica
  - Capítulo 2
tags:
  - tcc/revisao
---

> [!abstract] TCC, Capítulo 2
> **Revisão bibliográfica**
> `2-capitulos/02-revisao-bibliografica.tex` · Tabela 1 · referências em `3-pos-texto/01-referencias.bib`

Cada obra citada no TCC tem uma nota nesta pasta, no padrão `AAAA - Autor - Titulo` do cofre antigo, com os dados do `.bib`, o espaço para o resumo e as frases do TCC que a citam.

## 2.1 Monitoramento de condição por vibração

[[2006 - Jardine - Machinery Diagnostics and Prognostics|Jardine, Lin e Banjevic (2006)]] organizam a manutenção baseada em condição em aquisição de dados, processamento e tomada de decisão, e [[2023 - Surucu - Condition Monitoring Using Machine Learning|Surucu, Gadsden e Yawney (2023)]] revisam o uso de aprendizado de máquina nesse contexto. No grupo de pesquisa deste trabalho, [[2021 - Menegazzo - Deteccao de Falhas por Analise Sonora|Menegazzo (2021)]] classifica anomalias de um componente industrial a partir de gravações sonoras, e [[2021 - Folz - Aprendizado de Maquina para Deteccao de Anomalias|Folz (2021)]], defeitos de máquinas rotativas a partir de vibração e de som. Os dois extraem coeficientes cepstrais em escala mel e os submetem a classificadores como o [[Random Forest, RF|Random Forest]]: é o precedente direto para o uso desse descritor em diagnóstico mecânico. Nos dois casos, porém, o sinal é tomado em pontos definidos do equipamento, e não em um veículo cuja excitação varia com a via e com a velocidade.

## 2.2 Diagnóstico de suspensões e de amortecedores

- [[2006 - Guba - Impact of Worn Shocks on Vehicle Handling|Guba et al. (2006)]] e [[2013 - Beduk - Effects of Damper Failure on Vehicle Stability|Bedük et al. (2013)]] quantificam o efeito de amortecedores desgastados ou falhos sobre a dirigibilidade e a estabilidade, sem propor método de detecção.
- [[2020 - Zehelein - Diagnosing Automotive Damper Defects|Zehelein, Hemmert-Pottmann e Lienkamp (2020)]] diagnosticam defeitos de amortecedor com redes convolucionais sobre os sinais do controle eletrônico de estabilidade.
- [[2024 - Ott - Simulating Effects of Damper Degradation|Ott et al. (2024)]] simulam o efeito da degradação de amortecedores sobre sinais de sensores do veículo. [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]] usam esse conhecimento para acrescentar perdas auxiliares informadas pela física a um classificador do estado do amortecedor, alimentado pela velocidade das rodas e testado em veículo real.
- [[2022 - Baicoianu - Condition Monitoring of Vehicle Suspension|Băicoianu, Stănoiu e Velea (2022)]] treinam uma rede neural com dados de um modelo de suspensão simulado para prever curso, velocidade e aceleração: um modelo substituto da resposta, e não um diagnóstico.

Os trabalhos de diagnóstico têm em comum a classificação entre estados discretos e o uso dos sensores do próprio veículo.

## 2.3 Descritores cepstrais e modelos de aprendizado

Os coeficientes cepstrais em escala mel foram propostos por [[1980 - Davis - Parametric Representations for Word Recognition|Davis e Mermelstein (1980)]] para reconhecimento de fala, sobre a escala perceptual de [[1937 - Stevens - Scale for the Measurement of Pitch|Stevens, Volkmann e Newman (1937)]]. [[2022 - Abdul - MFCC and its Applications|Abdul e Al-Talabani (2022)]] revisam aplicações fora do áudio, entre elas a detecção de falhas em rolamentos e engrenagens por vibração. A compactação do envelope espectral em uma dezena de coeficientes permite ajustar modelos com poucas amostras por condição ([[3.5 MFCC]]).

A regressão de Ridge ([[1970 - Hoerl - Ridge Regression|Hoerl e Kennard, 1970]]) trata a colinearidade esperada entre coeficientes vizinhos, e [[2009 - Hastie - Elements of Statistical Learning|Hastie, Tibshirani e Friedman (2009)]] situam o compromisso entre viés e variância que favorece modelos de menor capacidade nesse regime. As alternativas avaliadas no Capítulo 5 incluem redes recorrentes ([[1997 - Hochreiter - Long Short-Term Memory|Hochreiter e Schmidhuber, 1997]]), modelos autorregressivos não lineares ([[1985 - Leontaritis - Input-output Models for Non-linear Systems|Leontaritis e Billings, 1985]]) e aprendizado informado pela física ([[2019 - Raissi - Physics-informed Neural Networks|Raissi, Perdikaris e Karniadakis, 2019]]; [[2021 - Karniadakis - Physics-informed Machine Learning|Karniadakis et al., 2021]]), com perdas auxiliares ([[2023 - Sheth - Auxiliary Losses for Concept-based Models|Sheth e Ebrahimi Kahou, 2023]]) como em Ott et al. (2025). Os modelos estão descritos em [[3.6 Modelos avaliados]].

### Tabela 1

Síntese dos trabalhos que propõem diagnóstico ou descritor.

| Trabalho | Sinal de entrada | Representação | Saída | Diferença em relação a este trabalho |
|---|---|---|---|---|
| [[2020 - Zehelein - Diagnosing Automotive Damper Defects\|Zehelein, Hemmert-Pottmann e Lienkamp (2020)]] | sensores do controle de estabilidade | rede convolucional | defeito do amortecedor | classes discretas |
| [[2022 - Baicoianu - Condition Monitoring of Vehicle Suspension\|Băicoianu, Stănoiu e Velea (2022)]] | modelo de suspensão simulado | rede neural | curso, velocidade e aceleração | modelo substituto; não estima estado |
| [[2021 - Menegazzo - Deteccao de Falhas por Analise Sonora\|Menegazzo (2021)]] | som de componente industrial | MFCC | anomalia | máquina, não veículo |
| [[2021 - Folz - Aprendizado de Maquina para Deteccao de Anomalias\|Folz (2021)]] | vibração e som de rotativas | MFCC | classe de defeito | pontos fixos na máquina |
| [[2025 - Ott - Physics-informed Auxiliary Losses\|Ott et al. (2025)]] | velocidade das rodas | espectro e perdas físicas | estado do amortecedor | classes discretas |
| Este trabalho | aceleração no assento | MFCC de 0,5 a 50 Hz | degradação contínua | dados de simulação |

### Lacuna

Nenhum dos trabalhos da Tabela 1 reúne a estimativa contínua da degradação, a medição em um único ponto afastado da suspensão, o desconhecimento prévio da via e a variação contínua de velocidade. É essa a combinação que o trabalho investiga em simulação. A comparação com esses trabalhos está em [[6.5 Comparacao com a literatura]].

## Referências por tema

Os temas seguem `01-Documentacao/Markdown/metodo/06_contexto_e_referencias.md`, Seção 6.3.

- **Modelo veicular e biodinâmico:** [[2019 - Fedatto - Dinamica Vertical de Veiculos com Modelos Biodinamicos|Fedatto (2019)]], [[2006 - Liang - Biodynamic Models of Seated Human Subjects|Liang e Chiang (2006)]], [[2014 - Mastinu - Vehicle System Dynamics Handbook|Mastinu e Plöchl (2014)]], [[2006 - Pacejka - Tyre and Vehicle Dynamics|Pacejka (2006)]], [[1959 - Newmark - Computation for Structural Dynamics|Newmark (1959)]]
- **Normas:** [[2016 - ISO - 8608 Road Surface Profiles|ISO 8608 (2016)]], [[1997 - ISO - 2631-1 Whole-body Vibration|ISO 2631-1 (1997)]]
- **Monitoramento de condição:** [[2006 - Jardine - Machinery Diagnostics and Prognostics|Jardine, Lin e Banjevic (2006)]], [[2023 - Surucu - Condition Monitoring Using Machine Learning|Surucu, Gadsden e Yawney (2023)]], [[2021 - Menegazzo - Deteccao de Falhas por Analise Sonora|Menegazzo (2021)]], [[2021 - Folz - Aprendizado de Maquina para Deteccao de Anomalias|Folz (2021)]]
- **Diagnóstico de suspensão:** [[2006 - Guba - Impact of Worn Shocks on Vehicle Handling|Guba et al. (2006)]], [[2013 - Beduk - Effects of Damper Failure on Vehicle Stability|Bedük et al. (2013)]], [[2020 - Zehelein - Diagnosing Automotive Damper Defects|Zehelein, Hemmert-Pottmann e Lienkamp (2020)]], [[2024 - Ott - Simulating Effects of Damper Degradation|Ott et al. (2024)]], [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]], [[2022 - Baicoianu - Condition Monitoring of Vehicle Suspension|Băicoianu, Stănoiu e Velea (2022)]]
- **MFCC:** [[1980 - Davis - Parametric Representations for Word Recognition|Davis e Mermelstein (1980)]], [[1937 - Stevens - Scale for the Measurement of Pitch|Stevens, Volkmann e Newman (1937)]], [[2022 - Abdul - MFCC and its Applications|Abdul e Al-Talabani (2022)]]
- **Modelos de aprendizado:** [[1970 - Hoerl - Ridge Regression|Hoerl e Kennard (1970)]], [[2009 - Hastie - Elements of Statistical Learning|Hastie, Tibshirani e Friedman (2009)]], [[1997 - Hochreiter - Long Short-Term Memory|Hochreiter e Schmidhuber (1997)]], [[1985 - Leontaritis - Input-output Models for Non-linear Systems|Leontaritis e Billings (1985)]], [[2019 - Raissi - Physics-informed Neural Networks|Raissi, Perdikaris e Karniadakis (2019)]], [[2021 - Karniadakis - Physics-informed Machine Learning|Karniadakis et al. (2021)]], [[2023 - Sheth - Auxiliary Losses for Concept-based Models|Sheth e Ebrahimi Kahou (2023)]]
- **Software:** [[2011 - Pedregosa - Scikit-learn|Pedregosa et al. (2011)]], [[2019 - Paszke - PyTorch|Paszke et al. (2019)]], [[2020 - Harris - Array Programming with NumPy|Harris et al. (2020)]], [[2020 - Virtanen - SciPy 1.0|Virtanen et al. (2020)]]

Só 5 das 31 obras têm PDF na cópia local (`01-Documentacao/Referencias/artigos/`, fora do git): Ott et al. (2025), Băicoianu, Stănoiu e Velea (2022), Folz (2021), Menegazzo (2021) e Abdul e Al-Talabani (2022).

## Tabela dinâmica

Visão do plugin nativo Bases, montada a partir das propriedades de cada nota de referência.

![[Referencias.base]]

> [!warning] Apontamentos da banca
> Itens 9, 10 (revisão sem "como foi feito" e sem "o que concluiu"), 26 (a Seção 2.3 repete métodos da 3.6) e 41 (espaçamento e legenda da Tabela 1). Sobre a lista de referências: itens 22, 23, 24, 25 e 46. Pendências de conferência na fonte: dados de defesa de Fedatto (2019), páginas e dados de evento de Băicoianu et al. (2022), Guba et al. (2006) e Ott et al. (2024 e 2025). Ver [[Apontamentos da banca]].
