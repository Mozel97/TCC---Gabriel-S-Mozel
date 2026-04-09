# Diário — 2026-04-08 | Comparativo NARX vs LSTM e Análise de Melhorias

## Contexto

Após corrigir o split estratificado por `(pista_cn × deg_pct)`, foram rodadas duas versões do
pipeline two-stage: NARX (MLP com delay embedding) e LSTM. Logs analisados:

- `NARX_Pipeline_2026-04-08_21-30-54.log`
- `LSTM_Pipeline_2026-04-08_21-32-20.log`

Split: 96 treino / 24 val / 24 teste (todas as 4 pistas e 6 graus em cada conjunto).

---

## Bug corrigido no dia — Split desbalanceado

O split anterior usava `GroupShuffleSplit` com `pista_cn` como grupo, o que enviava **todas as sims
de uma pista para um único split**. Resultado: treino via A+C, val via B, teste via D. O classificador
nunca viu B e D no treino, e o regressor tinha R² negativo no teste (pior que a média).

A correção agrupa por `(pista_cn, deg_pct)` e distribui as 6 sims de cada grupo: 4 treino, 1 val,
1 teste. Isso garante interpolação real (não extrapolação) e sem data leakage.

---

## Resultados — Estágio 1: Classificador de Via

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

## Resultados — Estágio 2: Regressor de Degradação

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

## Análise Crítica dos Resultados

### Por que o NARX regressor é fraco?

O NARX usa MLP com features achatadas (delay=2 → vetor de 24 dimensões). Isso força o modelo a
aprender relações temporais via diferenças de features, sem memória explícita. O regressor perde
contexto de longo alcance e trata cada amostra quase como i.i.d. O classificador NARX vai bem
(97%) porque a identificação de pista depende principalmente do nível RMS/kurtosis, não de sequência.
Mas o regressor precisa de contexto temporal para mapear padrões de vibração → deg_pct.

### Por que o LSTM regressor vai tão bem?

`deg_pct` é **constante dentro de cada simulação** (todos os timesteps de uma sim têm o mesmo
alvo). Com 96 sims de treino cobrindo todos os 6 graus × 4 pistas, o LSTM aprende a mapear
sequências de vibração para o estado de degradação da suspensão. A memória da célula LSTM acumula
evidência ao longo dos 10 timesteps e emite uma estimativa estável.

### Atenção: natureza discreta do alvo

`deg_pct` ∈ {50, 60, 70, 80, 90, 100} — apenas 6 valores discretos. O regressor está efetivamente
resolvendo um problema de **classificação de 6 classes disfarçado de regressão**. Um R²=0.931 com
6 alvos discretos e espaçados uniformemente é esperado se o modelo consegue identificar o nível
correto na maioria dos casos. Isso não invalida o resultado, mas deve ser mencionado no TCC como
limitação do setup experimental.

---

## Comparativo Final (Split Desbalanceado vs. Corrigido)

| Experimento | Modelo | S1 Teste Acc | S2 Teste R² |
|------------|--------|-------------|------------|
| Split errado (pista única por split) | NARX | 9.09% | −4.05 |
| Split errado | LSTM | 0.00% | −1.20 |
| **Split corrigido** | **NARX** | **97.39%** | **0.079** |
| **Split corrigido** | **LSTM** | **100.00%** | **0.931** |

A correção do split transformou completamente os resultados — confirma que o problema anterior era
estrutural, não de arquitetura ou hiperparâmetros.

---

## Ideias de Melhoria

### Prioridade Alta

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

### Prioridade Média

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

### Prioridade Baixa

**7. Ensemble NARX + LSTM**
Combinar as saídas dos dois regressores (média ponderada pelo R² de validação). Pode reduzir
variância sem custo de treinamento adicional.

**8. Calibração de incerteza**
Adicionar estimativa de incerteza via Monte Carlo Dropout ou ensembles para reportar intervalos
de confiança na predição de deg_pct — útil para aplicação prática.

**9. Normalização por BatchNorm/LayerNorm no LSTM**
Testar LayerNorm entre camadas LSTM para estabilizar treinamento e possivelmente melhorar R².

---

## Estado atual: está na melhor forma possível?

**Não para o NARX.** O regressor com R²=0.079 está essencialmente sem poder preditivo — precisa de
arquitetura mais rica ou delay maior. O classificador com 97% está adequado para o TCC.

**Para o LSTM, está próximo do teto dado o dataset atual.** R²=0.931 e 100% no classificador são
resultados fortes. O principal risco é que o dataset com deg_pct discreto e constante por sim
subestime a dificuldade real do problema. Se o objetivo do TCC é mostrar viabilidade da abordagem,
os resultados já são suficientes. Se o objetivo é extrapolação para condições reais, é necessário
validar com dados de variação temporal de degradação.

**Recomendação para o TCC:** reportar LSTM como modelo principal, NARX como baseline comparativo,
e discutir a limitação do alvo discreto constante por simulação.
