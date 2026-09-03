# 08 — Catálogo e Dicionário de Dados

> Material de base para **APÊNDICE** do relatório.
> Descreve todos os arquivos de dados, sua organização e o significado de cada campo.

---

## 8.1 Organização geral

```
02_DADOS/
├── brutos/                                    25 GB — séries temporais completas
│   ├── campanha_A_fase_variavel/              fase da via sorteada por simulação
│   │   ├── seed_10/  … seed_60/               11 campanhas × 144 sims
│   │   │   ├── sim_001_pistaA_vel020_deg100.npz   (≈15 MB cada)
│   │   │   ├── …  (144 arquivos)
│   │   │   ├── dataset_ML.csv                 features de janela
│   │   │   └── doe_log.csv                    metadados das simulações
│   └── campanha_B_fase_fixa/
│       └── seed_700/                          144 sims, seed_group_size = 6
├── processados/
│   ├── features_janela/                       CSVs de features estatísticas
│   │   ├── campanhaA_seed<N>_features_janela.csv          (11 arquivos)
│   │   └── campanhaB_seed700_fasefixa_features_janela.csv
│   └── features_mfcc/
│       ├── campanha_C_mfcc/                   grade de 10 pp — 6 níveis
│       │   └── mfcc_seed1000.csv … mfcc_seed3900.csv      (30 arquivos)
│       └── campanha_D_mfcc_5pp/               grade de  5 pp — 11 níveis
│           └── mfcc_seed5000.csv … mfcc_seed7900.csv      (30 arquivos)
└── metadados/
    └── campanha<X>_seed<N>_doe_log.csv                    (12 arquivos)
```

### Resumo quantitativo

| Campanha | Sementes | Simulações | `seed_group_size` | Brutos | Processados |
|---|---|---|---|---|---|
| A — fase variável | 10, 15, 20, …, 60 | 1584 | 1 | 23 GB (`.npz`) | 11 CSV |
| B — fase fixa | 700 | 144 | 6 | 2,1 GB (`.npz`) | 1 CSV |
| C — MFCC (grade 10 pp) | 1000, 1100, …, 3900 | 4320 | 6 | — (por projeto) | 30 CSV |
| D — MFCC 5 pp, quadro 5 s | 5000, …, 7900 | 7920 | 11 | — (por projeto) | 30 CSV |
| E — MFCC 5 pp, quadro 10 s | 5000, …, 7900 | (mesmas sims de D) | 11 | — | 30 CSV |
| F — MFCC 5 pp, quadro 15 s | 5000, …, 7900 | (mesmas sims de D) | 11 | — | 30 CSV |
| G — MFCC fora da grade | 8000, 8100, 8200 | 432 | — | — | 3 CSV |
| **Total** | | **14 400 sims** | | **25 GB** | **135 CSV** |

---

## 8.2 Convenção de nomes

```
sim_<ID>_pista<CLASSE>_vel<VELOCIDADE>_deg<DEGRADACAO>.npz
     │          │              │                │
     │          │              │                └── grau de saúde: 050 … 100  [%]
     │          │              └─────────────────── velocidade:    020 … 120  [km/h]
     │          └────────────────────────────────── classe ISO 8608: A, B, C, D
     └───────────────────────────────────────────── índice sequencial 001 … 144
```

Exemplo: `sim_017_pistaA_vel060_deg060.npz` — 17ª simulação, via classe A,
60 km/h, suspensão com 60 % de saúde.

Nas pastas, `seed_<N>` identifica a semente base da campanha, que determina as
realizações do perfil de via.

---

## 8.3 Arquivos `.npz` — séries temporais brutas

Um por simulação, ≈15 MB, formato NumPy comprimido.

### Escalares — parâmetros da simulação

| Chave | Tipo | Descrição | Unidade |
|---|---|---|---|
| `sim_id` | int | Índice da simulação na campanha (1–144) | — |
| `pista` | str | Classe ISO 8608 (`'A'`…`'D'`) | — |
| `cn` | int | Índice da classe (1–4) | — |
| `vel_kmh` | int | Velocidade do veículo | km/h |
| `vel` | float | Velocidade | m/s |
| `deg_pct` | int | Grau de saúde da suspensão (50–100) | % |
| `degf` | float | Fator de saúde *d* = deg_pct/100 | — |
| `k1`, `c1` | float | Rigidez e amortecimento **degradados** da suspensão DE | N/m, N·s/m |
| `k1_nom`, `c1_nom` | float | Valores nominais (87500 / 1937,5) | N/m, N·s/m |
| `dt`, `fs` | float | Passo de tempo (0,001) e taxa de amostragem (1000) | s, Hz |
| `n_pts`, `T` | int, float | Número de amostras (30000) e duração (30) | —, s |
| `rms_chassi` | float | RMS da aceleração do chassi na simulação inteira | m/s² |
| `rms_assento` | float | RMS da aceleração do assento | m/s² |
| `rms_cerebro` | float | RMS da aceleração da cabeça (conforto) | m/s² |

### Séries temporais

| Chave | Dimensão | Descrição | Unidade |
|---|---|---|---|
| `tempo` | (30000,) | Vetor de tempo | s |
| `xt` | (20, 30000) | Deslocamento dos 20 GL | m |
| `vt` | (20, 30000) | Velocidade dos 20 GL | m/s |
| **`at`** | **(20, 30000)** | **Aceleração dos 20 GL** | **m/s²** |
| `Ub` | (4, 30000) | Deslocamento imposto aos 4 pneus (DE, TE, DD, TD) | m |
| `Ubp` | (4, 30000) | Derivada temporal de `Ub` | m/s |
| `afloor` | (30000,) | Aceleração no piso sob o ocupante | m/s² |

**Índices relevantes de `at` (base 0, Python):**

| Índice | GL | Sinal | Disponível em campo? |
|---|---|---|---|
| `at[0, :]` | 1 | Aceleração vertical do chassi | **Sim** — sensor do ESC |
| `at[7, :]` | 8 | Aceleração do assento | **Sim** — celular do ocupante |
| `at[19, :]` | 20 | Aceleração da cabeça | Não — apenas conforto |

> Atenção: no código MATLAB original os mesmos sinais são `at(1,:)`, `at(8,:)` e
> `at(20,:)` — indexação base 1.

---

## 8.4 `dataset_ML.csv` — features estatísticas de janela

Uma linha por janela de 1 s (passo 0,5 s) → 59 janelas por simulação,
**8496 linhas por campanha** de 144 simulações.

| Coluna | Descrição | Unidade | Papel |
|---|---|---|---|
| `sim_id` | Identificador da simulação de origem | — | agrupamento (evita vazamento no split) |
| `pista_cn` | Classe da via (1–4) | — | **alvo do Estágio 1** |
| `vel_kmh` | Velocidade | km/h | feature (variável controlada) |
| `deg_pct` | Grau de saúde | % | **alvo do Estágio 2** |
| `k1_Nm`, `c1_Nsm` | Parâmetros degradados | N/m, N·s/m | metadado (não usar como feature — vazam o alvo) |
| `rms_acc_chassi_win` | RMS do chassi na janela, Eq. (20) | m/s² | feature — **discrimina a via** |
| `rms_acc_assento_win` | RMS do assento na janela | m/s² | feature |
| `rms_acc_cerebro_win` | RMS da cabeça na janela | m/s² | **não usar** — sensor não existe em campo |
| `peak_acc_assento` | Pico absoluto do assento, Eq. (21) | m/s² | feature |
| `kurtosis_assento` | Curtose não excedente, Eq. (22) | — | feature |
| `crest_assento` | Fator de crista, Eq. (23) | — | feature |
| `transm_assento` | Transmissibilidade, Eq. (24) | — | feature adimensional |
| `peak_rel_chassi` | Pico relativo, Eq. (25) | — | feature adimensional |

> **Cuidado com vazamento.** `k1_Nm` e `c1_Nsm` são função determinística de
> `deg_pct` pela Equação (6). Usá-los como entrada torna a tarefa trivial e
> inválida. Estão no arquivo apenas como metadado de rastreabilidade.

---

## 8.5 `mfcc_seed<N>.csv` — features cepstrais

Uma linha por **simulação** (não por janela), 46 colunas. São 144 linhas por
rodada na campanha C (grade de 10 pp, 6 níveis) e 264 na campanha D (grade de
5 pp, 11 níveis).

| Coluna | Descrição |
|---|---|
| `sim_id` | Identificador único global: `seed_idx × 10000 + sim_id` (evita colisão entre rodadas) |
| `seed_base` | Semente da campanha (C: 1000…3900; D: 5000…7900) — **usada para o split por campanha** |
| `pista_cn` | Classe da via (1–4) |
| `vel_kmh` | Velocidade |
| `deg_pct` | **Alvo** — grau de saúde. Campanha C: {50,60,…,100}; campanha D: {50,55,…,100} |
| `n_frames` | Número de quadros MFCC agregados (11) |
| `mfcc_assento_<j>_mean` | Média do *j*-ésimo MFCC do assento entre quadros, *j* = 0…9 |
| `mfcc_assento_<j>_std` | Desvio-padrão do *j*-ésimo MFCC do assento |
| `mfcc_chassi_<j>_mean` | Média do *j*-ésimo MFCC do chassi |
| `mfcc_chassi_<j>_std` | Desvio-padrão do *j*-ésimo MFCC do chassi |

Total de features: 10 coeficientes × 2 estatísticas × 2 sinais = **40**.

Parâmetros de extração (fixos em `gerar_dataset_mfcc.py`): quadro 5 s, passo
2,5 s, banda 0,5–50 Hz, 24 filtros mel em eixo reescalado, janela de Hann, DCT-II
ortonormal. Detalhes e equações: `04_metodologia_features.md`.

---

## 8.6 `doe_log.csv` — metadados das simulações

Uma linha por simulação (144 por campanha). Consolida os parâmetros e as métricas
globais, sem necessidade de abrir os `.npz`.

| Coluna | Descrição | Unidade |
|---|---|---|
| `sim_id` | Índice da simulação | — |
| `pista` | Classe ISO 8608 (`'A'`…`'D'`) | — |
| `cn` | Índice numérico da classe (1–4) | — |
| `velocidade_kmh` | Velocidade | km/h |
| `degradacao_pct` | Grau de saúde | % |
| `k1_Nm`, `c1_Nsm` | Parâmetros degradados aplicados | N/m, N·s/m |
| `Gn0` | PSD de referência da via, Eq. (14) | m³ |
| `rms_acc_chassi` | RMS do chassi na simulação inteira (30 s) | m/s² |
| `rms_acc_assento` | RMS do assento | m/s² |
| `rms_acc_cerebro` | RMS da cabeça | m/s² |
| `n_pontos`, `dt`, `fs_efetiva` | Discretização (30000 / 0,001 / 1000) | —, s, Hz |

Útil para análises rápidas de tendência (por exemplo, verificar a monotonicidade
de `rms_acc_assento` com `degradacao_pct` dentro de um grupo via×velocidade) sem
carregar 2 GB de séries temporais.

---

## 8.7 Resultados armazenados

```
03_RESULTADOS/
├── modelos_treinados/
│   ├── pinn_degradacao/          modelo final + scaler + one-hot + resultados_pinn.json
│   ├── degradacao/               Ridge + scaler + split
│   ├── physics_aux/              LSTM com perdas auxiliares (Ott et al.)
│   ├── lstm_classifier.pt        Estágio 1 (via)
│   ├── narx_*.pt                 linha de base NARX
│   └── scaler_*.pkl              normalizadores correspondentes
├── logs_execucao/                log completo de cada execução, com timestamp
└── metricas/                     JSONs de métricas e divisões de dados
```

Cada `.pt` guarda `model_state_dict`, `config` (arquitetura), `epoch`,
métrica de validação e data de treino — suficiente para recarregar sem consultar
o código:

```python
import torch
ck = torch.load("03_RESULTADOS/modelos_treinados/pinn_degradacao/"
                "pinn_C_PINN_completa_init42.pt", weights_only=True)
print(ck["config"], ck["epoch"], ck["val_f1_macro"])
```

Os arquivos `split_indices*.json` e `resultados_pinn.json` registram exatamente
quais simulações/campanhas compuseram treino, validação e teste — indispensável
para reproduzir uma avaliação idêntica.
