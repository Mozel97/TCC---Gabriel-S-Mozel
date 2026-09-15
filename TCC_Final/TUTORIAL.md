# TUTORIAL — Como gerar dados, treinar, validar e testar

Guia direto. Para a fundamentação teórica, ver `00_DOCUMENTACAO/`.

---

> **Atualização de 14/09/2026 — leia antes.**
>
> - **Para diagnosticar um registro ou uma pasta**, use `06_EXEMPLOS/diagnosticar.py`
>   — roda de qualquer diretório e traz seis exemplos com as saídas esperadas
>   (`06_EXEMPLOS/README.md`, e o Apêndice A.7 do relatório).
> - **Onde executar o resto:** os scripts de treino e análise procuram `dados/` e
>   `models/` ao lado de si. Essa organização existe em `Python/`, não em
>   `01_CODIGO/`, que é a cópia arquivada. Rode a partir de `Python/`.
> - O `Teste_Final.py` quebra com graus fora da grade de 10 p.p. (`KeyError`);
>   use modo cego (`degNA`) ou o `diagnosticar.py`.
> - Os exemplos de `05_INTERCAMBIO/exemplos/` são anteriores à correção do
>   simulador e dão 15–20 p.p. de erro com os modelos atuais.
> - Para dados de celular, o modelo **genérico**: o sistema final não tolera ruído
>   de sensor (1,6 → 14,6 p.p. a 300 µg/√Hz).

## 0. Ambiente (uma vez)

```bash
cd TCC---Gabriel-S-Mozel/Python
python3 -m venv .venv
./.venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch
./.venv/bin/pip install -r requirements.txt
```

Sempre execute com `./.venv/bin/python`, **não** com `python3` do sistema —
os pacotes estão só no venv.

```bash
./.venv/bin/python -c "import torch, sklearn, joblib, matplotlib; print('ok')"
```

No VSCode: `Ctrl+Shift+P` → *Python: Select Interpreter* → escolher
`Python/.venv/bin/python`.

---

## 1. Gerar dados

### 1.1 Com séries temporais completas (`.npz`)

```python
import DoE_Simulacoes as doe

doe.run_doe("dados/minha_campanha", seed_base=700, seed_group_size=6)
```

| Parâmetro | O que faz | Valor recomendado |
|---|---|---|
| `output_dir` | pasta de saída | `dados/<nome>` |
| `seed_base` | semente base; controla os perfis de via | qualquer inteiro **não usado antes** |
| `seed_group_size` | quantas simulações consecutivas compartilham o perfil de via | **6** (= nº de níveis de degradação) |
| `max_sims` | limita o nº de simulações (teste rápido) | `None` (todas as 144) |
| `sim_id_offset` | desloca o `sim_id` gravado, evita colisão ao concatenar | `0`, `1000`, `2000`… |

> **Use sempre `seed_group_size=6`** para experimentos de degradação. Com o
> padrão `1` cada simulação sorteia um perfil de via diferente, e o ruído da via
> mascara o efeito da degradação (ver `00_DOCUMENTACAO/03_…md`, Seção 3.3).

Saída: 144 `.npz` (2,1 GB) + `dataset_ML.csv` + `doe_log.csv`. Tempo ≈ 6 min.

Teste rápido (6 simulações, ~15 s):

```python
doe.run_doe("dados/teste", seed_base=999, seed_group_size=6, max_sims=6)
```

### 1.2 Com features MFCC (recomendado — sem `.npz`)

```bash
./.venv/bin/python gerar_dataset_mfcc.py <seed_base> <seed_idx> [passo_pp] [quadros_s]
```

| Argumento | Significado | Exemplo |
|---|---|---|
| `seed_base` | semente da rodada | `5000` |
| `seed_idx` | índice da rodada (garante `sim_id` único entre rodadas) | `100` |
| `passo_pp` | passo da grade de degradação, em p.p. (opcional, default 10) | `5` → 11 níveis |
| `quadros_s` | comprimentos de quadro do MFCC, em segundos, separados por vírgula | `10,15` |

Exemplos:

```bash
# grade padrão de 10 pp (6 níveis), quadro de 5 s -> dados/mfcc/
./.venv/bin/python gerar_dataset_mfcc.py 1000 0

# grade de 5 pp (11 níveis), quadro de 5 s -> dados/mfcc_5pp/
./.venv/bin/python gerar_dataset_mfcc.py 5000 100 5

# grade de 5 pp, quadros de 10 s E 15 s na mesma passada
#   -> dados/mfcc_5pp_f10/ e dados/mfcc_5pp_f15/
./.venv/bin/python gerar_dataset_mfcc.py 5000 100 5 10,15
```

> Vários comprimentos de quadro **na mesma chamada** custam quase nada: o tempo é
> da integração de Newmark, não da FFT. Sempre gere todos os que for comparar de
> uma vez — assim usam exatamente as mesmas simulações.

### 1.3 Várias rodadas em paralelo

```bash
# 30 rodadas, 4 processos, grade de 5 pp, quadro de 10 s
for i in $(seq 0 29); do echo "$((5000 + i*100)) $((100 + i)) 5 10"; done | \
  xargs -P 4 -n 4 env OMP_NUM_THREADS=1 ./.venv/bin/python gerar_dataset_mfcc.py
```

`OMP_NUM_THREADS=1` é obrigatório: as matrizes são 20×20 e a paralelização
interna do BLAS gera contenção entre os processos.

Tempos aproximados (4 processos):

| Grade | Sims/rodada | 1 rodada | 30 rodadas |
|---|---|---|---|
| 10 pp (6 níveis) | 144 | ≈4,7 min | ≈35 min |
| 5 pp (11 níveis) | 264 | ≈8,3 min | ≈65 min |

### 1.4 Mudar os níveis do DoE

Os fatores ficam no topo de `DoE_Simulacoes.py`:

```python
pista_classes   = ["A", "B", "C", "D"]                  # classes ISO 8608
velocidades_kmh = [20, 40, 60, 80, 100, 120]            # km/h
degradacoes     = [100, 90, 80, 70, 60, 50]             # % de saúde
```

Para mudar sem editar o arquivo (o gerador de MFCC já faz assim):

```python
import DoE_Simulacoes as doe
doe.degradacoes     = list(range(100, 49, -5))   # 11 níveis, 5 em 5
doe.velocidades_kmh = [40, 80, 120]              # só 3 velocidades
doe.run_doe("dados/custom", seed_base=800,
            seed_group_size=len(doe.degradacoes))   # sempre = nº de níveis
```

> **`seed_group_size` deve sempre ser igual a `len(doe.degradacoes)`**, porque a
> degradação é o laço mais interno. Errar isso quebra o delineamento pareado.

---

## 2. Treinar

Todos os scripts gravam log em `logs/<script>/` e artefatos em `models/<nome>/`.

### 2.1 Estágio 1 — classe da via

```bash
./.venv/bin/python LSTM_Pipeline.py      # LSTM  — F1 = 0,99
./.venv/bin/python NARX_Pipeline.py      # NARX  — F1 = 0,90 (linha de base)
```

Requer `dataset_ML.csv` nos caminhos configurados em `DATA_CSVS`, no topo do
script.

### 2.2 Estágio 2 — degradação

```bash
# RECOMENDADO: regressão Ridge (melhor resultado, ~2 s)
./.venv/bin/python Regressao_Degradacao_Pipeline.py [subdir] [passo_pp]

# rede neural com perdas ordinal e física (~8 min)
./.venv/bin/python PINN_Degradacao_Pipeline.py [subdir]
```

Exemplos:

```bash
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc 10          # grade 10 pp
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc_5pp_f10 5   # grade 5 pp, quadro 10 s
./.venv/bin/python PINN_Degradacao_Pipeline.py mfcc_5pp_f10
```

O número de classes é **deduzido dos dados** — não precisa configurar.

### 2.3 Ajustar hiperparâmetros

**Ridge** (`Regressao_Degradacao_Pipeline.py`): só há um hiperparâmetro, e ele é
escolhido sozinho por validação cruzada interna:

```python
modelo = RidgeCV(alphas=np.logspace(-2, 3, 20))
```

**PINN** (`PINN_Degradacao_Pipeline.py`, topo do arquivo):

```python
HIDDEN, EMB_DIM, DROPOUT = 64, 32, 0.3
LR, WEIGHT_DECAY         = 1e-3, 1e-4
MAX_EPOCHS, PATIENCE     = 400, 50

GRID_LAMBDA_ORD  = [0.0, 0.1, 0.3, 0.6, 1.0]   # peso da perda ordinal
GRID_LAMBDA_PHYS = [0.1, 0.3]                   # cabeça física
GRID_LAMBDA_RES  = [0.05, 0.2]                  # resíduo físico
N_REPEATS = 3                                   # inicializações por config
```

A varredura é automática, em duas etapas, sempre selecionada pelo **F1 de
validação**.

### 2.4 Mudar as features do MFCC

No topo de `gerar_dataset_mfcc.py`:

```python
N_MFCC  = 10     # nº de coeficientes retidos
N_MELS  = 24     # filtros no banco mel
F_MIN   = 0.5    # Hz
F_MAX   = 50.0   # Hz — banda da dinâmica veicular
FRAME_S = 5.0    # s  — resolução = 1/FRAME_S
HOP_S   = 2.5    # s
```

Mudar qualquer um exige **regerar os dados** (campanhas C–F não guardam `.npz`).
Se for experimentar features sobre sinal bruto sem re-simular, use a campanha B,
que tem os 144 `.npz`.

---

## 3. Validar e testar

### 3.1 Protocolo

O split é **por rodada** (`seed_base`), não por simulação: 60 % treino / 20 %
validação / 20 % teste. Validação e teste usam perfis de via que o modelo nunca
viu — teste de generalização mais rigoroso.

```python
seeds = sorted(df.seed_base.unique())
treino    = seeds[:int(.6*n)]
validacao = seeds[int(.6*n):int(.8*n)]
teste     = seeds[int(.8*n):]
```

Regras seguidas em todos os pipelines:

1. Normalizadores (`StandardScaler`, `OneHotEncoder`) ajustados **só no treino**.
2. Seleção de modelo e hiperparâmetros **só pela validação**.
3. Teste tocado **uma vez**, ao final.
4. Nunca usar `k1_Nm` / `c1_Nsm` como feature — são função determinística do
   alvo (vazamento).

### 3.2 Métricas

| Métrica | O que mede | Quando usar |
|---|---|---|
| **Erro médio [p.p.]** | erro absoluto em pontos percentuais de degradação | **métrica principal** — comparável entre grades |
| Acerto exato | predição na classe correta | depende da grade escolhida |
| **±1 classe** | predição na classe correta ou adjacente | tolerância operacional |
| F1 macro | média dos F1 por classe | comparar com literatura de classificação |
| R², Spearman | qualidade da estimativa contínua | modelos de regressão |

> Cuidado ao comparar "±1 classe" entre grades: na de 10 pp significa ±10 p.p.;
> na de 5 pp, ±5 p.p. Para comparação justa, use **erro em p.p.**

### 3.3 Comparar todos os modelos e gerar as figuras

```bash
./.venv/bin/python Comparacao_Modelos.py
```

Reavalia Ridge, Random Forest (regressor e classificador) e regressão logística
sobre as mesmas features e o mesmo split, lê as métricas já salvas da PINN, e
gera:

- `TCC_Final/03_RESULTADOS/metricas/comparacao_modelos.csv`
- `TCC_Final/03_RESULTADOS/figuras/*.png` (10 figuras)

### 3.4 Aplicar um modelo treinado a dados novos

```python
import joblib, pandas as pd, numpy as np

base = "TCC_Final/03_RESULTADOS/modelos_treinados/regressao_mfcc"
modelo = joblib.load(f"{base}/ridge_mfcc.pkl")
scaler = joblib.load(f"{base}/scaler.pkl")
ohe    = joblib.load(f"{base}/onehot_pista.pkl")

df = pd.read_csv("dados/mfcc/mfcc_seed3900.csv")
cols = [c for c in df.columns if c.startswith("mfcc_")]
X = np.hstack([df[cols].values, df[["vel_kmh"]].values,
               df[["vel_kmh"]].values**2, ohe.transform(df[["pista_cn"]])])

deg = modelo.predict(scaler.transform(X))     # estimativa contínua, em %
print(np.abs(deg - df.deg_pct.values).mean(), "p.p. de erro")
```

---

## 3.5 Testar com simulações externas (do professor)

Formato de troca: um CSV por simulação com `a1, a8, vel_kmh, pista, deg_pct, fs`.
**`pista` e `deg_pct` são gabarito** — nenhum modelo os recebe; a classe da via é
predita pelo Estágio 1 e é essa predição que alimenta o Estágio 2.

```bash
# converter .npz do projeto para o formato (para enviar, ou para testar)
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_fixedphase /tmp/envio --n 20

# teste cego, sem gabarito de degradação
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_10 /tmp/cego --n 20 --cego

# rodar a cadeia completa sobre os arquivos recebidos
./.venv/bin/python Teste_Final.py /tmp/recebido
```

Saída: `predicoes.csv`, `metricas.json` e log com as matrizes de confusão do
Estágio 1 e de cada modelo do Estágio 2.

Especificação completa, trecho de MATLAB para gerar os arquivos e resultados do
teste: `05_INTERCAMBIO/README.md`.

> Os pipelines LSTM/NARX **originais** não rodam nesse fluxo: usam
> `rms_acc_cerebro_win` (DOF 20), que não se obtém de `a1`+`a8` nem existe em
> campo. Os 4 modelos avaliados usam só os dois acelerômetros.

---

## 4. Receitas prontas

**Replicar o resultado principal do zero** (≈40 min):

```bash
cd Python
for i in $(seq 0 29); do echo "$((1000 + i*100)) $i"; done | \
  xargs -P 4 -n 2 env OMP_NUM_THREADS=1 ./.venv/bin/python gerar_dataset_mfcc.py
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc 10
```

**Só re-treinar, usando os dados já gerados** (≈2 s):

```bash
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc 10
```

**Testar uma grade de degradação nova** (ex.: 2,5 p.p., 21 níveis):

```python
import DoE_Simulacoes as doe
doe.degradacoes = [round(x,1) for x in np.arange(100, 49.9, -2.5)]
# depois rode gerar_dataset_mfcc.py com a mesma lista
```

**Adicionar ruído de sensor** (mais realista) — em `gerar_dataset_mfcc.py`,
logo após `simular()`:

```python
rng = np.random.default_rng(road_seed)
sigma = 300e-6 * 9.81 * np.sqrt(fs / 2)     # 300 µg/√Hz, típico de MEMS
a_assento = a_assento + rng.normal(0, sigma, a_assento.shape)
a_chassi  = a_chassi  + rng.normal(0, sigma, a_chassi.shape)
```

---

## 5. Problemas comuns

| Sintoma | Causa | Solução |
|---|---|---|
| `ModuleNotFoundError: joblib` | rodou com o Python do sistema | usar `./.venv/bin/python` |
| `KeyError: 'transm_assento'` | CSV de versão antiga | regerar a campanha |
| Degradação com R² ≈ 0 | `seed_group_size=1` | usar `seed_group_size=6` |
| Classificador de via em ~25 % | features sem descritor de amplitude | incluir `rms_acc_chassi_win` |
| `IndexError: Target N out of bounds` | nº de classes fixo no modelo | já corrigido; conferir se `DEG_LEVELS` vem dos dados |
| Geração paralela lenta | contenção do BLAS | `OMP_NUM_THREADS=1` |
| Dois modelos "empatam" | ruído de inicialização | repetir com ≥3 sementes e comparar média ± desvio |
