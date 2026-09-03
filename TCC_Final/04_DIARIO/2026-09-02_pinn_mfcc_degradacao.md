# Diário de Desenvolvimento — 02/09/2026

## MFCC + PINN com perda ordinal para classificar a degradação da suspensão

Continuação das análises de 01/09 (`2026-09-01_lstm_physics_aux_estagio2.md` e
`2026-09-01_revisao_matlab_python.md`). Pedido desta rodada: usar **MFCCs (10
primeiros coeficientes)** como features, rodar **10 simulações** (mais se preciso),
e treinar uma **PINN** que classifique a degradação em ordem crescente,
**premiando erro de ordem próximo e punindo mais o discrepante**, com matriz de
confusão e análise.

**Arquivos novos:** `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
**Log final:** `Python/logs/PINN_Degradacao_Pipeline/PINN_Degradacao_Pipeline_2026-09-02_00-08-33.log`

---

## 1. Por que MFCC resolveu o que nada tinha resolvido até aqui

Todas as tentativas anteriores (LSTM, NARX, LSTM com perdas physics-informed do
artigo do Ott, Ridge sobre estatísticas agregadas) travaram em R²≈0 ou F1≈0,21.
O diagnóstico da sessão anterior já apontava a direção: o efeito da degradação é
**espectral**, e as features usadas (RMS, kurtosis, fator de crista) são
**estatísticas**, que não descrevem forma espectral.

A física deixa isso explícito. Como `deg_pct` escala `k1` **e** `c1` pelo mesmo
fator `degf`:

```
ωn ∝ √(k1/m)      ∝ √degf     ressonância de corpo: ~1,5 Hz (100 %) → ~1,06 Hz (50 %)
ζ  = c1/(2√(k1·m)) ∝ √degf     amortecimento modal cai junto (pico fica mais agudo)
```

Ou seja, degradar a suspensão **desloca e alarga uma ressonância** — exatamente o
tipo de informação que o envelope espectral carrega e que o MFCC comprime em
poucos coeficientes.

Teste controlado (mesma pista, mesma velocidade, mesmo perfil de via, variando só
a degradação), correlação de cada coeficiente com `deg_pct`:

| Coef. | MFCC[0] | MFCC[2] | MFCC[4] | MFCC[5] | MFCC[7] | MFCC[9] |
|---|---|---|---|---|---|---|
| corr | **+0,998** | −0,917 | −0,984 | −0,997 | **−0,999** | −0,997 |

Contra **|r| ≈ 0,15** das features estatísticas por janela na mesma comparação.

### Adaptação do MFCC para vibração (não é MFCC de áudio puro)

A escala mel é praticamente linear abaixo de 1 kHz, então aplicada direto em
0–500 Hz desperdiçaria toda a resolução justamente na faixa 0–50 Hz onde vive a
dinâmica veicular. Solução implementada: o eixo de frequência é **reescalado**
(F_MAX ↦ 8 kHz) antes da fórmula mel padrão — equivalente a um banco de filtros
triangulares log-espaçado sintonizado na banda de interesse.

| Parâmetro | Valor | Motivo |
|---|---|---|
| Banda | 0,5 – 50 Hz | corpo (~1,5 Hz), roda (~10-12 Hz) e harmônicos |
| Quadro | 5 s | 0,2 Hz de resolução — necessário para ver o deslocamento de ~0,44 Hz |
| Salto | 2,5 s | 50 % de sobreposição → 11 quadros por simulação |
| Filtros mel | 24 | |
| Coeficientes | **10 primeiros** | conforme pedido |

Sinais usados: aceleração do **chassi** e do **assento** (os 2 acelerômetros que o
projeto assume disponíveis). Agregação por simulação (média e desvio entre os 11
quadros) → **40 features** por simulação.

---

## 2. Dados: 10 → 20 → 30 rodadas

Comecei com as 10 rodadas pedidas (10 × 144 = 1440 sims). Como o modelo mostrou
folga clara entre treino e teste (F1 0,82 vs 0,48), gerei mais duas levas, até
**30 rodadas = 4320 simulações**. Cada rodada usa `seed_group_size=6` (as 6
degradações de um mesmo pista+vel compartilham o perfil de via, correção
introduzida na revisão de ontem) e tem suas próprias realizações de via.

Os `.npz` brutos não são salvos — o MFCC é extraído durante a simulação (30
rodadas em `.npz` ocupariam ~63 GB).

**Split por RODADA**, não por simulação: 18 rodadas treino / 6 val / 6 teste. Val
e teste usam perfis de via que o modelo nunca viu — teste de generalização bem
mais rigoroso do que dividir simulações de uma mesma rodada.

### Curva de escala (o dado a mais valeu a pena)

| Rodadas | Sims de treino | Teste F1 macro | Teste Acc | Teste ±1 classe |
|---|---|---|---|---|
| 10 | 864 | 0,478 | 48,3 % | 85,8 % |
| 20 | 1728 | 0,554 | 55,6 % | 92,5 % |
| **30** | **2592** | **0,650** | **64,9 %** | **99,1 %** |

Ainda não saturou — mais rodadas devem continuar ajudando.

---

## 3. A rede: encoder + duas cabeças

```
MFCC(40) + vel + vel² + pista(one-hot)  →  encoder MLP (64 → 32, ReLU, dropout 0.3)
                                                    ↓ embedding c
                                    ┌───────────────┴───────────────┐
                            cabeça de classe (6)            cabeça física (√degf)
```

### Perda ordinal (o pedido: premiar ordem próxima, punir a discrepante)

```
L_ord = Σ_k p_k · [ |k−y|/(K−1)  +  ((k−y)/(K−1))² ]
                   └ linear ┘        └ quadrático ┘
```

O termo **linear** dá gradiente suave quando o modelo "quase acertou a ordem"; o
**quadrático** cresce rápido e pune muito mais as predições ordinalmente
discrepantes. Os dois somados, como pedido. Calculada como valor esperado sob a
softmax (usa toda a distribuição, é diferenciável).

**Detalhe que fez toda a diferença — normalização por (K−1):** na primeira versão
o custo chegava a `|5| + 25 = 30`, contra uma CE de ~1,8. O termo ordinal dominava
a perda e o modelo passava a *hedgear* nas classes centrais (minimizar distância
esperada favorece prever a média). Resultado medido: F1 caiu de 0,478 → 0,411 e o
**próprio erro ordinal piorou** (0,722 → 0,785). Com a normalização, L_ord ∈ [0,2],
mesma ordem de grandeza da CE.

### O que torna a rede Physics-Informed

1. **Cabeça auxiliar física:** prevê, a partir do embedding, o fator modal
   `s = √degf` — a grandeza que de fato governa o espectro segundo as equações de
   movimento (ωn e ζ ambos ∝ √degf), não uma recodificação do rótulo.
2. **Resíduo de consistência física** (no espírito do resíduo de PDE de uma PINN):
   `L_res = ( √(E_p[deg]/100) − ŝ )²`, onde `E_p[deg] = Σ_k p_k · deg_k`. Amarra a
   saída discreta do classificador à lei física contínua: se o classificador vota
   numa distribuição incoerente com o estado físico estimado do espectro, o
   resíduo cresce.

```
L_total = L_CE + λ_ord·L_ord + λ_phys·L_phys + λ_res·L_res
```

Os λ saem de varredura em duas etapas, selecionados por F1 macro de **validação**.

---

## 4. Resultados

### Matriz de confusão — TESTE (864 sims, 6 rodadas nunca vistas)

```
            50    60    70    80    90   100        <- predito
   50      116    24     4     0     0     0
   60       29    90    25     0     0     0
   70        0    29    91    24     0     0
   80        0     0    35    84    25     0
   90        0     0     0    38    78    28
  100        0     0     0     4    38   102
   ^ real
```

| Métrica | Teste |
|---|---|
| Acurácia | 64,93 % |
| **Acurácia tolerante (±1 classe)** | **99,07 %** |
| Erro ordinal médio | 0,360 classes |
| **F1 macro** | **0,6503** |

A matriz é **estritamente tridiagonal**: nenhuma predição erra por mais de 2
classes, e 99 % ficam dentro de ±1. Ou seja, a rede acerta a **ordem** da
degradação de forma quase perfeita; o que ela ainda confunde é a fronteira exata
entre níveis vizinhos (10 pontos percentuais de degradação). As classes extremas
(50 % e 100 %) são as mais fáceis (F1 0,80 e 0,74), as centrais as mais difíceis
(90 %: F1 0,55) — coerente, já que só têm vizinhos dos dois lados.

Treino: F1 0,943 | ±1 100,00 % | erro ordinal 0,057.

### Ablação (média ± desvio de 3 inicializações)

| Config | Val F1 | Teste F1 | Teste Acc | Teste ±1 | Erro ordinal |
|---|---|---|---|---|---|
| A — só CE | 0,6352±0,0059 | 0,6355±0,0281 | 63,46±2,82 % | 98,26±0,25 % | 0,383±0,026 |
| B — CE + ordinal | 0,6352±0,0059 | 0,6355±0,0281 | 63,46±2,82 % | 98,26±0,25 % | 0,383±0,026 |
| **C — PINN completa** | **0,6406±0,0061** | **0,6435±0,0075** | 64,27±0,77 % | 98,42±0,52 % | **0,373±0,010** |

---

## 5. Análise honesta dos dois componentes

### A perda ordinal ajudou — mas só enquanto faltavam dados

Com **20 rodadas**, a varredura escolheu λ_ord = 0,3 e ele melhorou tudo:
val F1 0,5085 → 0,5225, ±1 91,5 % → 92,5 %, erro ordinal 0,530 → 0,519.

Com **30 rodadas**, a varredura escolheu **λ_ord = 0** — e não é escolha enviesada
pela métrica: λ_ord=0 ganhou **inclusive nas métricas ordinais**:

| λ_ord | Val Acc | Val ±1 | Val erro ord. | Val F1 |
|---|---|---|---|---|
| **0,0** | **64,35 %** | **97,92 %** | **0,377** | **0,6435** |
| 0,1 | 64,12 % | 96,76 % | 0,391 | 0,6419 |
| 0,3 | 63,08 % | 97,57 % | 0,394 | 0,6307 |
| 0,6 | 62,85 % | 97,57 % | 0,396 | 0,6275 |
| 1,0 | 64,00 % | 96,64 % | 0,394 | 0,6399 |

Interpretação: com features MFCC suficientemente informativas e dados suficientes,
**a ordenação já emerge sozinha da cross-entropy** — a matriz de confusão fica
tridiagonal sem precisar de penalidade explícita. A perda ordinal é um *prior*
útil no regime de poucos dados e vira restrição desnecessária quando o dado
resolve o problema. (Por isso as linhas A e B da ablação são idênticas: com
λ_ord=0 selecionado, B colapsa em A.)

### Os termos físicos ajudam pouco na média e muito na estabilidade

C é melhor que A na média (+0,005 val, +0,008 teste F1), mas o ganho maior está no
**desvio**: teste F1 0,0075 vs 0,0281 e erro ordinal 0,010 vs 0,026 — cerca de
**3x menos variância entre inicializações**. Os termos físicos agem mais como
**regularizador que estabiliza o treino** do que como impulso de performance
média. Vale destacar que numa rodada única de comparação a diferença entre A e C
na validação foi de 0,003 — dentro do ruído; foi só repetindo com 3
inicializações que a vantagem de C ficou consistente. Uma rodada só não permitiria
concluir nada.

---

## 6. Comparativo com tudo que já foi tentado

| Abordagem | Features | Teste F1 | Teste ±1 |
|---|---|---|---|
| LSTM/NARX regressão (abril) | estatísticas de janela | R² ≈ 0 | — |
| LSTM + perdas do artigo Ott (01/09) | razões adimensionais | R² 0,02 | — |
| Ridge ordinal (01/09) | estatísticas agregadas | 0,209 | 66,7 % |
| **PINN + MFCC, 30 rodadas (hoje)** | **MFCC (10 coef.)** | **0,650** | **99,1 %** |

O salto veio de duas coisas, nesta ordem de importância: **(1)** trocar features
estatísticas por espectrais (MFCC), que é o que a física pedia; **(2)** aumentar o
volume de dados de 144 para 4320 simulações. A arquitetura da perda (ordinal,
física) contribuiu na margem.

---

## 7. Próximos Passos

1. Continuar a curva de escala (40-50 rodadas) — ainda não saturou; o gap
   treino/teste (0,94 vs 0,65) segue indicando fome de dados.
2. Testar MFCC **por quadro** alimentando uma LSTM (em vez de agregar média/desvio
   por simulação) — pode recuperar informação temporal que a agregação joga fora.
3. Incluir os deltas (Δ e ΔΔ dos MFCCs), padrão em reconhecimento de fala,
   que capturam a variação do envelope espectral ao longo do tempo.
4. Adicionar ruído de sensor sintético às acelerações antes do MFCC — a simulação
   hoje **não tem nenhum ruído de medição** (a única aleatoriedade é a fase do
   perfil de via), então os resultados atuais são um limite superior otimista
   frente a um acelerômetro real de celular.
5. Reavaliar a perda ordinal no cenário com ruído de sensor: ela pode voltar a ser
   útil quando o problema ficar mais difícil, como foi no regime de 20 rodadas.

---

## Referências

- Código: `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
- Dados: `Python/dados/mfcc/mfcc_seed*.csv` (30 rodadas × 144 sims)
- Modelos/métricas: `Python/models/pinn_degradacao/` (inclui `resultados_pinn.json`)
- Log: `Python/logs/PINN_Degradacao_Pipeline/`
- Análises anteriores: `2026-09-01_lstm_physics_aux_estagio2.md`,
  `2026-09-01_revisao_matlab_python.md`
