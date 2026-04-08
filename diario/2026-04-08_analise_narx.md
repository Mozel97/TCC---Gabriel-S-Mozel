# Diário de Desenvolvimento — 08/04/2026

## Execução: NARX_Pipeline.py — Primeira rodada completa

**Arquivo de log:** `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`

---

## Resumo dos Resultados

### Estágio 1 — Classificador de Via (NARXClassifier) ✅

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

### Estágio 2 — Regressor de Degradação (NARXRegressor) ❌

| Conjunto | RMSE    | MAE     | R²    |
|---|---|---|---|
| Treino   | 10,96 % | 9,67 %  | 0,039 |
| Val      | 24,02 % | 23,96 % | 0,000 |
| **Teste**| **33,76 %** | **33,72 %** | **0,000** |

- R² = 0 em val e teste: o modelo está **prevendo a média constante**, sem aprendizado.
- Early stop na época 77, melhor em epoch 47 — val_loss nunca reduziu de forma
  significativa após o início.

---

## Diagnóstico: Causas do Fracasso do Estágio 2

### 1. Divisão dos dados por degradação cria problema de extrapolação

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

### 2. Features de janela não discriminam deg_pct com clareza

RMS, kurtosis e fator de crista são fortemente influenciados pela **classe da pista**
e pela **velocidade**. A degradação da suspensão altera os sinais de forma mais sutil
(mudança na transmissibilidade). Com as 8 features atuais, o sinal de degradação é
mascarado pela variabilidade de pista/velocidade.

Feature promissora não incluída:
- **Razão de transmissibilidade:** `rms_assento / rms_chassi` — isola a ganho da
  suspensão independente da excitação de entrada. Sensível a k1/c1.

### 3. Capacidade do modelo muito pequena para regressão

NARX com 10 neurônios e 24 entradas (delay=2, 8 features) tem capacidade limitada.
Para classificação com 4 classes bem separadas (Estágio 1) é suficiente. Para
regressão contínua com covariáveis ruidosas (Estágio 2) pode ser insuficiente.

---

## Ações Corretivas Planejadas

### Ação 1 — Trocar o split para estratificado aleatório por simulação

Em vez de reservar `deg_pct` inteiros para val/teste, usar `GroupShuffleSplit`
agrupando por `sim_id` e estratificando por `pista_cn`. Isso garante que todos os
6 níveis de degradação apareçam nos três conjuntos, transformando o problema de
**extrapolação → interpolação**.

```
Divisão proposta: 70 % treino | 15 % val | 15 % teste
                  ≈ 100 sims  |  22 sims  |  22 sims
```

### Ação 2 — Adicionar feature de transmissibilidade

Criar a coluna `transm_assento = rms_acc_assento_win / rms_acc_chassi_win` no
dataset, tanto em `DoE_Simulacoes.py` quanto nos pipelines de treinamento.
Esta razão normaliza a excitação de entrada e é diretamente proporcional à
função de transferência da suspensão, que depende de k1 e c1.

### Ação 3 — Aumentar capacidade do NARXRegressor

Elevar `N_HIDDEN` de 10 para **32** neurônios no regressor (mantendo o classificador
em 10 para consistência com a referência MATLAB).

---

## Próximos Passos

1. ✅ Implementar as 3 ações acima em `NARX_Pipeline.py`
2. Rodar `LSTM_Pipeline.py` e comparar com NARX revisado
3. Comparar as duas arquiteturas nas mesmas condições de split e features
4. Documentar resultados no TCC: tabela comparativa NARX × LSTM

---

## Referências

- Log completo: `Python/logs/NARX_Pipeline/NARX_Pipeline_2026-04-08_17-32-45.log`
- Código: `Python/NARX_Pipeline.py`
- Dataset: `resultados/dataset_ML.csv` (8.496 janelas, 144 simulações)
