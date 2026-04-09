# Detecção de Degradação de Suspensão Veicular via Aprendizado de Máquina

Trabalho de Conclusão de Curso — Gabriel S. Mozel  
UFRGS · Engenharia Mecânica · Porto Alegre, RS

---

## Visão Geral

O projeto detecta a **degradação da suspensão dianteira esquerda** de um veículo em movimento usando apenas dois acelerômetros (chassi e assento) e um pipeline de aprendizado de máquina de dois estágios. Nenhum conhecimento prévio do perfil de pista é necessário em campo.

```
Acelerômetros → Features → [Estágio 1] → Tipo de Pista (A/B/C/D)
                         ↘                         ↓
                           [Estágio 2] → Degradação da Suspensão (50–100%)
```

O modelo físico subjacente é um sistema biodinâmico de **20 graus de liberdade** (Fedatto, 2019): Full Car (7 GL) + corpo humano com assento (13 GL).

---

## Modelo Físico

| Subsistema | Graus de Liberdade | Referência |
|---|---|---|
| Full Car (chassi, 4 rodas) | 7 GL | — |
| Corpo humano + assento | 13 GL | Liang & Chiang (2006); Fedatto (2019) |
| **Total** | **20 GL** | |

Integração numérica via método de Newmark. Perfis de pista gerados por síntese espectral conforme **ISO 8608** (A = excelente, D = ruim).

---

## Pipeline de ML — Two-Stage

### Estágio 1: Classificador de Via

Identifica a classe de pista ISO 8608 — necessário para desacoplar o efeito da pista da degradação.

### Estágio 2: Regressor de Degradação

Estima o percentual de integridade da suspensão (50–100%), onde:
- 100% = suspensão nominal (k₁, c₁ intactos)
- 50% = suspensão com 50% de degradação em rigidez e amortecimento

**Teacher forcing no treino:** o Estágio 2 recebe `pista_cn` real durante o treinamento e `pista_cn` predito na inferência (avaliação em cascata).

### Modelos Implementados

| Modelo | Arquitetura | Estágio 1 | Estágio 2 |
|---|---|---|---|
| **NARX** | MLP + tapped-delay (d=2) | 15→10→4 (tanh + CE) | 18→32→1 (tanh + MSE) |
| **LSTM** | 2 camadas empilhadas | LSTM(5,32,2) + Linear(4) | LSTM(6,32,2) + Linear(1) |

Normalização: **MinMaxScaler [-1, 1]** (equivalente ao `mapminmax` do MATLAB).

---

## Features de Entrada

Somente **features adimensionais** — independentes da amplitude absoluta do perfil de pista — e **velocidade** (parâmetro controlado). Requer apenas 2 acelerômetros em campo.

| Feature | Cálculo | Tipo |
|---|---|---|
| `transm_assento` | rms_assento / rms_chassi | Adimensional |
| `kurtosis_assento` | kurtosis da aceleração do assento | Adimensional |
| `crest_assento` | peak_assento / rms_assento | Adimensional |
| `peak_rel_chassi` | peak_assento / rms_chassi | Adimensional |
| `vel_kmh` | velocidade de operação | Controlada |

O Estágio 2 recebe as mesmas 5 features + `pista_cn_pred` (saída do Estágio 1).

**Racional:** razões adimensionais capturam a transmissibilidade mecânica da suspensão (função de k₁/c₁), que é independente do perfil estocástico específico da pista.

---

## Design of Experiments (DoE)

**144 simulações por seed** (4 pistas × 6 velocidades × 6 graus de degradação):

| Fator | Valores |
|---|---|
| Pista (ISO 8608) | A, B, C, D |
| Velocidade (km/h) | 20, 40, 60, 80, 100, 120 |
| Degradação (%) | 50, 60, 70, 80, 90, 100 |

### Seeds Utilizadas

| Conjunto | Seeds | sim_id offset | Finalidade |
|---|---|---|---|
| Treino | 1, 15, 35 | 0, 1000, 2000 | Treinamento (288 sims) |
| Teste independente | 10, 20, 30, 40, 50 | — | Avaliação de generalização |

Os offsets de `sim_id` evitam colisão ao concatenar os CSVs de seeds distintas.

### Divisão dos Dados (por simulação, sem data leakage)

Para cada grupo `(pista_cn × deg_pct)` com 6 sims (uma por velocidade):

```
Treino : 4 sims  (96 por seed, 288 total com 3 seeds)
Val    : 1 sim   (24)
Teste  : 1 sim   (24)
```

Todas as 4 pistas e todos os 6 graus de degradação aparecem em cada split — garante interpolação, não extrapolação.

---

## Resultados

### Após correção do split (seed=1)

| Modelo | S1 Acc (Teste) | S1 F1 | S2 RMSE (Teste) | S2 R² |
|---|---|---|---|---|
| NARX | 97.39% | 0.974 | 16.39% | 0.079 |
| LSTM | 100.00% | 1.000 | 4.48% | **0.931** |

### Generalização em seeds independentes (seeds 10–50)

| Modelo | S1 Acc (média) | S2 RMSE (média) | S2 R² (média) |
|---|---|---|---|
| NARX | 93.18% ± 0.15% | 21.16% | −0.535 |
| LSTM | 98.56% ± 0.22% | 29.08% | −1.900 |

O classificador generaliza bem para novos perfis de pista. O regressor colapsa — diagnosticado como overfitting às amplitudes absolutas do seed de treino. Solução em andamento: features adimensionais + multi-seed training (implementados, aguardando re-treino no Databricks).

---

## Estrutura do Repositório

```
TCC---Gabriel-S-Mozel/
├── Python/
│   ├── DoE_Simulacoes.py        # Engine de simulação (DoE + extração de features)
│   ├── NARX_Pipeline.py         # Pipeline two-stage com NARX
│   ├── LSTM_Pipeline.py         # Pipeline two-stage com LSTM
│   ├── Inferencia_Dados.py      # Avaliação em seeds independentes
│   ├── perfilestrada.py         # Gerador de perfis ISO 8608 (síntese espectral)
│   ├── notebook.ipynb           # Exploração de dados e visualizações
│   └── models/                  # Checkpoints e scalers (gerado após treino)
├── MATLAB/                      # Implementação original em MATLAB
├── diario/                      # Log de desenvolvimento por data
│   ├── 2026-04-08_analise_narx.md
│   ├── 2026-04-08_analise_lstm.md
│   ├── 2026-04-08_comparativo_resultados_e_melhorias.md
│   ├── 2026-04-09_inferencia_dados_independentes.md
│   └── 2026-04-09_resumo_completo_tcc.md   ← referência técnica completa
├── resultados/                  # Dados seed=1 (ignorado pelo git — ~2.2 GB)
└── .gitignore
```

---

## Como Executar

### 1. Gerar dados de simulação

```bash
python Python/DoE_Simulacoes.py
# Gera resultados/ (seed=1), resultados_15/ (seed=15), resultados_35/ (seed=35)
# e dados/resultados_{10,20,30,40,50}/ para teste independente
```

Para gerar apenas 1 simulação de teste:

```python
from DoE_Simulacoes import run_doe
run_doe("resultados_teste", seed_base=99, max_sims=1)
```

### 2. Treinar os modelos

```bash
python Python/NARX_Pipeline.py   # salva em Python/models/narx_*.pt
python Python/LSTM_Pipeline.py   # salva em Python/models/lstm_*.pt
```

### 3. Avaliar generalização (seeds independentes)

```bash
python Python/Inferencia_Dados.py
# Auto-descobre pastas dados/resultados_*/
```

---

## Dependências

```
numpy pandas torch scikit-learn joblib scipy
```

```bash
pip install numpy pandas torch scikit-learn joblib scipy
```

---

## Estado Atual

- [x] Modelo físico 20 GL implementado em Python
- [x] DoE com seed reprodutível (perfis ISO 8608)
- [x] Split estratificado por (pista × degradação), sem data leakage
- [x] NARX e LSTM pipelines two-stage com teacher forcing
- [x] Features adimensionais (sem dependência de amplitude absoluta)
- [x] Multi-seed training (seeds 1, 15, 35)
- [x] Script de inferência em dados independentes
- [ ] Re-treino com features adimensionais no Databricks
- [ ] Validação da hipótese de generalização (R² positivo em seeds independentes)
- [ ] Ablation study de features e experimentos adicionais

---

**Autor:** Gabriel S. Mozel  
**Orientação:** UFRGS · Engenharia Mecânica · Porto Alegre, RS
