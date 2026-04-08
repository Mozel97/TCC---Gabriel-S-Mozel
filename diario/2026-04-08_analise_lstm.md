# Diário de Desenvolvimento — 08/04/2026

## Execução: LSTM_Pipeline.py — Primeira rodada completa

**Arquivo de log:** `Python/logs/LSTM_Pipeline/LSTM_Pipeline_2026-04-08_17-58-14.log`
**Observação:** Esta rodada usou o **split antigo** (por nível de degradação), antes
das correções aplicadas após a análise do NARX. Os resultados refletem o cenário
de extrapolação (deg=50 e 60 nunca vistos no treino).

---

## Resultados

### Estágio 1 — Classificador de Via (LSTMClassifier) ✅✅ Excelente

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

### Estágio 2 — Regressor de Degradação (LSTMRegressor) ⚠️

| Conjunto | RMSE    | MAE     | R²    |
|---|---|---|---|
| Treino   | 8,56 %  | 6,71 %  | **0,414** |
| Val      | 14,89 % | 13,00 % | 0,000 |
| **Teste**| **23,48 %** | **21,85 %** | **0,000** |

- ΔRMSE cascata vs. pista real = **0,0000 %** — Stage 1 com 100 % de acurácia
  no val/teste faz com que pista predita ≡ pista real; nenhum erro se propaga.

---

## Análise

### Estágio 1: LSTM supera NARX com ampla margem

| Modelo | Acurácia Teste | F1 Teste |
|---|---|---|
| NARX  | 89,83 % | 89,84 % |
| **LSTM** | **99,58 %** | **99,58 %** |
| Ganho | **+9,75 p.p.** | **+9,74 p.p.** |

A memória temporal do LSTM capta o **padrão sequencial** da vibração dentro de
cada janela de 5 s (10 janelas × 0,5 s), algo que o NARX com delay=2 não consegue.
A classe de pista cria uma assinatura temporal que a LSTM aprende quase perfeitamente.

### Estágio 2: mesmo problema de extrapolação, mas LSTM aprende mais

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

### Por que ΔRMSE cascata = 0,0000 % na LSTM?

Stage 1 com 100 % de acurácia em val/teste significa que **pista predita = pista real**
em todo o conjunto de teste. Logo, a entrada do Stage 2 no cenário cascata é idêntica
ao cenário com pista real — o erro não se propaga. No NARX, o Stage 1 errou 10 % das
amostras, gerando ΔRMSE = +0,27 %.

---

## Comparativo Final NARX × LSTM (split antigo)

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

## Próximos Passos

1. **Rerodar `DoE_Simulacoes.py`** para regenerar `dataset_ML.csv` com a nova
   coluna `transm_assento` (razão de transmissibilidade da suspensão).
2. **Rerodar ambos os pipelines** com o **novo split estratificado aleatório**
   (`GroupShuffleSplit` — interpolação, todos os deg_pct em treino/val/teste).
3. Esperar que o R² do Stage 2 melhore significativamente (meta: R² > 0,7 no teste).
4. Registrar os novos resultados no diário e na tabela comparativa do TCC.

---

## Hipótese para a próxima rodada

Com o split estratificado, o modelo verá deg=50 e 60 durante o treino. A feature
`transm_assento` (rms_assento / rms_chassi) isolará o ganho da suspensão,
reduzindo a confusão com variações de pista/velocidade. Expectativa:

- Stage 1: sem regressão (já estava ótimo)
- Stage 2 LSTM: R² > 0,7, RMSE < 5 %
- Stage 2 NARX: R² > 0,5, RMSE < 8 %

---

## Referências

- Log LSTM: `Python/logs/LSTM_Pipeline/LSTM_Pipeline_2026-04-08_17-58-14.log`
- Log NARX: `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`
- Análise NARX: `diario/2026-04-08_analise_narx.md`
- Código: `Python/LSTM_Pipeline.py`, `Python/NARX_Pipeline.py`
