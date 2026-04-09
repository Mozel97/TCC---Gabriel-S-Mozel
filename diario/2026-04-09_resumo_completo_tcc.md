# Diário — 2026-04-08 a 2026-04-09 | Resumo Completo do Desenvolvimento

> **Propósito:** documento de referência para o TCC, cobrindo todo o ciclo de desenvolvimento
> desde a infraestrutura de dados até os resultados de generalização e a decisão de migração.
> Inclui decisões técnicas, bugs encontrados, soluções aplicadas e estado atual de cada artefato.

---

## 1. Contexto Geral do TCC

**Título provisório:** Detecção de Degradação de Suspensão Veicular via Vibração e Aprendizado de Máquina

**Objetivo:** Dado um veículo em movimento sobre uma pista estocástica, identificar o tipo de pista
(ISO 8608: A/B/C/D) e estimar o percentual de degradação da suspensão (50–100%) usando apenas
acelerômetros instalados no chassi e no assento. O sistema deve funcionar em tempo real ou
quasi-real com dois sensores práticos de campo.

**Modelo físico subjacente:** modelo biodinâmico veicular de 20 graus de liberdade (Fedatto, 2019)
que inclui dinâmica do chassi, assento e corpo humano. As simulações geram séries temporais de
acelerações no chassi, assento e cérebro, além das posições e velocidades de cada grau de liberdade.

---

## 2. Arquitetura do Pipeline de ML

### 2.1 Design de Dois Estágios (Two-Stage Pipeline)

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

### 2.2 Arquitetura NARX

- **Tipo:** MLP com tapped-delay embedding (≡ `myNeuralNetworkFunction.m` do MATLAB)
- **Delay:** d=2 → cada amostra t inclui x[t], x[t-1], x[t-2]
- **Estágio 1:** input=5×3=15, hidden=10 (tanh), output=4 logits → CrossEntropyLoss
- **Estágio 2:** input=6×3=18, hidden=32 (tanh), output=1 → MSELoss
- **Padding:** zeros para os d primeiros timesteps de cada simulação (≡ `Xi=zeros` do MATLAB)
- **Normalização:** MinMaxScaler [-1, 1] (≡ `mapminmax` do MATLAB)

### 2.3 Arquitetura LSTM

- **Tipo:** LSTM empilhado com 2 camadas
- **SEQ_LEN:** 10 janelas de 0.5s = 5 segundos de contexto temporal
- **Estágio 1:** LSTM(input=5, hidden=32, layers=2, dropout=0.2) + Linear(32, 4)
- **Estágio 2:** LSTM(input=6, hidden=32, layers=2, dropout=0.2) + Linear(32, 1)
- **Janela deslizante:** stride=1 dentro de cada simulação
- **Normalização:** mesmos scalers do NARX (ajustados no treino)

### 2.4 Features de Entrada (versão final)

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

### 2.5 Estratégia de Treinamento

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

## 3. Design of Experiments (DoE)

### 3.1 Espaço de Simulação

| Fator          | Valores                        | N   |
|----------------|-------------------------------|-----|
| pista_cn       | A(1), B(2), C(3), D(4)        | 4   |
| vel_kmh        | 20, 40, 60, 80, 100, 120      | 6   |
| deg_pct        | 50, 60, 70, 80, 90, 100       | 6   |

Total por seed: 4 × 6 × 6 = **144 simulações**

`deg_pct=100` = suspensão intacta (k1, c1 nominais)
`deg_pct=50`  = suspensão com 50% de degradação (k1 e c1 reduzidos)

### 3.2 Janelamento Temporal

Cada simulação gera ~200 s de dados amostrados a 2 Hz (features extraídas em janelas de 0.5s).
Total de janelas por simulação: ~400 timesteps.

### 3.3 Features Calculadas por Janela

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

### 3.4 Perfis de Pista (ISO 8608)

Gerados via `perfilestrada.py` com síntese espectral (PSD por classe ISO).

**Bug crítico descoberto e corrigido:** `perfilestrada()` usava internamente
`rng_local = np.random.default_rng(seed=0)` fixo. Alterar `np.random.seed()` globalmente não
tinha efeito. Correção: passar `seed=seed_base + sim_id` como argumento direto para a função.

### 3.5 Seeds de Dados

```python
# Treino (3 seeds) — armazenados em resultados/, resultados_15/, resultados_35/
run_doe("resultados",    seed_base=1,  sim_id_offset=0)     # sim_ids 0–143
run_doe("resultados_15", seed_base=15, sim_id_offset=1000)  # sim_ids 1000–1143
run_doe("resultados_35", seed_base=35, sim_id_offset=2000)  # sim_ids 2000–2143

# Teste independente (5 seeds) — armazenados em dados/resultados_{seed}/
for seed in [10, 20, 30, 40, 50]:
    run_doe(f"dados/resultados_{seed}", seed_base=seed)
```

Os `sim_id_offset` garantem IDs únicos ao concatenar CSVs de diferentes seeds no treino.

---

## 4. Divisão dos Dados (Split Strategy)

### 4.1 Problema com o Split Original

O split original usava `GroupShuffleSplit` com `pista_cn` como grupo, resultando em:
- Treino: sims de pistas A e C
- Val: sims de pista B
- Teste: sims de pista D

O classificador nunca viu B e D no treino → 0% a 9% de acurácia. Erro estrutural, não de arquitetura.

### 4.2 Split Corrigido (Estratificado por Simulação)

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

## 5. Resultados Experimentais

### 5.1 Resultados Após Correção do Split (seed_base=1 apenas)

#### Estágio 1 — Classificador de Via

| Modelo | Treino Acc | Val Acc  | Teste Acc | F1 Teste | Early Stop |
|--------|-----------|----------|----------|----------|------------|
| NARX   | 98.68%    | 97.32%   | 97.39%   | 0.9739   | epoch 351  |
| LSTM   | 99.98%    | 100.00%  | 100.00%  | 1.0000   | epoch 95   |

Padrão de erros NARX: confusão entre pistas adjacentes (A↔B, B↔C, C↔D). Pista D com melhor
recall por ter PSD mais distinta.

#### Estágio 2 — Regressor de Degradação (pista real, seed=1)

| Modelo | RMSE Treino | RMSE Val | RMSE Teste | R² Teste | ΔRMSE Cascata |
|--------|------------|---------|-----------|----------|---------------|
| NARX   | 15.13%     | 16.17%  | 16.39%    | 0.079    | +0.13%        |
| LSTM   | 2.88%      | 4.82%   | 4.48%     | 0.931    | 0.00%         |

ΔRMSE≈0 para LSTM porque classificador acertou 100% das pistas de teste.

### 5.2 Resultados de Inferência em Seeds Independentes (seeds 10,20,30,40,50)

#### Estágio 1 — Classificador generaliza bem

| Dataset   | NARX Acc | NARX F1 | LSTM Acc | LSTM F1 |
|-----------|---------|---------|---------|---------|
| Média     | 93.18%  | 0.9317  | 98.56%  | 0.9856  |
| Desvio    | ±0.15%  | —       | ±0.22%  | —       |

#### Estágio 2 — Regressor colapsa em seeds independentes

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

## 6. Evolução do Feature Engineering

### 6.1 Features Originais (descartadas)

```
rms_acc_chassi_win    — absoluto, varia com perfil
rms_acc_assento_win   — absoluto, varia com perfil
rms_acc_cerebro_win   — absoluto, sensor impraticável (requer acelerômetro na cabeça do ocupante)
peak_acc_assento      — absoluto, varia com perfil
kurtosis_assento      — adimensional ✓ (mantida)
crest_assento         — adimensional ✓ (mantida)
```

### 6.2 Features Adicionadas

```
transm_assento = rms_acc_assento / rms_acc_chassi
    → captura transferência de energia pela suspensão
    → independente da amplitude absoluta do perfil

peak_rel_chassi = peak_acc_assento / (rms_acc_chassi + 1e-12)
    → razão pico-relativo, adimensional
    → ε=1e-12 evita divisão por zero
```

### 6.3 Justificativa para o TCC

A suspensão atua como filtro mecânico entre pista e assento. Quando k1 e c1 degradam:
- A transmissibilidade `transm_assento` aumenta (menos atenuação)
- O fator de crista muda (picos relativos maiores)
- A kurtosis muda (distribuição de acelerações mais leptocúrtica)

Esses efeitos são independentes da amplitude de excitação da pista, pois são razões.
Com features adimensionais, o modelo deve aprender a relação física, não os valores absolutos.

---

## 7. Bugs Críticos Encontrados e Corrigidos

### Bug 1 — Split desbalanceado (mais grave)

**Sintoma:** 0% de acurácia no classificador em val e teste.

**Causa:** `GroupShuffleSplit(groups=df["pista_cn"])` colocava todas as sims de uma pista num
único split. Treino via A+C, val via B, teste via D.

**Correção:** estratificar por `(pista_cn × deg_pct)`, distribuindo 4/1/1 sims de cada grupo.

**Impacto:** transformou completamente os resultados — de 0% para 97-100% no classificador.

### Bug 2 — Seed não afetava perfis de pista

**Sintoma:** rodar duas seeds diferentes produzia logs idênticos (mesmas acelerações).

**Causa:** `perfilestrada.py` usava `rng_local = np.random.default_rng(seed=0)` fixo
internamente. Chamadas de `np.random.seed()` externas não tinham efeito.

**Correção:** passar `seed=seed_base + sim_id` como argumento direto:
```python
perfilestrada(..., seed=seed_base + sim_id)
```

**Impacto:** dados gerados com seeds diferentes agora produzem realizações distintas do perfil
estocástico ISO 8608.

### Bug 3 — classification_report com classes ausentes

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

### Bug 4 — LSTMClassifier não aceitava argumento seq_len

**Sintoma:** `TypeError: LSTMClassifier.__init__() got an unexpected keyword argument 'seq_len'`

**Causa:** o checkpoint salvo incluía `seq_len` no dict `config`, mas `__init__` não tinha esse
parâmetro.

**Correção em `Inferencia_Dados.py`:**
```python
cfg_lc = {k: v for k, v in cfg_lc.items() if k != "seq_len"}
model_lc = LSTMClassifier(**cfg_lc)
```

### Bug 5 — Disco cheio ao gerar seed=15

**Sintoma:** `OSError: [Errno 28] No space left on device` em `np.savez_compressed()`

**Causa:** cada simulação gera ~15MB em `.npz`. 144 sims × 15MB ≈ 2.2GB por seed.
O disco local estava cheio.

**Decisão:** migrar todo o treinamento e geração de dados para Databricks.

### Bug 6 — Git push falhou com HTTP 500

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

## 8. Estado Atual dos Arquivos

### `Python/DoE_Simulacoes.py`

Refatorado para aceitar `run_doe(output_dir, seed_base, max_sims=None, sim_id_offset=0)`.
`__main__` roda 3 seeds de treino + 5 seeds de teste independentes.

Calculado `peak_rel_chassi = pk_s / (rms_c + 1e-12)` no loop de extração de features.

### `Python/NARX_Pipeline.py`

- Features: 5 adimensionais (transm, kurtosis, crest, peak_rel_chassi, vel_kmh) + pista para S2
- Split corrigido via `split_by_degradation()` estratificado por (pista × deg_pct)
- Multi-seed: carrega `DATA_CSVS = [resultados/, resultados_15/, resultados_35/]`
- N_FEATS_S1=5, N_FEATS_S2=6, DELAY=2, N_HIDDEN_S1=10, N_HIDDEN_S2=32
- Checkpoints salvos em `Python/models/narx_classifier.pt` e `narx_regressor.pt`

### `Python/LSTM_Pipeline.py`

- Mesmas features e split do NARX
- N_FEATS_S1=5, N_FEATS_S2=6, SEQ_LEN=10, HIDDEN_SIZE=32, NUM_LAYERS=2
- Checkpoints: `lstm_classifier.pt` e `lstm_regressor.pt`

### `Python/Inferencia_Dados.py`

Script de inferência em dados independentes. Carrega 4 modelos + 6 scalers de `Python/models/`.
Auto-descobre pastas `dados/resultados_*/`. Avalia ambos os estágios com pista real e em cascata.
Aplica fix do argumento `seq_len`.

### `Python/perfilestrada.py`

Aceita `seed` como argumento (corrigido para não usar seed fixo interno).

### `Python/notebook.ipynb`

Notebook para exploração de dados. Células:
1. Listar arquivos `.npz` em `resultados/`
2. Inspecionar shapes e chaves de um `.npz`
3. Plotar acelerações (chassi/assento/cérebro) ao longo do tempo
4. Plotar perfis de pista (Ub) e deslocamentos (xt)
5. Comparar múltiplos graus de degradação para a mesma pista e velocidade
6. Carregar `dataset_ML.csv` e plotar histogramas de features por classe de pista

### `.gitignore`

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

## 9. Decisões de Design com Justificativa para o TCC

### 9.1 Por que two-stage (não end-to-end)?

Fisicamente: amplitude de vibração = f(pista, velocidade, degradação). Sem separar o efeito
da pista, o regressor tentaria mapear diretamente aceleração → degradação, o que é
fisicamente indeterminado para pistas desconhecidas.

Do ponto de vista de engenharia: o sistema produz dois outputs úteis independentemente —
tipo de pista (diagnóstico de infraestrutura) e degradação (diagnóstico de veículo).

### 9.2 Por que features adimensionais?

Um sensor de campo não conhece a priori o perfil de pista. Se o modelo aprende `rms_assento`
absoluto → degradação, ele só funciona para realizações do mesmo perfil estocástico visto
no treino. Features adimensionais (razões) capturam propriedades do sistema mecânico, não da
excitação.

### 9.3 Por que NARX como baseline e não apenas LSTM?

O NARX é historicamente a abordagem de referência do laboratório (baseada no `myNeuralNetworkFunction.m`
do MATLAB). Mantê-lo como baseline permite comparação direta com trabalhos anteriores e justifica
a escolha do LSTM como modelo principal.

### 9.4 Por que deg_pct discreto (6 valores)?

O modelo físico recebe k1/c1 como parâmetros de entrada. Usar 6 níveis discretos evita
interpolação não-linear nos parâmetros físicos e facilita a aquisição de dados experimentais
(pontos de calibração bem definidos). A natureza discreta não invalida a regressão — o MSE ainda
é uma função de perda válida para alvos discretos espaçados uniformemente.

### 9.5 Por que teacher forcing no Estágio 2?

Durante o treino, passar `pista_cn` real ao Estágio 2 evita que erros do Estágio 1 (em épocas
iniciais de treino) contaminem o gradiente do Estágio 2. Permite treinar os dois estágios
independentemente e depois avaliar o impacto do cascateamento via ΔRMSE.

### 9.6 Por que MinMaxScaler [-1, 1] e não StandardScaler?

Para manter equivalência com o pipeline MATLAB de referência (`mapminmax`), que normaliza para
[-1, 1]. A ativação `tanh` satura em ±1, então alimentar o modelo com entradas no mesmo range
é consistente com a escolha de ativação.

---

## 10. Estado do Código vs. Dados

### O que está commitado no Git

- Todos os scripts Python (`DoE_Simulacoes.py`, `NARX_Pipeline.py`, `LSTM_Pipeline.py`,
  `Inferencia_Dados.py`, `perfilestrada.py`)
- Notebook (`notebook.ipynb`)
- Diários (`diario/`)
- `.gitignore`

### O que está ignorado (local apenas)

- `resultados/` — seed=1 (144 sims × ~15MB = ~2.2GB) — gerado e existente localmente
- `resultados_15/` — seed=15 — **NÃO GERADO** (disco cheio)
- `resultados_35/` — seed=35 — **NÃO GERADO** (disco cheio)
- `dados/resultados_*` — seeds de teste — **NÃO GERADOS** (disco cheio)
- `Python/models/` — checkpoints treinados com features antigas (features pré-adimensionalização)

### Importante: modelos desatualizados

Os checkpoints em `Python/models/` foram treinados com as features originais (RMS absolutos).
Com a mudança para features adimensionais, os modelos precisam ser re-treinados do zero.
Os scripts já estão atualizados — apenas re-executar após gerar os dados no Databricks.

---

## 11. Plano de Continuação no Databricks

### 11.1 Sequência de Execução

```
1. DoE_Simulacoes.py  → gerar resultados/ (seed=1), resultados_15/ (seed=15),
                         resultados_35/ (seed=35), dados/resultados_{10,20,30,40,50}
2. NARX_Pipeline.py   → treinar com 3 seeds concatenados, salvar modelos/scalers
3. LSTM_Pipeline.py   → idem para LSTM
4. Inferencia_Dados.py → avaliar generalização em seeds 10,20,30,40,50
```

### 11.2 Hipótese a Validar

Com features adimensionais (transm, kurtosis, crest, peak_rel_chassi) e treinamento multi-seed
(1, 15, 35), o regressor deve generalizar para seeds independentes (10, 20, 30, 40, 50).

**Resultado esperado:**
- Estágio 1: manter ≥93% NARX, ≥98% LSTM
- Estágio 2: R² positivo (>0.5) em seeds independentes

### 11.3 Configuração no Databricks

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

### 11.4 Experimentos Adicionais Recomendados para o TCC

1. **Ablation study de features:** comparar desempenho com e sem cada feature adimensional
2. **Classificação de deg_pct em vez de regressão:** CrossEntropyLoss com 6 classes discretas
3. **K-fold cross-validation (k=5):** intervalos de confiança mais robustos com 24 sims de teste
4. **Delay maior no NARX:** delay=2 → 5 ou 10 para capturar mais contexto temporal
5. **Features espectrais:** razão de energia em bandas 1-4 Hz vs. 4-8 Hz (frequências de ressonância)

---

## 12. Cronologia dos Principais Eventos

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

## 13. Referências Técnicas do Projeto

- **Fedatto (2019):** modelo biodinâmico de 20-DOF para veículo com ocupante
- **ISO 8608:** classificação de perfis de pista por PSD (A=mais lisa, D=mais rugosa)
- **NARX reference:** `myNeuralNetworkFunction.m` — MLP com tapped-delay, equivalente ao MATLAB
- **mapminmax equivalência:** `sklearn.preprocessing.MinMaxScaler(feature_range=(-1, 1))`
- **Transmissibilidade:** H(f) = X_saída(f) / X_entrada(f) — razão entre PSD de saída e entrada

---

*Fim do resumo. Próximo passo: reproduzir este ambiente no Databricks e executar o pipeline
completo com features adimensionais e 3 seeds de treino.*
