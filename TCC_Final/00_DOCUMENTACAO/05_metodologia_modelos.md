# 05 — Metodologia: Modelos de Aprendizado de Máquina e Funções de Perda

> Equações numeradas de (30) a (43).
> Implementação: `01_CODIGO/modelos/`.

---

## 5.1 Arquitetura geral em dois estágios

```
                 ┌──────────────────────────────────────────┐
 features   ────▶│ ESTÁGIO 1 — classificação da via         │──▶ pista_cn ∈ {A,B,C,D}
 (amplitude)     │ LSTM, 4 classes                          │
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
 MFCC       ────▶│ ESTÁGIO 2 — estimativa da degradação     │──▶ deg_pct ∈ [50, 100] %
 (espectral)     │ Ridge (regressão) — modelo final          │
                 └──────────────────────────────────────────┘
```

A separação é justificada fisicamente: a amplitude da vibração depende
simultaneamente da via e da degradação; sem identificar a via, os efeitos não se
separam. Cada estágio recebe a representação adequada à sua física
(`04_metodologia_features.md`, Seção 4.2).

**Teacher forcing.** No treino do Estágio 2 usa-se o rótulo real de `pista_cn`,
evitando que erros do Estágio 1 contaminem o gradiente. Na inferência, avalia-se
em cascata com `pista_cn` predito. Como o Estágio 1 atinge ≈99 % de acurácia, a
propagação de erro é desprezível (ΔRMSE medido ≈ 0).

---

## 5.2 Normalização

Todas as entradas são normalizadas com estatísticas **ajustadas exclusivamente no
conjunto de treino**, evitando vazamento. Usou-se MinMax para [−1, 1]

$$\tilde{x} = 2\,\frac{x - x_{\min}}{x_{\max} - x_{\min}} - 1 \tag{30}$$

equivalente ao `mapminmax` do MATLAB (compatibilidade com a referência NARX), e
padronização *z*-score no pipeline PINN

$$\tilde{x} = \frac{x - \mu_{\text{treino}}}{\sigma_{\text{treino}}} \tag{31}$$

---

## 5.3 Modelos avaliados

### (a) NARX — rede com atraso em derivação

Reprodução em PyTorch da referência MATLAB (`myNeuralNetworkFunction.m`). Cada
amostra concatena o instante atual e *d* = 2 atrasos:

$$\mathbf{z}_t = \left[\mathbf{x}_t,\;\mathbf{x}_{t-1},\;\mathbf{x}_{t-2}\right] \tag{32}$$

$$\hat{y} = \mathbf{W}_2\,\tanh\!\left(\mathbf{W}_1 \mathbf{z}_t + \mathbf{b}_1\right) + \mathbf{b}_2 \tag{33}$$

10 neurônios ocultos (tanh ≡ `tansig`) no classificador; 32 no regressor. Bordas
preenchidas com zeros (≡ `Xi = zeros`).

### (b) LSTM

Sequências de janelas consecutivas dentro de uma mesma simulação (simulações
nunca se misturam numa sequência). A célula LSTM segue a formulação padrão:

$$\begin{aligned}
\mathbf{f}_t &= \sigma(\mathbf{W}_f[\mathbf{h}_{t-1},\mathbf{x}_t]+\mathbf{b}_f) \\
\mathbf{i}_t &= \sigma(\mathbf{W}_i[\mathbf{h}_{t-1},\mathbf{x}_t]+\mathbf{b}_i) \\
\mathbf{o}_t &= \sigma(\mathbf{W}_o[\mathbf{h}_{t-1},\mathbf{x}_t]+\mathbf{b}_o) \\
\mathbf{c}_t &= \mathbf{f}_t \odot \mathbf{c}_{t-1} + \mathbf{i}_t \odot \tanh(\mathbf{W}_c[\mathbf{h}_{t-1},\mathbf{x}_t]+\mathbf{b}_c) \\
\mathbf{h}_t &= \mathbf{o}_t \odot \tanh(\mathbf{c}_t)
\end{aligned} \tag{34}$$

A predição usa o estado oculto do **último** instante, **h**_T. Configuração:
2 camadas, 32 unidades, dropout 0,2.

### (c) Ridge com estrutura ordinal

Regressão linear regularizada tratando `deg_pct` como alvo **contínuo**:

$$\hat{\boldsymbol{\beta}} = \arg\min_{\boldsymbol{\beta}} \left\{ \left\| \mathbf{y} - \mathbf{X}\boldsymbol{\beta} \right\|_2^2 + \lambda \left\| \boldsymbol{\beta} \right\|_2^2 \right\} \tag{35}$$

seguida de projeção na classe mais próxima:

$$\hat{y}_{\text{classe}} = \arg\min_{k \in \{50,\dots,100\}} \left| k - \mathbf{x}^{\mathsf T}\hat{\boldsymbol{\beta}} \right| \tag{36}$$

Tratar o alvo como contínuo explora a ordinalidade "de graça": a suavidade da
regressão generaliza para classes vizinhas mesmo com poucos dados. Inclui termos
de interação via × velocidade e *V*², necessários porque a amplitude não escala
linearmente com a velocidade.

### (d) PINN — encoder com duas cabeças

Encoder MLP compartilhado com duas cabeças:

```
MFCC(40) + V + V² + via(one-hot)  →  Linear(64) → ReLU → Dropout(0,3)
                                  →  Linear(32) → ReLU → Dropout(0,3)  =  embedding c
                                        ├── cabeça de classe:  Linear(32 → 6)
                                        └── cabeça física:     Linear(32 → 1)  ⇒ ŝ ≈ √d
```

### (e) Ridge sobre MFCC — **modelo final do Estágio 2**

Regressão linear regularizada, Equação (35), com `deg_pct` como alvo **contínuo**
e as mesmas 40 features MFCC + velocidade (linear e quadrática) + via (one-hot).
A classe discreta, quando desejada, sai por arredondamento ao nível mais próximo
da grade, Equação (36).

Escolhida como modelo final por superar amplamente a PINN com features idênticas
e mesmo split (erro de 0,96 contra 3,60 p.p. na grade de 10 pp — Seção 6.4-d de
`06_resultados_e_validacao.md`). A justificativa é de **viés indutivo**: a
relação MFCC → degradação é suave e quase monotônica (|r| até 0,999), de modo que
uma regressão regularizada aproveita essa estrutura diretamente, enquanto uma
classificação em N classes independentes a descarta e precisa aprender N−1
fronteiras de decisão a partir de dados limitados.

Implementação: `01_CODIGO/modelos/Regressao_Degradacao_Pipeline.py`.

---

## 5.4 Funções de perda

### (a) Entropia cruzada (tarefa principal)

$$\mathcal{L}_{\text{CE}} = -\frac{1}{B}\sum_{b=1}^{B}\log p_{b,y_b},\qquad p_{b,k} = \frac{e^{z_{b,k}}}{\sum_{j} e^{z_{b,j}}} \tag{37}$$

### (b) Perda ordinal

A entropia cruzada trata as 6 classes como independentes: prever 90 % quando o
real é 100 % custa o mesmo que prever 50 %. Como os níveis são **ordinais
crescentes**, adiciona-se uma penalidade proporcional à distância ordinal,
calculada como valor esperado sob a distribuição predita (diferenciável, e
utiliza toda a distribuição, não apenas o *argmax*):

$$\mathcal{L}_{\text{ord}} = \frac{1}{B}\sum_{b=1}^{B}\;\sum_{k=0}^{K-1} p_{b,k}\left[\underbrace{\frac{\left|k-y_b\right|}{K-1}}_{\text{linear}} + \underbrace{\left(\frac{k-y_b}{K-1}\right)^{2}}_{\text{quadrático}}\right] \tag{38}$$

- O termo **linear** fornece gradiente suave para erros de classe vizinha — não
  pune excessivamente quem "quase acertou a ordem".
- O termo **quadrático** cresce rapidamente, penalizando de forma muito mais
  severa predições ordinalmente discrepantes (errar por 4 classes custa ≈5× errar
  por 2).
- Os dois são **somados**, combinando os dois regimes de penalização.

**A normalização por (*K*−1) é essencial.** Sem ela, o custo atinge
|5| + 25 = 30 contra uma entropia cruzada de ≈1,8; o termo ordinal domina a perda
total e o modelo passa a *hedgear* nas classes centrais — minimizar distância
esperada favorece prever a média. Efeito medido na primeira implementação: F1
caiu de 0,478 para 0,411 e **o próprio erro ordinal piorou** (0,722 → 0,785).
Normalizada, ℒ_ord ∈ [0, 2], mesma ordem de grandeza da entropia cruzada.

### (c) Termos physics-informed

**Cabeça auxiliar física.** A partir do embedding compartilhado, a rede prevê o
fator modal *s* = √*d*, grandeza que de fato governa o espectro pelas
Equações (7) e (8) — e não uma simples recodificação do rótulo:

$$\mathcal{L}_{\text{phys}} = \frac{1}{B}\sum_{b=1}^{B}\left(\hat{s}_b - \sqrt{d_b}\right)^{2} \tag{39}$$

**Resíduo de consistência física.** No espírito do resíduo de EDP de uma PINN,
impõe-se que a degradação esperada sob a distribuição predita, convertida ao
fator modal, concorde com a estimativa da cabeça física:

$$\mathbb{E}_p[\text{deg}]_b = \sum_{k=0}^{K-1} p_{b,k}\,\text{deg}_k \tag{40}$$

$$\mathcal{L}_{\text{res}} = \frac{1}{B}\sum_{b=1}^{B}\left(\sqrt{\frac{\mathbb{E}_p[\text{deg}]_b}{100}} - \hat{s}_b\right)^{2} \tag{41}$$

O termo amarra a saída **discreta** do classificador à **lei física contínua**: se
o classificador distribui probabilidade de forma incoerente com o estado físico
estimado a partir do espectro, o resíduo cresce.

### (d) Perda total

$$\boxed{\;\mathcal{L} = \mathcal{L}_{\text{CE}} + \lambda_{\text{ord}}\,\mathcal{L}_{\text{ord}} + \lambda_{\text{phys}}\,\mathcal{L}_{\text{phys}} + \lambda_{\text{res}}\,\mathcal{L}_{\text{res}}\;} \tag{42}$$

Os pesos *λ* são obtidos por varredura em duas etapas, selecionados pelo F1 macro
de **validação** (nunca de teste): (i) varre-se *λ*_ord ∈ {0; 0,1; 0,3; 0,6; 1,0}
com termos físicos desligados; (ii) fixado o melhor *λ*_ord, varrem-se
*λ*_phys ∈ {0,1; 0,3} e *λ*_res ∈ {0,05; 0,2}.

---

## 5.5 Treinamento

| Item | Configuração |
|---|---|
| Otimizador | Adam, *lr* = 10⁻³, *weight decay* = 10⁻⁴ |
| Agendador | ReduceLROnPlateau (fator 0,5; paciência 15) |
| Recorte de gradiente | norma máxima 1,0 |
| Lote | 64 |
| Épocas máximas | 400 (PINN) / 500 (LSTM, NARX) |
| Parada antecipada | paciência 50, monitorando **F1 macro de validação** |
| Semente | 42 (mais 43 e 44 nas repetições) |

Monitorar F1 macro — e não a perda — para parada antecipada e seleção de
checkpoint alinha o critério de seleção à métrica de interesse, evitando
selecionar modelos que minimizam a perda composta às custas do desempenho de
classificação.

Checkpoints são gravados de forma atômica (arquivo temporário + `replace`),
prática adotada após falhas de escrita concorrente em sistema de arquivos
sincronizado.

---

## 5.6 Métricas de avaliação

Para classificação, com *TP*, *FP*, *FN* por classe:

$$\text{precisão}_k = \frac{TP_k}{TP_k + FP_k},\qquad \text{recall}_k = \frac{TP_k}{TP_k + FN_k}$$

$$F1_k = 2\,\frac{\text{precisão}_k \cdot \text{recall}_k}{\text{precisão}_k + \text{recall}_k}, \qquad F1_{\text{macro}} = \frac{1}{K}\sum_{k=1}^{K} F1_k \tag{43}$$

O **F1 macro** é a métrica principal por dar peso igual a todas as classes,
independentemente de frequência — relevante mesmo com classes balanceadas, pois
penaliza modelos que ignoram classes difíceis (as centrais, no caso ordinal).

Duas métricas específicas do caráter ordinal complementam a avaliação:

$$\text{acurácia tolerante} = \frac{1}{N}\sum_{i=1}^{N}\mathbb{1}\!\left[\left|\hat{y}_i - y_i\right| \le 1\right]$$

$$\text{erro ordinal médio} = \frac{1}{N}\sum_{i=1}^{N}\left|\hat{y}_i - y_i\right|$$

ambas em unidades de **índice de classe**. Elas medem a qualidade da *ordenação*,
que é o objetivo declarado — confundir 90 % com 100 % é operacionalmente muito
menos grave que confundir 50 % com 100 %.

Para regressão (modelos iniciais): RMSE, MAE e *R*².
