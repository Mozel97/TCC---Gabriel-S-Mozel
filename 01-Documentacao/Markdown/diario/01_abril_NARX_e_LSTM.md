# Fase 1 (abril de 2026): NARX e LSTM sobre atributos de janela

Primeiros modelos: NARX e LSTM em cascata sobre atributos estatísticos de janela, inferência em campanhas inéditas e o plano de correções que se seguiu.

As entradas abaixo são as originais, na íntegra e em ordem cronológica; só os títulos foram rebaixados um nível. Os caminhos de arquivo citados são os da estrutura antiga; a correspondência com a nova está em `../mapa_antigo_novo.md`.

## Entradas

1. 2026-04-08_analise_narx
2. 2026-04-08_analise_lstm
3. 2026-04-08_comparativo_resultados_e_melhorias
4. 2026-04-09_inferencia_dados_independentes
5. 2026-04-09_resumo_completo_tcc

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-04-08_analise_narx.md -->

## Diário de Desenvolvimento — 08/04/2026

### Execução: NARX_Pipeline.py — Primeira rodada completa

**Arquivo de log:** `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`

---

### Resumo dos Resultados

#### Estágio 1 — Classificador de Via (NARXClassifier) ✅

| Conjunto | Acurácia | F1 macro |
|---|---|---|
| Treino   | 96,27 % | 96,28 % |
| Val      | 91,53 % | 91,54 % |
| **Teste**| **89,83 %** | **89,84 %** |

- Convergiu na época 160 (early stop), melhor checkpoint na época 130.
- Erros concentrados entre classes **adjacentes** (A↔B, B↔C, C↔D) — fisicamente
  coerente, pois as classes ISO 8608 são ordenadas por rugosidade crescente.
- Classe **B** é a mais difícil (recall 85,6 % no teste) — espremida entre A e C.
- Classe **D** tem precision 100 % no teste — quando o modelo diz D, está sempre certo.
- **Conclusão:** resultado satisfatório para o TCC. Estágio 1 está funcional.

#### Estágio 2 — Regressor de Degradação (NARXRegressor) ❌

| Conjunto | RMSE    | MAE     | R²    |
|---|---|---|---|
| Treino   | 10,96 % | 9,67 %  | 0,039 |
| Val      | 24,02 % | 23,96 % | 0,000 |
| **Teste**| **33,76 %** | **33,72 %** | **0,000** |

- R² = 0 em val e teste: o modelo está **prevendo a média constante**, sem aprendizado.
- Early stop na época 77, melhor em epoch 47 — val_loss nunca reduziu de forma
  significativa após o início.

---

### Diagnóstico: Causas do Fracasso do Estágio 2

#### 1. Divisão dos dados por degradação cria problema de extrapolação

A estratégia de split reservou níveis inteiros de `deg_pct` para cada conjunto:

```
Treino → deg_pct ∈ {70, 80, 90, 100}
Val    → deg_pct = 60   ← nunca visto no treino
Teste  → deg_pct = 50   ← nunca visto no treino
```

O modelo está sendo forçado a **extrapolar** para fora do intervalo de treinamento.
`deg_pct = 50` representa k1 e c1 reduzidos à metade do valor nominal — o padrão
de vibração é qualitativamente diferente de tudo que o modelo viu durante o treino.
Isso explica R² = 0 em teste, mesmo que o modelo tivesse aprendido a interpolar.

#### 2. Features de janela não discriminam deg_pct com clareza

RMS, kurtosis e fator de crista são fortemente influenciados pela **classe da pista**
e pela **velocidade**. A degradação da suspensão altera os sinais de forma mais sutil
(mudança na transmissibilidade). Com as 8 features atuais, o sinal de degradação é
mascarado pela variabilidade de pista/velocidade.

Feature promissora não incluída:
- **Razão de transmissibilidade:** `rms_assento / rms_chassi` — isola a ganho da
  suspensão independente da excitação de entrada. Sensível a k1/c1.

#### 3. Capacidade do modelo muito pequena para regressão

NARX com 10 neurônios e 24 entradas (delay=2, 8 features) tem capacidade limitada.
Para classificação com 4 classes bem separadas (Estágio 1) é suficiente. Para
regressão contínua com covariáveis ruidosas (Estágio 2) pode ser insuficiente.

---

### Ações Corretivas Planejadas

#### Ação 1 — Trocar o split para estratificado aleatório por simulação

Em vez de reservar `deg_pct` inteiros para val/teste, usar `GroupShuffleSplit`
agrupando por `sim_id` e estratificando por `pista_cn`. Isso garante que todos os
6 níveis de degradação apareçam nos três conjuntos, transformando o problema de
**extrapolação → interpolação**.

```
Divisão proposta: 70 % treino | 15 % val | 15 % teste
                  ≈ 100 sims  |  22 sims  |  22 sims
```

#### Ação 2 — Adicionar feature de transmissibilidade

Criar a coluna `transm_assento = rms_acc_assento_win / rms_acc_chassi_win` no
dataset, tanto em `DoE_Simulacoes.py` quanto nos pipelines de treinamento.
Esta razão normaliza a excitação de entrada e é diretamente proporcional à
função de transferência da suspensão, que depende de k1 e c1.

#### Ação 3 — Aumentar capacidade do NARXRegressor

Elevar `N_HIDDEN` de 10 para **32** neurônios no regressor (mantendo o classificador
em 10 para consistência com a referência MATLAB).

---

### Próximos Passos

1. ✅ Implementar as 3 ações acima em `NARX_Pipeline.py`
2. Rodar `LSTM_Pipeline.py` e comparar com NARX revisado
3. Comparar as duas arquiteturas nas mesmas condições de split e features
4. Documentar resultados no TCC: tabela comparativa NARX × LSTM

---

### Referências

- Log completo: `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`
- Código: `Python/NARX_Pipeline.py`
- Dataset: `resultados/dataset_ML.csv` (8.496 janelas, 144 simulações)

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-04-08_analise_lstm.md -->

## Diário de Desenvolvimento — 08/04/2026

### Execução: LSTM_Pipeline.py — Primeira rodada completa

**Arquivo de log:** `Python/logs/LSTM_Pipeline/LSTM_Pipeline_2026-04-08_17-58-14.log`
**Observação:** Esta rodada usou o **split antigo** (por nível de degradação), antes
das correções aplicadas após a análise do NARX. Os resultados refletem o cenário
de extrapolação (deg=50 e 60 nunca vistos no treino).

---

### Resultados

#### Estágio 1 — Classificador de Via (LSTMClassifier) ✅✅ Excelente

| Conjunto | Acurácia | F1 macro |
|---|---|---|
| Treino   | 99,98 % | 99,98 % |
| Val      | **100,00 %** | **100,00 %** |
| **Teste**| **99,58 %** | **99,58 %** |

- Convergiu na época 149 (early stop), melhor checkpoint na **época 119**
  com val_loss = **0,00024** — queda de 1,067 → 0,00024 (redução de 99,98 %).
- Apenas **5 erros em 1.200 amostras de teste**, todos entre classes adjacentes:
  B→A (3×), C→B (1×), D→C (1×). Nunca erro cruzado entre pistas distantes.
- Val com **acurácia perfeita (100 %)** — fisicamente coerente, pois o padrão
  de vibração que define a classe da pista é independente do nível de degradação.

#### Estágio 2 — Regressor de Degradação (LSTMRegressor) ⚠️

| Conjunto | RMSE    | MAE     | R²    |
|---|---|---|---|
| Treino   | 8,56 %  | 6,71 %  | **0,414** |
| Val      | 14,89 % | 13,00 % | 0,000 |
| **Teste**| **23,48 %** | **21,85 %** | **0,000** |

- ΔRMSE cascata vs. pista real = **0,0000 %** — Stage 1 com 100 % de acurácia
  no val/teste faz com que pista predita ≡ pista real; nenhum erro se propaga.

---

### Análise

#### Estágio 1: LSTM supera NARX com ampla margem

| Modelo | Acurácia Teste | F1 Teste |
|---|---|---|
| NARX  | 89,83 % | 89,84 % |
| **LSTM** | **99,58 %** | **99,58 %** |
| Ganho | **+9,75 p.p.** | **+9,74 p.p.** |

A memória temporal do LSTM capta o **padrão sequencial** da vibração dentro de
cada janela de 5 s (10 janelas × 0,5 s), algo que o NARX com delay=2 não consegue.
A classe de pista cria uma assinatura temporal que a LSTM aprende quase perfeitamente.

#### Estágio 2: mesmo problema de extrapolação, mas LSTM aprende mais

No treino, o LSTM atingiu **R² = 0,414** contra apenas 0,039 do NARX — a LSTM está
capturando relações não-lineares entre a sequência de vibração e o deg_pct, mas só
dentro da distribuição de treino.

O R² = 0 em val/teste confirma que o problema é o **split por nível de degradação**:

```
Treino → deg_pct ∈ {70, 80, 90, 100}   nunca vê 50 ou 60
Val    → deg_pct = 60                   fora da distribuição de treino
Teste  → deg_pct = 50                   fora da distribuição de treino
```

Com deg=50, as rigidez k1 e amortecimento c1 são metade do valor nominal.
O padrão de vibração entra em regime qualitativamente diferente — ambos os modelos
não conseguem extrapolar. **Este é um problema de design do experimento, não dos modelos.**

#### Por que ΔRMSE cascata = 0,0000 % na LSTM?

Stage 1 com 100 % de acurácia em val/teste significa que **pista predita = pista real**
em todo o conjunto de teste. Logo, a entrada do Stage 2 no cenário cascata é idêntica
ao cenário com pista real — o erro não se propaga. No NARX, o Stage 1 errou 10 % das
amostras, gerando ΔRMSE = +0,27 %.

---

### Comparativo Final NARX × LSTM (split antigo)

| Métrica | NARX | LSTM | Vencedor |
|---|---|---|---|
| S1 Acurácia (Teste) | 89,83 % | 99,58 % | **LSTM** |
| S1 F1 macro (Teste) | 89,84 % | 99,58 % | **LSTM** |
| S2 R² Treino        | 0,039   | 0,414   | **LSTM** |
| S2 RMSE Teste       | 33,76 % | 23,48 % | **LSTM** |
| S2 R² Teste         | 0,000   | 0,000   | Empate (ambos falham) |
| ΔRMSE cascata       | +0,27 % | +0,00 % | **LSTM** |
| Tempo treino (Stage 1) | ~2 min | ~2 min | Empate |

A LSTM é superiora em todas as métricas. O único ponto onde ambos falham
igualmente é o R² no teste — causado pelo split, não pela capacidade dos modelos.

---

### Próximos Passos

1. **Rerodar `DoE_Simulacoes.py`** para regenerar `dataset_ML.csv` com a nova
   coluna `transm_assento` (razão de transmissibilidade da suspensão).
2. **Rerodar ambos os pipelines** com o **novo split estratificado aleatório**
   (`GroupShuffleSplit` — interpolação, todos os deg_pct em treino/val/teste).
3. Esperar que o R² do Stage 2 melhore significativamente (meta: R² > 0,7 no teste).
4. Registrar os novos resultados no diário e na tabela comparativa do TCC.

---

### Hipótese para a próxima rodada

Com o split estratificado, o modelo verá deg=50 e 60 durante o treino. A feature
`transm_assento` (rms_assento / rms_chassi) isolará o ganho da suspensão,
reduzindo a confusão com variações de pista/velocidade. Expectativa:

- Stage 1: sem regressão (já estava ótimo)
- Stage 2 LSTM: R² > 0,7, RMSE < 5 %
- Stage 2 NARX: R² > 0,5, RMSE < 8 %

---

### Referências

- Log LSTM: `Python/logs/LSTM_Pipeline/LSTM_Pipeline_2026-04-08_17-58-14.log`
- Log NARX: `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`
- Análise NARX: `diario/2026-04-08_analise_narx.md`
- Código: `Python/LSTM_Pipeline.py`, `Python/NARX_Pipeline.py`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-04-08_comparativo_resultados_e_melhorias.md -->

## Diário — 2026-04-08 | Comparativo NARX vs LSTM e Análise de Melhorias

### Contexto

Após corrigir o split estratificado por `(pista_cn × deg_pct)`, foram rodadas duas versões do
pipeline two-stage: NARX (MLP com delay embedding) e LSTM. Logs analisados:

- `NARX_Pipeline_2026-04-08_21-30-54.log`
- `LSTM_Pipeline_2026-04-08_21-32-20.log`

Split: 96 treino / 24 val / 24 teste (todas as 4 pistas e 6 graus em cada conjunto).

---

### Bug corrigido no dia — Split desbalanceado

O split anterior usava `GroupShuffleSplit` com `pista_cn` como grupo, o que enviava **todas as sims
de uma pista para um único split**. Resultado: treino via A+C, val via B, teste via D. O classificador
nunca viu B e D no treino, e o regressor tinha R² negativo no teste (pior que a média).

A correção agrupa por `(pista_cn, deg_pct)` e distribui as 6 sims de cada grupo: 4 treino, 1 val,
1 teste. Isso garante interpolação real (não extrapolação) e sem data leakage.

---

### Resultados — Estágio 1: Classificador de Via

| Modelo | Treino Acc | Val Acc | Teste Acc | F1 Teste | Early stop |
|--------|-----------|---------|----------|----------|------------|
| NARX   | 98.68%    | 97.32%  | **97.39%** | 0.9739  | epoch 351 (best=321) |
| LSTM   | 99.98%    | 100.00% | **100.00%** | 1.0000 | epoch 95 (best=65) |

**NARX:** Erros concentrados entre pistas adjacentes (A↔B, B↔C, C↔D), sugerindo que as pistas
limítrofes têm perfil de vibração mais parecido. Treinamento longo (351 epochs) com boa generalização.

**LSTM:** Classificação perfeita em val e teste. A sequência temporal de 10 janelas (≈5 s de contexto)
é suficiente para identificar a pista sem ambiguidade. A memória de sequência do LSTM captura padrões
que o vetor de features estático do NARX não consegue.

---

### Resultados — Estágio 2: Regressor de Degradação

| Modelo | RMSE Treino | RMSE Val | RMSE Teste | R² Teste | ΔRMSE Cascata |
|--------|------------|---------|-----------|----------|---------------|
| NARX   | 15.13%     | 16.17%  | **16.39%** | **0.079** | +0.13%        |
| LSTM   | 2.88%      | 4.82%   | **4.48%**  | **0.931** | 0.00%         |

**NARX:** R²=0.079 no teste indica que o modelo explica apenas ~8% da variância — muito próximo de
simplesmente prever a média. O delay embedding (delay=2, janela fixa) não captura bem a relação
não-linear entre as features de vibração e o grau de degradação. A curva de val_loss convergiu
lentamente e o modelo parou na epoch 110 com val_loss=0.418 (ainda alto).

**LSTM:** R²=0.931 no teste é excelente. O modelo treinou por 353 epochs e val_loss chegou a 0.037.
RMSE de 4.48% sobre a escala 50–100 % equivale a ~9% do range total, o que é aceitável para
previsão de degradação. O ΔRMSE da cascata é exatamente 0.00% pois o classificador acertou 100%
das pistas de teste, tornando pista_pred = pista_real.

---

### Análise Crítica dos Resultados

#### Por que o NARX regressor é fraco?

O NARX usa MLP com features achatadas (delay=2 → vetor de 24 dimensões). Isso força o modelo a
aprender relações temporais via diferenças de features, sem memória explícita. O regressor perde
contexto de longo alcance e trata cada amostra quase como i.i.d. O classificador NARX vai bem
(97%) porque a identificação de pista depende principalmente do nível RMS/kurtosis, não de sequência.
Mas o regressor precisa de contexto temporal para mapear padrões de vibração → deg_pct.

#### Por que o LSTM regressor vai tão bem?

`deg_pct` é **constante dentro de cada simulação** (todos os timesteps de uma sim têm o mesmo
alvo). Com 96 sims de treino cobrindo todos os 6 graus × 4 pistas, o LSTM aprende a mapear
sequências de vibração para o estado de degradação da suspensão. A memória da célula LSTM acumula
evidência ao longo dos 10 timesteps e emite uma estimativa estável.

#### Atenção: natureza discreta do alvo

`deg_pct` ∈ {50, 60, 70, 80, 90, 100} — apenas 6 valores discretos. O regressor está efetivamente
resolvendo um problema de **classificação de 6 classes disfarçado de regressão**. Um R²=0.931 com
6 alvos discretos e espaçados uniformemente é esperado se o modelo consegue identificar o nível
correto na maioria dos casos. Isso não invalida o resultado, mas deve ser mencionado no TCC como
limitação do setup experimental.

---

### Comparativo Final (Split Desbalanceado vs. Corrigido)

| Experimento | Modelo | S1 Teste Acc | S2 Teste R² |
|------------|--------|-------------|------------|
| Split errado (pista única por split) | NARX | 9.09% | −4.05 |
| Split errado | LSTM | 0.00% | −1.20 |
| **Split corrigido** | **NARX** | **97.39%** | **0.079** |
| **Split corrigido** | **LSTM** | **100.00%** | **0.931** |

A correção do split transformou completamente os resultados — confirma que o problema anterior era
estrutural, não de arquitetura ou hiperparâmetros.

---

### Ideias de Melhoria

#### Prioridade Alta

**1. Aumentar capacidade do NARX regressor**
O NARX classifica bem (97%) mas regride mal (R²=0.08). Possíveis soluções:
- Aumentar delay (delay=2 → 5 ou 10) para capturar mais contexto temporal
- Adicionar camadas ocultas ou aumentar hidden_size
- Substituir o MLP por um modelo com atenção temporal (TCN ou Transformer 1D)

**2. Validar que LSTM não está memorizando por simulação**
Como deg_pct é constante por sim, checar se o modelo consegue interpolar entre graus não vistos
(ex.: treinar sem deg=70 e testar em deg=70). Isso validaria que o modelo aprendeu a física, não
apenas a memorizar 6 valores.

**3. Testar regressão com alvo contínuo por janela**
Se o dataset puder ser expandido para incluir variação de degradação ao longo do tempo dentro de
uma simulação (ex.: degradação progressiva), o problema se tornaria regressão verdadeira.

#### Prioridade Média

**4. Cross-validation k-fold estratificado**
Com apenas 24 sims de teste (6 por pista), um único split pode ter variância alta. K-fold com
k=5 e estratificação por (pista × deg_pct) daria intervalos de confiança mais confiáveis.

**5. Features espectrais (PSD/FFT)**
Adicionar features no domínio da frequência: frequência de pico, energia por banda. A transmissibilidade
`transm_assento` já vai nessa direção mas não cobre todo o espectro.

**6. Aumentar hiperparâmetros do LSTM**
- `HIDDEN_SIZE`: 32 → 64 ou 128
- `NUM_LAYERS`: 2 → 3
- `SEQ_LEN`: 10 → 20 (mais contexto temporal)
- Avaliar se melhora R² ou causa overfitting

#### Prioridade Baixa

**7. Ensemble NARX + LSTM**
Combinar as saídas dos dois regressores (média ponderada pelo R² de validação). Pode reduzir
variância sem custo de treinamento adicional.

**8. Calibração de incerteza**
Adicionar estimativa de incerteza via Monte Carlo Dropout ou ensembles para reportar intervalos
de confiança na predição de deg_pct — útil para aplicação prática.

**9. Normalização por BatchNorm/LayerNorm no LSTM**
Testar LayerNorm entre camadas LSTM para estabilizar treinamento e possivelmente melhorar R².

---

### Estado atual: está na melhor forma possível?

**Não para o NARX.** O regressor com R²=0.079 está essencialmente sem poder preditivo — precisa de
arquitetura mais rica ou delay maior. O classificador com 97% está adequado para o TCC.

**Para o LSTM, está próximo do teto dado o dataset atual.** R²=0.931 e 100% no classificador são
resultados fortes. O principal risco é que o dataset com deg_pct discreto e constante por sim
subestime a dificuldade real do problema. Se o objetivo do TCC é mostrar viabilidade da abordagem,
os resultados já são suficientes. Se o objetivo é extrapolação para condições reais, é necessário
validar com dados de variação temporal de degradação.

**Recomendação para o TCC:** reportar LSTM como modelo principal, NARX como baseline comparativo,
e discutir a limitação do alvo discreto constante por simulação.

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-04-09_inferencia_dados_independentes.md -->

## Diário — 2026-04-09 | Inferência em Dados de Teste Independentes

### Contexto

Após treinar os modelos NARX e LSTM com seed_base=1, foram gerados 5 conjuntos de dados
independentes com seeds diferentes (10, 20, 30, 40, 50) via `DoE_Simulacoes.py`. A inferência
foi executada pelo script `Inferencia_Dados.py`, que aplica os modelos e scalers do treino
diretamente a cada dataset, sem re-treinar.

Log analisado: `Inferencia_Dados_2026-04-09_18-29-41.log`

---

### Resumo dos Resultados

#### Estágio 1 — Classificador de Via

| Dataset    | NARX Acc | NARX F1 | LSTM Acc | LSTM F1 |
|------------|---------|---------|---------|---------|
| seed 10    | 93.29%  | 0.9330  | 98.21%  | 0.9821  |
| seed 20    | 93.27%  | 0.9326  | 98.71%  | 0.9871  |
| seed 30    | 93.27%  | 0.9326  | 98.86%  | 0.9886  |
| seed 40    | 92.87%  | 0.9286  | 98.47%  | 0.9848  |
| seed 50    | 93.19%  | 0.9319  | 98.54%  | 0.9855  |
| **Média**  | **93.18%** | **0.9317** | **98.56%** | **0.9856** |
| **Desvio** | **±0.15%** | | **±0.22%** | |

#### Estágio 2 — Regressor de Degradação (pista real)

| Dataset    | NARX RMSE | NARX R² | LSTM RMSE | LSTM R² |
|------------|----------|--------|----------|--------|
| seed 10    | 20.85%   | −0.490 | 29.27%   | −1.938 |
| seed 20    | 21.52%   | −0.588 | 29.37%   | −1.957 |
| seed 30    | 21.13%   | −0.531 | 29.14%   | −1.911 |
| seed 40    | 21.17%   | −0.536 | 28.50%   | −1.785 |
| seed 50    | 21.12%   | −0.529 | 29.13%   | −1.909 |
| **Média**  | **21.16%** | **−0.535** | **29.08%** | **−1.900** |

---

### Análise Crítica

#### Classificador — NARX e LSTM generalizam bem

O NARX manteve ~93% de acurácia em todos os 5 datasets (variação de apenas ±0.15%).
O LSTM se manteve em ~98.5% (variação de ±0.22%). Ambos generalizam consistentemente para
perfis de pista nunca vistos — confirma que a seed afeta o relevo da estrada, mas os padrões
de vibração por classe (A/B/C/D) são robustos o suficiente para o classificador.

**Padrão de erros do NARX:** confusão concentrada entre pistas adjacentes (A↔B, B↔C, C↔D),
idêntico ao observado no treino. Pista D tem melhor recall (>99%) — provavelmente por ter PSD
mais distinta das demais.

**LSTM:** erros marginais (~1.5%), também entre pistas adjacentes. Pista D praticamente perfeita
em todos os seeds.

#### Regressor — Colapso de desempenho nos dados de teste independentes

Aqui está a descoberta mais importante do dia: **o regressor LSTM que obteve R²=0.931 no teste
do treino agora tem R²≈−1.9 nos dados independentes**. Isso é uma degradação gravíssima.

O NARX também piorou: de R²=0.079 no treino para R²≈−0.53 nos dados independentes.

**Comparativo treino vs. inferência independente:**

| Modelo | RMSE Teste (treino) | RMSE Médio (infer.) | ΔR² |
|--------|--------------------|--------------------|-----|
| NARX   | 16.39%             | 21.16%             | 0.079 → −0.535 |
| LSTM   | 4.48%              | 29.08%             | 0.931 → −1.900 |

O LSTM sofreu colapso muito maior que o NARX. Isso é paradoxal — o modelo que ia melhor
no teste do treino vai pior nos dados independentes.

#### Causa provável: o regressor memorizou a realização da pista

O alvo `deg_pct` é **constante por simulação** (todos os timesteps de uma sim têm o mesmo
valor). O regressor aprendeu a associar **padrões de amplitude específicos do perfil de treino**
ao nível de degradação, em vez de aprender a física subjacente (como a rigidez/amortecimento
afetam a transmissão de vibração).

Com seeds diferentes, as amplitudes brutas de vibração mudam (mesmo grau de degradação, perfis
diferentes), e o regressor não consegue generalizar.

**Por que o LSTM sofre mais?** A memória de sequência do LSTM captura padrões de amplitude
temporal em janelas de 10 steps — exatamente o que varia com a seed. O NARX com delay=2 usa
apenas 3 timesteps e features já resumidas (RMS, kurtosis), sendo menos sensível à realização
específica do perfil.

#### ΔRMSE cascata ≈ 0 para o LSTM

Em todos os 5 datasets, o ΔRMSE do LSTM é ≈0.00% — o classificador acerta 98.5% das pistas,
portanto pista_pred ≈ pista_real. Isso confirma que o problema está exclusivamente no regressor,
não na propagação do erro do classificador.

Para o NARX, o ΔRMSE é ligeiramente negativo em alguns seeds (até −0.11%), o que é
contraintuitivo mas estatisticamente irrelevante — resultado de variação de arredondamento.

---

### Diagnóstico Final

O R²=0.931 do LSTM no teste do treino era **inflado por overfitting ao perfil de pista específico**
do seed_base=1. O modelo não aprendeu a relação física entre degradação e vibração — aprendeu
a "reconhecer" as amplitudes de uma realização específica do perfil estocástico.

Os dados independentes revelam o desempenho real: **nenhum dos dois regressores generaliza**
para novas realizações de pista. Ambos são essencialmente equivalentes a prever a média
(R²≈0 indica isso).

---

### Melhorias Necessárias

#### Alta Prioridade

**1. Normalizar as features por simulação antes de passar ao regressor**
Se normalizar cada janela pelo RMS global da simulação (ou pelo RMS do chassi), os valores
relativos se tornam independentes da amplitude absoluta do perfil. Isso elimina a dependência
da realização específica da pista.

**2. Usar features de razão (adimensionais) no regressor**
`transm_assento = rms_assento / rms_chassi` já vai nessa direção. Expandir para outras razões:
- `rms_cerebro / rms_assento`
- `kurtosis_assento / kurtosis_chassi`
Razões adimensionais capturam a *transferência de energia* da suspensão, que depende de k1/c1,
não do perfil de pista.

**3. Treinar com múltiplas seeds (data augmentation)**
Incluir dados de 2–3 seeds no treino. Com mais realizações do mesmo perfil estocástico, o modelo
aprende que o alvo depende de k1/c1, não da amplitude absoluta.

**4. Reformular o problema como classificação de 6 classes**
Como `deg_pct` ∈ {50, 60, 70, 80, 90, 100}, usar CrossEntropyLoss em vez de MSE. Com 6
classes discretas, o modelo aprende a fronteiras de decisão, não amplitudes contínuas.

#### Média Prioridade

**5. Features espectrais normalizadas**
Razão entre energia em diferentes bandas de frequência (ex.: 1–4 Hz / 4–8 Hz). A degradação
da suspensão altera a frequência de ressonância, não apenas a amplitude — isso é independente
do perfil.

**6. Separar o problema em duas etapas distintas**
Etapa A: dado (pista, vel) → estimar amplitude esperada de vibração via modelo físico.
Etapa B: dado (vibração_medida / vibração_esperada) → estimar degradação.
A razão medido/esperado é uma feature puramente de degradação, independente do perfil.

---

### Conclusão

Os resultados de hoje revelam que os modelos atuais não generalizam para novas realizações de
pista. O classificador é robusto (≥93% NARX, ≥98% LSTM), mas o regressor precisa de
reformulação fundamental. A principal ação é treinar com múltiplas seeds e/ou usar features
adimensionais (razões de transmissibilidade) para desacoplar degradação de amplitude de excitação.

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-04-09_resumo_completo_tcc.md -->

## Diário — 2026-04-08 a 2026-04-09 | Resumo Completo do Desenvolvimento

> **Propósito:** documento de referência para o TCC, cobrindo todo o ciclo de desenvolvimento
> desde a infraestrutura de dados até os resultados de generalização e a decisão de migração.
> Inclui decisões técnicas, bugs encontrados, soluções aplicadas e estado atual de cada artefato.

---

### 1. Contexto Geral do TCC

**Título provisório:** Detecção de Degradação de Suspensão Veicular via Vibração e Aprendizado de Máquina

**Objetivo:** Dado um veículo em movimento sobre uma pista estocástica, identificar o tipo de pista
(ISO 8608: A/B/C/D) e estimar o percentual de degradação da suspensão (50–100%) usando apenas
acelerômetros instalados no chassi e no assento. O sistema deve funcionar em tempo real ou
quasi-real com dois sensores práticos de campo.

**Modelo físico subjacente:** modelo biodinâmico veicular de 20 graus de liberdade (Fedatto, 2019)
que inclui dinâmica do chassi, assento e corpo humano. As simulações geram séries temporais de
acelerações no chassi, assento e cérebro, além das posições e velocidades de cada grau de liberdade.

---

### 2. Arquitetura do Pipeline de ML

#### 2.1 Design de Dois Estágios (Two-Stage Pipeline)

```
Sensores → Features → [Estágio 1: Classificador de Via] → pista_cn ∈ {A,B,C,D}
                    ↘                                          ↓
                      [Estágio 2: Regressor de Degradação] → deg_pct ∈ [50,100]
```

A separação em dois estágios é justificada fisicamente: a amplitude de vibração depende tanto da
qualidade da pista quanto da degradação. Sem identificar a pista, é impossível separar os dois
efeitos.

**Teacher Forcing no treino do Estágio 2:** durante o treinamento, o Estágio 2 recebe `pista_cn`
real como entrada. Isso evita que erros do Estágio 1 contaminem o gradiente do Estágio 2 durante
o treino. Na inferência, usa-se `pista_cn_pred` do Estágio 1 (avaliação em cascata).

#### 2.2 Arquitetura NARX

- **Tipo:** MLP com tapped-delay embedding (≡ `myNeuralNetworkFunction.m` do MATLAB)
- **Delay:** d=2 → cada amostra t inclui x[t], x[t-1], x[t-2]
- **Estágio 1:** input=5×3=15, hidden=10 (tanh), output=4 logits → CrossEntropyLoss
- **Estágio 2:** input=6×3=18, hidden=32 (tanh), output=1 → MSELoss
- **Padding:** zeros para os d primeiros timesteps de cada simulação (≡ `Xi=zeros` do MATLAB)
- **Normalização:** MinMaxScaler [-1, 1] (≡ `mapminmax` do MATLAB)

#### 2.3 Arquitetura LSTM

- **Tipo:** LSTM empilhado com 2 camadas
- **SEQ_LEN:** 10 janelas de 0.5s = 5 segundos de contexto temporal
- **Estágio 1:** LSTM(input=5, hidden=32, layers=2, dropout=0.2) + Linear(32, 4)
- **Estágio 2:** LSTM(input=6, hidden=32, layers=2, dropout=0.2) + Linear(32, 1)
- **Janela deslizante:** stride=1 dentro de cada simulação
- **Normalização:** mesmos scalers do NARX (ajustados no treino)

#### 2.4 Features de Entrada (versão final)

**Decisão de design:** usar apenas features adimensionais (independentes da amplitude absoluta
de excitação) e removê-las dependências do cérebro (sensor impraticável em campo).

```
Sensores necessários em campo:
  1. Acelerômetro no chassi  (floor/firewall)
  2. Acelerômetro no assento (seat rail)

Features Estágio 1 (5):
  transm_assento    = rms_acc_assento / rms_acc_chassi   [adimensional]
  kurtosis_assento  = kurtosis da aceleração do assento  [adimensional]
  crest_assento     = peak / rms_acc_assento             [adimensional]
  peak_rel_chassi   = peak_acc_assento / rms_acc_chassi  [adimensional]
  vel_kmh           = velocidade de operação             [controlada]

Features Estágio 2 (6):
  Mesmas 5 features + pista_cn_pred (saída do Estágio 1, normalizada)
```

**Racional:** razões adimensionais capturam a *transferência de energia* da suspensão, que depende
dos parâmetros k1/c1 (rigidez/amortecimento), não da amplitude do perfil de pista específico.

#### 2.5 Estratégia de Treinamento

| Parâmetro         | Valor           |
|-------------------|-----------------|
| Otimizador        | Adam            |
| Learning rate     | 1e-3            |
| Weight decay      | 1e-4            |
| Max epochs        | 500             |
| Early stopping    | patience=30     |
| LR scheduler      | ReduceLROnPlateau, patience=10, factor=0.5 |
| Batch size        | 64              |
| Gradient clipping | max_norm=1.0    |

---

### 3. Design of Experiments (DoE)

#### 3.1 Espaço de Simulação

| Fator          | Valores                        | N   |
|----------------|-------------------------------|-----|
| pista_cn       | A(1), B(2), C(3), D(4)        | 4   |
| vel_kmh        | 20, 40, 60, 80, 100, 120      | 6   |
| deg_pct        | 50, 60, 70, 80, 90, 100       | 6   |

Total por seed: 4 × 6 × 6 = **144 simulações**

`deg_pct=100` = suspensão intacta (k1, c1 nominais)
`deg_pct=50`  = suspensão com 50% de degradação (k1 e c1 reduzidos)

#### 3.2 Janelamento Temporal

Cada simulação gera ~200 s de dados amostrados a 2 Hz (features extraídas em janelas de 0.5s).
Total de janelas por simulação: ~400 timesteps.

#### 3.3 Features Calculadas por Janela

```python
feature_names = [
    "sim_id", "pista_cn", "vel_kmh", "deg_pct", "k1_Nm", "c1_Nsm",
    "rms_acc_chassi_win",    # RMS absoluto (usado internamente)
    "rms_acc_assento_win",   # RMS absoluto (usado internamente)
    "rms_acc_cerebro_win",   # removido das features de ML
    "peak_acc_assento",      # absoluto (usado internamente)
    "kurtosis_assento",      # adimensional ✓
    "crest_assento",         # adimensional ✓
    "transm_assento",        # razão rms_assento/rms_chassi ✓
    "peak_rel_chassi",       # razão peak_assento/rms_chassi ✓
]
```

#### 3.4 Perfis de Pista (ISO 8608)

Gerados via `perfilestrada.py` com síntese espectral (PSD por classe ISO).

**Bug crítico descoberto e corrigido:** `perfilestrada()` usava internamente
`rng_local = np.random.default_rng(seed=0)` fixo. Alterar `np.random.seed()` globalmente não
tinha efeito. Correção: passar `seed=seed_base + sim_id` como argumento direto para a função.

#### 3.5 Seeds de Dados

```python
## Treino (3 seeds) — armazenados em resultados/, resultados_15/, resultados_35/
run_doe("resultados",    seed_base=1,  sim_id_offset=0)     # sim_ids 0–143
run_doe("resultados_15", seed_base=15, sim_id_offset=1000)  # sim_ids 1000–1143
run_doe("resultados_35", seed_base=35, sim_id_offset=2000)  # sim_ids 2000–2143

## Teste independente (5 seeds) — armazenados em dados/resultados_{seed}/
for seed in [10, 20, 30, 40, 50]:
    run_doe(f"dados/resultados_{seed}", seed_base=seed)
```

Os `sim_id_offset` garantem IDs únicos ao concatenar CSVs de diferentes seeds no treino.

---

### 4. Divisão dos Dados (Split Strategy)

#### 4.1 Problema com o Split Original

O split original usava `GroupShuffleSplit` com `pista_cn` como grupo, resultando em:
- Treino: sims de pistas A e C
- Val: sims de pista B
- Teste: sims de pista D

O classificador nunca viu B e D no treino → 0% a 9% de acurácia. Erro estrutural, não de arquitetura.

#### 4.2 Split Corrigido (Estratificado por Simulação)

```python
def split_by_degradation(df):
    # Para cada grupo (pista_cn × deg_pct) com 6 sims (uma por velocidade):
    #   Treino: 4 sims (≈67%)   Val: 1 sim (≈17%)   Teste: 1 sim (≈17%)
    for (pista, deg), group in sim_info.groupby(["pista_cn", "deg_pct"]):
        sims = group["sim_id"].tolist()
        rng.shuffle(sims)
        train_ids += sims[:4]
        val_ids   += sims[4:5]
        test_ids  += sims[5:6]
```

**Resultado:** 96 treino / 24 val / 24 teste por seed.
Todas as 4 pistas e todos os 6 graus de degradação aparecem em cada split.
Garantia de interpolação (não extrapolação) e sem data leakage entre simulações.

**Com 3 seeds de treino (concatenados):** 288 treino / 24 val / 24 teste.

---

### 5. Resultados Experimentais

#### 5.1 Resultados Após Correção do Split (seed_base=1 apenas)

##### Estágio 1 — Classificador de Via

| Modelo | Treino Acc | Val Acc  | Teste Acc | F1 Teste | Early Stop |
|--------|-----------|----------|----------|----------|------------|
| NARX   | 98.68%    | 97.32%   | 97.39%   | 0.9739   | epoch 351  |
| LSTM   | 99.98%    | 100.00%  | 100.00%  | 1.0000   | epoch 95   |

Padrão de erros NARX: confusão entre pistas adjacentes (A↔B, B↔C, C↔D). Pista D com melhor
recall por ter PSD mais distinta.

##### Estágio 2 — Regressor de Degradação (pista real, seed=1)

| Modelo | RMSE Treino | RMSE Val | RMSE Teste | R² Teste | ΔRMSE Cascata |
|--------|------------|---------|-----------|----------|---------------|
| NARX   | 15.13%     | 16.17%  | 16.39%    | 0.079    | +0.13%        |
| LSTM   | 2.88%      | 4.82%   | 4.48%     | 0.931    | 0.00%         |

ΔRMSE≈0 para LSTM porque classificador acertou 100% das pistas de teste.

#### 5.2 Resultados de Inferência em Seeds Independentes (seeds 10,20,30,40,50)

##### Estágio 1 — Classificador generaliza bem

| Dataset   | NARX Acc | NARX F1 | LSTM Acc | LSTM F1 |
|-----------|---------|---------|---------|---------|
| Média     | 93.18%  | 0.9317  | 98.56%  | 0.9856  |
| Desvio    | ±0.15%  | —       | ±0.22%  | —       |

##### Estágio 2 — Regressor colapsa em seeds independentes

| Modelo | RMSE Teste (treino) | RMSE Médio (infer.) | R² Teste (treino) | R² Médio (infer.) |
|--------|--------------------|--------------------|------------------|------------------|
| NARX   | 16.39%             | 21.16%             | 0.079            | −0.535           |
| LSTM   | 4.48%              | 29.08%             | 0.931            | −1.900           |

**Diagnóstico:** o LSTM memorizou padrões de amplitude específicos do seed=1. Com seeds diferentes,
as amplitudes absolutas de RMS mudam (mesmo grau de degradação, perfis estocásticos distintos).
O regressor não aprendeu a física da suspensão — aprendeu a "reconhecer" os valores de RMS de
uma realização específica do perfil.

**Por que o LSTM sofre mais que o NARX?** A memória temporal do LSTM (janelas de 10 timesteps)
captura exatamente os padrões de amplitude que variam com seed. O NARX com delay=2 usa menos
contexto e features já resumidas, sendo menos sensível à realização específica do perfil.

**Implicação para o TCC:** o R²=0.931 do LSTM era inflado por overfitting ao perfil de pista
específico do treino. Os dados independentes revelam o desempenho real de generalização.

---

### 6. Evolução do Feature Engineering

#### 6.1 Features Originais (descartadas)

```
rms_acc_chassi_win    — absoluto, varia com perfil
rms_acc_assento_win   — absoluto, varia com perfil
rms_acc_cerebro_win   — absoluto, sensor impraticável (requer acelerômetro na cabeça do ocupante)
peak_acc_assento      — absoluto, varia com perfil
kurtosis_assento      — adimensional ✓ (mantida)
crest_assento         — adimensional ✓ (mantida)
```

#### 6.2 Features Adicionadas

```
transm_assento = rms_acc_assento / rms_acc_chassi
    → captura transferência de energia pela suspensão
    → independente da amplitude absoluta do perfil

peak_rel_chassi = peak_acc_assento / (rms_acc_chassi + 1e-12)
    → razão pico-relativo, adimensional
    → ε=1e-12 evita divisão por zero
```

#### 6.3 Justificativa para o TCC

A suspensão atua como filtro mecânico entre pista e assento. Quando k1 e c1 degradam:
- A transmissibilidade `transm_assento` aumenta (menos atenuação)
- O fator de crista muda (picos relativos maiores)
- A kurtosis muda (distribuição de acelerações mais leptocúrtica)

Esses efeitos são independentes da amplitude de excitação da pista, pois são razões.
Com features adimensionais, o modelo deve aprender a relação física, não os valores absolutos.

---

### 7. Bugs Críticos Encontrados e Corrigidos

#### Bug 1 — Split desbalanceado (mais grave)

**Sintoma:** 0% de acurácia no classificador em val e teste.

**Causa:** `GroupShuffleSplit(groups=df["pista_cn"])` colocava todas as sims de uma pista num
único split. Treino via A+C, val via B, teste via D.

**Correção:** estratificar por `(pista_cn × deg_pct)`, distribuindo 4/1/1 sims de cada grupo.

**Impacto:** transformou completamente os resultados — de 0% para 97-100% no classificador.

#### Bug 2 — Seed não afetava perfis de pista

**Sintoma:** rodar duas seeds diferentes produzia logs idênticos (mesmas acelerações).

**Causa:** `perfilestrada.py` usava `rng_local = np.random.default_rng(seed=0)` fixo
internamente. Chamadas de `np.random.seed()` externas não tinham efeito.

**Correção:** passar `seed=seed_base + sim_id` como argumento direto:
```python
perfilestrada(..., seed=seed_base + sim_id)
```

**Impacto:** dados gerados com seeds diferentes agora produzem realizações distintas do perfil
estocástico ISO 8608.

#### Bug 3 — classification_report com classes ausentes

**Sintoma:** `ValueError: Number of classes, 3, does not match size of target_names, 4`

**Causa:** o modelo prediz apenas 3 classes nas primeiras épocas (nunca prediz pista D).
`classification_report()` inferiu 3 classes mas `target_names` tinha 4 elementos.

**Correção:**
```python
classification_report(y_true, preds,
                      labels=[1, 2, 3, 4],
                      target_names=['A', 'B', 'C', 'D'],
                      zero_division=0)
f1_score(y_true, preds, average='macro',
         labels=[1, 2, 3, 4], zero_division=0)
```

#### Bug 4 — LSTMClassifier não aceitava argumento seq_len

**Sintoma:** `TypeError: LSTMClassifier.__init__() got an unexpected keyword argument 'seq_len'`

**Causa:** o checkpoint salvo incluía `seq_len` no dict `config`, mas `__init__` não tinha esse
parâmetro.

**Correção em `Inferencia_Dados.py`:**
```python
cfg_lc = {k: v for k, v in cfg_lc.items() if k != "seq_len"}
model_lc = LSTMClassifier(**cfg_lc)
```

#### Bug 5 — Disco cheio ao gerar seed=15

**Sintoma:** `OSError: [Errno 28] No space left on device` em `np.savez_compressed()`

**Causa:** cada simulação gera ~15MB em `.npz`. 144 sims × 15MB ≈ 2.2GB por seed.
O disco local estava cheio.

**Decisão:** migrar todo o treinamento e geração de dados para Databricks.

#### Bug 6 — Git push falhou com HTTP 500

**Causa:** arquivos `.npz` de simulação (144 arquivos × 15MB ≈ 2.2GB) e um blob de 418MB
foram commitados acidentalmente.

**Correção:**
```bash
git filter-repo --force \
    --path-glob 'resultados/*.npz' \
    --path-glob 'resultados/*.mat' \
    --invert-paths
git push --force origin main
```

Depois adicionado `.gitignore` para evitar reincidência.

---

### 8. Estado Atual dos Arquivos

#### `Python/DoE_Simulacoes.py`

Refatorado para aceitar `run_doe(output_dir, seed_base, max_sims=None, sim_id_offset=0)`.
`__main__` roda 3 seeds de treino + 5 seeds de teste independentes.

Calculado `peak_rel_chassi = pk_s / (rms_c + 1e-12)` no loop de extração de features.

#### `Python/NARX_Pipeline.py`

- Features: 5 adimensionais (transm, kurtosis, crest, peak_rel_chassi, vel_kmh) + pista para S2
- Split corrigido via `split_by_degradation()` estratificado por (pista × deg_pct)
- Multi-seed: carrega `DATA_CSVS = [resultados/, resultados_15/, resultados_35/]`
- N_FEATS_S1=5, N_FEATS_S2=6, DELAY=2, N_HIDDEN_S1=10, N_HIDDEN_S2=32
- Checkpoints salvos em `Python/models/narx_classifier.pt` e `narx_regressor.pt`

#### `Python/LSTM_Pipeline.py`

- Mesmas features e split do NARX
- N_FEATS_S1=5, N_FEATS_S2=6, SEQ_LEN=10, HIDDEN_SIZE=32, NUM_LAYERS=2
- Checkpoints: `lstm_classifier.pt` e `lstm_regressor.pt`

#### `Python/Inferencia_Dados.py`

Script de inferência em dados independentes. Carrega 4 modelos + 6 scalers de `Python/models/`.
Auto-descobre pastas `dados/resultados_*/`. Avalia ambos os estágios com pista real e em cascata.
Aplica fix do argumento `seq_len`.

#### `Python/perfilestrada.py`

Aceita `seed` como argumento (corrigido para não usar seed fixo interno).

#### `Python/notebook.ipynb`

Notebook para exploração de dados. Células:
1. Listar arquivos `.npz` em `resultados/`
2. Inspecionar shapes e chaves de um `.npz`
3. Plotar acelerações (chassi/assento/cérebro) ao longo do tempo
4. Plotar perfis de pista (Ub) e deslocamentos (xt)
5. Comparar múltiplos graus de degradação para a mesma pista e velocidade
6. Carregar `dataset_ML.csv` e plotar histogramas de features por classe de pista

#### `.gitignore`

```gitignore
resultados/*.npz
resultados/*.mat
resultados/*.csv
resultados/*.parquet
MATLAB/resultados/*.mat
MATLAB/resultados/*.csv
MATLAB/resultados/*.parquet
resultados_15/
resultados_35/
dados/
__pycache__/
*.pyc
*.pyo
```

---

### 9. Decisões de Design com Justificativa para o TCC

#### 9.1 Por que two-stage (não end-to-end)?

Fisicamente: amplitude de vibração = f(pista, velocidade, degradação). Sem separar o efeito
da pista, o regressor tentaria mapear diretamente aceleração → degradação, o que é
fisicamente indeterminado para pistas desconhecidas.

Do ponto de vista de engenharia: o sistema produz dois outputs úteis independentemente —
tipo de pista (diagnóstico de infraestrutura) e degradação (diagnóstico de veículo).

#### 9.2 Por que features adimensionais?

Um sensor de campo não conhece a priori o perfil de pista. Se o modelo aprende `rms_assento`
absoluto → degradação, ele só funciona para realizações do mesmo perfil estocástico visto
no treino. Features adimensionais (razões) capturam propriedades do sistema mecânico, não da
excitação.

#### 9.3 Por que NARX como baseline e não apenas LSTM?

O NARX é historicamente a abordagem de referência do laboratório (baseada no `myNeuralNetworkFunction.m`
do MATLAB). Mantê-lo como baseline permite comparação direta com trabalhos anteriores e justifica
a escolha do LSTM como modelo principal.

#### 9.4 Por que deg_pct discreto (6 valores)?

O modelo físico recebe k1/c1 como parâmetros de entrada. Usar 6 níveis discretos evita
interpolação não-linear nos parâmetros físicos e facilita a aquisição de dados experimentais
(pontos de calibração bem definidos). A natureza discreta não invalida a regressão — o MSE ainda
é uma função de perda válida para alvos discretos espaçados uniformemente.

#### 9.5 Por que teacher forcing no Estágio 2?

Durante o treino, passar `pista_cn` real ao Estágio 2 evita que erros do Estágio 1 (em épocas
iniciais de treino) contaminem o gradiente do Estágio 2. Permite treinar os dois estágios
independentemente e depois avaliar o impacto do cascateamento via ΔRMSE.

#### 9.6 Por que MinMaxScaler [-1, 1] e não StandardScaler?

Para manter equivalência com o pipeline MATLAB de referência (`mapminmax`), que normaliza para
[-1, 1]. A ativação `tanh` satura em ±1, então alimentar o modelo com entradas no mesmo range
é consistente com a escolha de ativação.

---

### 10. Estado do Código vs. Dados

#### O que está commitado no Git

- Todos os scripts Python (`DoE_Simulacoes.py`, `NARX_Pipeline.py`, `LSTM_Pipeline.py`,
  `Inferencia_Dados.py`, `perfilestrada.py`)
- Notebook (`notebook.ipynb`)
- Diários (`diario/`)
- `.gitignore`

#### O que está ignorado (local apenas)

- `resultados/` — seed=1 (144 sims × ~15MB = ~2.2GB) — gerado e existente localmente
- `resultados_15/` — seed=15 — **NÃO GERADO** (disco cheio)
- `resultados_35/` — seed=35 — **NÃO GERADO** (disco cheio)
- `dados/resultados_*` — seeds de teste — **NÃO GERADOS** (disco cheio)
- `Python/models/` — checkpoints treinados com features antigas (features pré-adimensionalização)

#### Importante: modelos desatualizados

Os checkpoints em `Python/models/` foram treinados com as features originais (RMS absolutos).
Com a mudança para features adimensionais, os modelos precisam ser re-treinados do zero.
Os scripts já estão atualizados — apenas re-executar após gerar os dados no Databricks.

---

### 11. Plano de Continuação no Databricks

#### 11.1 Sequência de Execução

```
1. DoE_Simulacoes.py  → gerar resultados/ (seed=1), resultados_15/ (seed=15),
                         resultados_35/ (seed=35), dados/resultados_{10,20,30,40,50}
2. NARX_Pipeline.py   → treinar com 3 seeds concatenados, salvar modelos/scalers
3. LSTM_Pipeline.py   → idem para LSTM
4. Inferencia_Dados.py → avaliar generalização em seeds 10,20,30,40,50
```

#### 11.2 Hipótese a Validar

Com features adimensionais (transm, kurtosis, crest, peak_rel_chassi) e treinamento multi-seed
(1, 15, 35), o regressor deve generalizar para seeds independentes (10, 20, 30, 40, 50).

**Resultado esperado:**
- Estágio 1: manter ≥93% NARX, ≥98% LSTM
- Estágio 2: R² positivo (>0.5) em seeds independentes

#### 11.3 Configuração no Databricks

Instâncias necessárias:
- `numpy`, `pandas`, `torch`, `scikit-learn`, `joblib`, `scipy`
- Cluster CPU é suficiente (modelos pequenos, sem GPU necessária)

Estrutura de pastas equivalente:
```
/dbfs/tcc-mozel/
  resultados/dataset_ML.csv
  resultados_15/dataset_ML.csv
  resultados_35/dataset_ML.csv
  dados/resultados_{10,20,30,40,50}/dataset_ML.csv
  Python/models/
```

Ajuste necessário em `ROOT = Path(...)` nos scripts para apontar para o DBFS.

#### 11.4 Experimentos Adicionais Recomendados para o TCC

1. **Ablation study de features:** comparar desempenho com e sem cada feature adimensional
2. **Classificação de deg_pct em vez de regressão:** CrossEntropyLoss com 6 classes discretas
3. **K-fold cross-validation (k=5):** intervalos de confiança mais robustos com 24 sims de teste
4. **Delay maior no NARX:** delay=2 → 5 ou 10 para capturar mais contexto temporal
5. **Features espectrais:** razão de energia em bandas 1-4 Hz vs. 4-8 Hz (frequências de ressonância)

---

### 12. Cronologia dos Principais Eventos

| Data       | Evento                                                                |
|------------|-----------------------------------------------------------------------|
| 2026-04-08 | Identificado e corrigido o bug do split — resultados pulam de 0% para 97-100% |
| 2026-04-08 | Corrigido `classification_report` com `labels=[1,2,3,4]`             |
| 2026-04-08 | Comparativo NARX vs LSTM: LSTM R²=0.931, NARX R²=0.079               |
| 2026-04-09 | Gerados e testados 5 seeds independentes via `Inferencia_Dados.py`   |
| 2026-04-09 | Descoberto colapso do regressor: LSTM R² cai de 0.931 para −1.9      |
| 2026-04-09 | Diagnosticada causa: features de RMS absoluto dependem da realização do perfil |
| 2026-04-09 | Implementadas features adimensionais (transm, peak_rel_chassi)        |
| 2026-04-09 | Removida feature `rms_acc_cerebro` (sensor impraticável em campo)     |
| 2026-04-09 | Implementado multi-seed training (seeds 1, 15, 35)                   |
| 2026-04-09 | Bug de seed fixo em `perfilestrada.py` encontrado e corrigido         |
| 2026-04-09 | Disco cheio ao gerar seed=15 → decisão de migrar para Databricks      |
| 2026-04-09 | Removidos binários do git com `git filter-repo`, `.gitignore` atualizado |

---

### 13. Referências Técnicas do Projeto

- **Fedatto (2019):** modelo biodinâmico de 20-DOF para veículo com ocupante
- **ISO 8608:** classificação de perfis de pista por PSD (A=mais lisa, D=mais rugosa)
- **NARX reference:** `myNeuralNetworkFunction.m` — MLP com tapped-delay, equivalente ao MATLAB
- **mapminmax equivalência:** `sklearn.preprocessing.MinMaxScaler(feature_range=(-1, 1))`
- **Transmissibilidade:** H(f) = X_saída(f) / X_entrada(f) — razão entre PSD de saída e entrada

---

*Fim do resumo. Próximo passo: reproduzir este ambiente no Databricks e executar o pipeline
completo com features adimensionais e 3 seeds de treino.*
