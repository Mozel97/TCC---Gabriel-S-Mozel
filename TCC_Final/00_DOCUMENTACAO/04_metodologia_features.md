# 04 — Metodologia: Extração de Features

> Equações numeradas de (20) a (29).
> Implementação: `01_CODIGO/simulacao/DoE_Simulacoes.py` (features de janela) e
> `01_CODIGO/features/gerar_dataset_mfcc.py` (MFCC).

---

## 4.1 Janelamento

As séries de 30 s são segmentadas em janelas para gerar múltiplas amostras por
simulação. Duas parametrizações foram usadas:

| Uso | Duração da janela | Passo | Janelas por simulação | Resolução espectral |
|---|---|---|---|---|
| Features estatísticas | 1,0 s | 0,5 s | 59 | 1 Hz |
| MFCC | 5,0 s | 2,5 s | 11 | **0,2 Hz** |

A escolha de 5 s para o MFCC não é arbitrária. Pela Equação (7), o pico de
ressonância de corpo desloca-se de ≈1,5 Hz para ≈1,06 Hz ao longo de toda a faixa
de degradação — uma variação de ≈0,44 Hz. Com janela de 1 s, a resolução em
frequência é Δ*f* = 1/*T*jan = 1 Hz, **grosseira demais** para resolver esse
deslocamento: o pico permaneceria dentro da mesma raia espectral. Com 5 s,
Δ*f* = 0,2 Hz, e o deslocamento abrange ≈2 raias.

---

## 4.2 Features estatísticas de janela (abordagem inicial)

Para cada janela *x*[*n*], *n* = 1…*N*:

$$\text{RMS} = \sqrt{\frac{1}{N}\sum_{n=1}^{N} x[n]^{2}} \tag{20}$$

$$\text{pico} = \max_n \left| x[n] \right| \tag{21}$$

$$\text{curtose} = \frac{\frac{1}{N}\sum_{n=1}^{N}\left(x[n]-\bar{x}\right)^{4}}{\left[\frac{1}{N}\sum_{n=1}^{N}\left(x[n]-\bar{x}\right)^{2}\right]^{2}} \tag{22}$$

(curtose **não excedente**, valor 3 para distribuição normal — convenção do MATLAB)

$$\text{fator de crista} = \frac{\text{pico}}{\text{RMS} + \varepsilon} \tag{23}$$

Duas razões adimensionais foram acrescentadas posteriormente, com a intenção de
normalizar a excitação de entrada:

$$\text{transmissibilidade} = \frac{\text{RMS}_{\text{assento}}}{\text{RMS}_{\text{chassi}} + \varepsilon} \tag{24}$$

$$\text{pico relativo} = \frac{\text{pico}_{\text{assento}}}{\text{RMS}_{\text{chassi}} + \varepsilon} \tag{25}$$

com *ε* = 10⁻¹² para estabilidade numérica.

### Resultado: por que essa abordagem falhou

Correlação de Pearson entre cada feature e `deg_pct`, calculada **dentro de cada
classe de via** (isolando o efeito dominante da via):

| Feature | \|*r*\| médio |
|---|---|
| transmissibilidade (24) | 0,025 |
| curtose (22) | 0,055 |
| fator de crista (23) | 0,036 |
| pico relativo (25) | 0,032 |
| RMS do chassi (20) | 0,096 |

Nenhuma feature carrega sinal linear relevante sobre a degradação. Isso é
**coerente com a teoria**: pela Seção 2.2, a degradação atua deslocando e
afinando um pico de ressonância — informação de **forma espectral**, que
descritores estatísticos escalares no tempo simplesmente não representam.

Um segundo achado, igualmente importante: agregando as ≈59 janelas de uma
simulação inteira (30 s), a correlação da RMS do assento com `deg_pct` sobe para
**|*r*| ≈ 0,88**. Ou seja, existe sinal de amplitude, mas ele está soterrado pela
**variância amostral do processo estocástico** em janelas curtas. Degradação é
uma condição que muda lentamente; integrar dezenas de segundos é fisicamente
legítimo e estatisticamente necessário.

### Contraste: a via é trivialmente separável por amplitude

| Classe | *c*n | RMS do chassi médio [m/s²] | transmissibilidade média |
|---|---|---|---|
| A | 1 | 0,142 | 1,801 |
| B | 2 | 0,285 | 1,804 |
| C | 3 | 0,570 | 1,793 |
| D | 4 | 1,125 | 1,808 |

A RMS do chassi **dobra a cada classe**, exatamente como prevê a Equação (14)
(PSD 4× ⇒ amplitude 2×). Já a transmissibilidade é praticamente idêntica nas
quatro classes — é uma razão que cancela a amplitude de excitação por construção.

> **Consequência de projeto documentada.** Uma versão intermediária do pipeline
> restringiu as entradas do Estágio 1 apenas a razões adimensionais, na tentativa
> de ajudar o Estágio 2. O classificador de via colapsou para ≈25 % de acurácia
> (nível de acaso) porque perdeu justamente o único descritor separável. A classe
> ISO 8608 é **definida** pela amplitude da PSD, Equação (14); removê-la torna a
> tarefa insolúvel. Cada estágio deve receber a representação adequada à sua
> própria física: **amplitude** para a via, **forma espectral** para a degradação.

---

## 4.3 MFCC — Coeficientes Cepstrais em Escala Mel

### Justificativa

O MFCC é uma representação compacta do **envelope espectral**. Como a degradação
desloca e afina uma ressonância (Equações 7 e 8), é precisamente o tipo de
descritor adequado. A escolha também dialoga com Ott et al. (2025), que adotam
representação em frequência (FFT) pelo mesmo motivo, argumentando que agregar
conteúdo espectral ao longo do tempo destrói informação relevante à degradação.

### Pipeline de cálculo

Para cada quadro de 5 s do sinal de aceleração:

**(i) Remoção de nível e janelamento de Hann**

$$x_w[n] = \left(x[n] - \bar{x}\right)\,w[n],\qquad w[n] = 0{,}5\left[1-\cos\!\left(\frac{2\pi n}{N-1}\right)\right] \tag{26}$$

**(ii) Espectro de potência**

$$P[m] = \left| \sum_{n=0}^{N-1} x_w[n]\, e^{-j 2\pi m n / N} \right|^{2} \tag{27}$$

**(iii) Banco de filtros triangulares em escala mel**

$$E[i] = \sum_{m} H_i[m]\, P[m],\qquad i = 1,\dots,M \tag{28}$$

**(iv) Compressão logarítmica e DCT-II**

$$\text{MFCC}[j] = \sum_{i=1}^{M} \log\!\left(E[i] + \varepsilon\right)\cos\!\left[\frac{\pi j\,(i-0{,}5)}{M}\right],\qquad j = 0,\dots,9 \tag{29}$$

Retêm-se os **10 primeiros coeficientes**, conforme especificado. A DCT
descorrelaciona as energias de banda, concentrando a informação de envelope nos
primeiros coeficientes.

### Adaptação da escala mel à banda de vibração veicular

A escala mel padrão,

$$m(f) = 2595\,\log_{10}\!\left(1 + \frac{f}{700}\right)$$

é perceptual e praticamente **linear abaixo de 1 kHz**. Aplicada diretamente à
banda 0–500 Hz do sinal amostrado a 1 kHz, produziria um banco de filtros
quase uniformemente espaçado, desperdiçando resolução justamente na faixa
0–50 Hz onde reside toda a dinâmica veicular relevante.

A solução adotada é **reescalar o eixo de frequência** antes de aplicar a fórmula
mel, mapeando a banda de interesse *f* ∈ [0,5; 50] Hz sobre a banda de áudio
[0; 8000] Hz, com fator *s* = 8000/*f*max = 160:

$$m_{\text{adap}}(f) = 2595\,\log_{10}\!\left(1 + \frac{s\,f}{700}\right)$$

O resultado é um banco de filtros triangulares **aproximadamente log-espaçado**
sintonizado na faixa da dinâmica veicular — com resolução fina nas baixas
frequências (onde está o modo de corpo, ≈1,5 Hz) e progressivamente mais larga
nas altas (modo de roda, ≈10–12 Hz, e harmônicos). Trata-se de uma adaptação
documentada, e não de MFCC de áudio aplicado ingenuamente.

### Parametrização adotada

| Parâmetro | Símbolo | Valor | Justificativa |
|---|---|---|---|
| Banda de análise | [*f*min, *f*max] | 0,5 – 50 Hz | abaixo: deriva; acima: sem dinâmica relevante |
| Nº de filtros mel | *M* | 24 | |
| Nº de coeficientes | — | **10** | especificado no escopo |
| Duração do quadro | — | 5 s | Δ*f* = 0,2 Hz, resolve o deslocamento de 0,44 Hz |
| Passo entre quadros | — | 2,5 s | 50 % de sobreposição → 11 quadros/simulação |
| Sinais processados | — | chassi e assento | os dois acelerômetros disponíveis em campo |

### Agregação por simulação

Cada simulação gera 11 quadros × 10 coeficientes × 2 sinais. A agregação é feita
por **média e desvio-padrão** entre quadros:

$$\mu_j = \frac{1}{F}\sum_{f=1}^{F}\text{MFCC}_f[j], \qquad \sigma_j = \sqrt{\frac{1}{F}\sum_{f=1}^{F}\left(\text{MFCC}_f[j]-\mu_j\right)^{2}}$$

Total: 10 coef. × 2 estatísticas × 2 sinais = **40 features por simulação**.

A agregação é justificada pelo achado da Seção 4.2 (o sinal de degradação só
emerge integrando dezenas de segundos) e pela natureza lentamente variável da
degradação. O desvio-padrão é mantido porque carrega informação sobre a
estabilidade do envelope espectral ao longo do ensaio.

### Validação: o MFCC discrimina a degradação

Ensaio controlado — mesma via (A), mesma velocidade (60 km/h), **mesmo perfil de
estrada**, variando apenas a degradação:

| deg_pct | MFCC[0] | MFCC[4] |
|---|---|---|
| 100 % | 26,664 | 1,256 |
| 90 % | 26,358 | 1,369 |
| 80 % | 26,068 | 1,524 |
| 70 % | 25,796 | 1,726 |
| 60 % | 25,547 | 1,980 |
| 50 % | 25,334 | 2,300 |

Correlação de cada coeficiente com `deg_pct`:

| Coef. | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| *r* | **+0,998** | +0,787 | −0,917 | −0,789 | −0,984 | −0,997 | −0,995 | **−0,999** | −0,978 | −0,997 |

Contra |*r*| ≈ 0,15 das features estatísticas na mesma comparação — **melhora de
quase uma ordem de grandeza**, e com dependência monotônica. Esta é a evidência
central que justifica a adoção do MFCC.

---

## 4.4 Síntese comparativa das representações

| Representação | Dimensão | O que captura | \|*r*\| com deg_pct | Adequada a |
|---|---|---|---|---|
| Estatísticas de janela (1 s) | 6 | amplitude e forma de onda | 0,15 | classe da via |
| Estatísticas agregadas (30 s) | 12 | amplitude média do ensaio | 0,88 | degradação (parcial) |
| **MFCC agregado (30 s)** | **40** | **envelope espectral** | **até 0,999** | **degradação** |

---

## 4.5 Evidência visual: por que o espectro e não o tempo

> Reprodução: `01_CODIGO/analise/Figuras_Espectro_MFCC.py`

As Figuras 13 e 14 usam a **campanha B (fase fixa)**: a mesma realização de via
nos seis graus de degradação. Qualquer diferença observada vem, portanto, da
suspensão — não da estrada. Caso: pista C, 80 km/h, acelerômetro do assento.

### 4.5.1 A degradação quase não muda a intensidade da vibração

![Espectro e degradação](../03_RESULTADOS/figuras/fig13_espectro_degradacao.png)

| Saúde | RMS [m/s²] | Frequência de pico [Hz] | Centroide espectral [Hz] |
|---|---|---|---|
| 100 % | 1,3281 | 1,80 | 1,685 |
| 90 % | 1,3171 | 1,80 | 1,644 |
| 80 % | 1,3044 | 1,80 | 1,595 |
| 70 % | 1,2934 | 1,80 | 1,536 |
| 60 % | 1,2873 | 1,20 | 1,471 |
| 50 % | 1,2873 | 1,20 | 1,398 |

Três leituras, e as três importam:

**O RMS é cego e ainda por cima satura.** Entre 100 % e 50 % de saúde ele cai
**3,1 %** — e os casos de 60 % e 50 % produzem o *mesmo* valor (1,2873). Nenhum
classificador separa duas classes que compartilham o valor da feature. É a
explicação mecanicista do |*r*| ≈ 0,15 da Seção 4.2: não é ruído nem falta de
dados, é a grandeza que não carrega a informação.

**A frequência de pico é descontínua.** Ela assume apenas **dois valores** em
seis níveis de degradação (1,80 e 1,20 Hz). O motivo está no painel (b): não há
um pico que desliza suavemente — existem **dois modos** do corpo do veículo, um
em ≈1,2 Hz e outro em ≈1,8 Hz, e a degradação faz a energia **migrar** de um
para o outro. O `argmax` salta no instante em que a ordem se inverte, o que
torna a "frequência de pico" uma feature ruim apesar de intuitiva.

**O centroide espectral é contínuo e monotônico.** Cai **17,0 %**, mais de cinco
vezes a variação do RMS, sem saturar e sem saltos — porque acompanha a migração
de energia em vez de rastrear um máximo isolado.

A conclusão de projeto: a informação de degradação está na **distribuição** da
energia ao longo da frequência, não na energia total. Uma representação que
descreva o **envelope espectral** — exatamente o que o MFCC faz — é a escolha
indicada; qualquer descritor de amplitude no tempo é estruturalmente inadequado.

Isso também explica por que a degradação em *uma* roda tem efeito tão pronunciado:
ela quebra a simetria do veículo, separando modos que no caso nominal estavam
próximos. Ver Equações (7) e (8).

### 4.5.2 Da FFT ao MFCC

![Pipeline MFCC](../03_RESULTADOS/figuras/fig14_pipeline_mfcc.png)

Os quatro estágios da compressão de 2 501 raias espectrais a 10 coeficientes:

**(a) O banco mel concentra resolução onde está o diagnóstico.** Os filtros têm
**1,0 Hz** de largura na banda do modo do corpo e **9,5 Hz** na banda dos
harmônicos de roda — uma razão de **9×**. O joelho da escala mel reescalada
(Seção 4.3) cai em 6,25 Hz, de modo que abaixo disso o espaçamento é
quase-linear e acima torna-se logarítmico. O resultado é que **8 dos 24 filtros
(33 %) cobrem a faixa 0,5–6,25 Hz**, que representa apenas **12 %** da banda em
frequência linear — uma concentração de resolução de ≈2,9× justamente onde a
degradação atua.

**(b) As log-energias já contêm a separação**, com a maior diferença entre 100 %
e 50 % na banda de **4,3 Hz**.

**(c) e (d) Onde a separação de fato está.** No painel (c) os coeficientes
absolutos das três degradações parecem idênticos: *c*₀ e *c*₁ dominam a escala
por serem energia total e inclinação global do espectro. O painel (d) mostra a
diferença face ao nominal, e é ela que o modelo usa — uma assinatura **ordenada
e monotônica**: 70 % desvia menos, 50 % desvia mais, no mesmo sentido, em quase
todos os coeficientes. *c*₀ cai (−1,53: menos energia total) enquanto *c*₃ a
*c*₉ sobem (a energia se redistribui para as bandas baixas).

Essa monotonicidade é o que torna a **regressão** (Seção 12) a formulação
adequada, e o que explica por que o modelo interpola corretamente em graus nunca
vistos (Seção 14.4): a relação entre degradação e coeficientes é suave, não uma
tabela de casos.
