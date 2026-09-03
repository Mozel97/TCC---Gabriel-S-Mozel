# 03_RESULTADOS — Modelos treinados, logs e métricas

Interpretação completa dos resultados: `../00_DOCUMENTACAO/06_resultados_e_validacao.md`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `modelos_treinados/` | Pesos (`.pt`), normalizadores (`.pkl`) e divisões de dados (`.json`) |
| `logs_execucao/` | Log completo de cada execução, com data-hora — inclui matrizes de confusão |
| `metricas/` | JSONs consolidados de métricas |

## Modelos por tarefa

| Tarefa | Arquivo | Métrica de teste |
|---|---|---|
| **Degradação (final)** | `modelos_treinados/pinn_degradacao/pinn_C_PINN_completa_init42.pt` | F1 macro = 0,650; ±1 classe = 99,07 % |
| Degradação (Ridge) | `modelos_treinados/degradacao/ridge_degradacao.pkl` | F1 macro = 0,209 |
| Via (Estágio 1) | `modelos_treinados/lstm_classifier.pt` | F1 macro = 0,990 |
| Via/degradação (NARX) | `modelos_treinados/narx_classifier.pt`, `narx_regressor.pt` | F1 = 0,898 (via) |
| Perdas auxiliares (Ott et al.) | `modelos_treinados/physics_aux/` | R² = 0,02 (estágio 2) |

Na pasta `pinn_degradacao/` há também os checkpoints da varredura de λ
(`pinn_ord*.pt`, `pinn_phys*.pt`) e das 3 repetições de cada configuração da
ablação (`*_init42/43/44.pt`).

## Como recarregar um modelo

```python
import torch, joblib
ck = torch.load("modelos_treinados/pinn_degradacao/pinn_C_PINN_completa_init42.pt",
                weights_only=True)
print(ck["config"], ck["epoch"], ck["val_f1_macro"])

scaler = joblib.load("modelos_treinados/pinn_degradacao/scaler_pinn.pkl")
ohe    = joblib.load("modelos_treinados/pinn_degradacao/onehot_pista_pinn.pkl")
```

A classe do modelo está em `../01_CODIGO/modelos/PINN_Degradacao_Pipeline.py`
(`PINNDegradacao`); instancie com `n_feats` igual ao registrado em `config` e
carregue `ck["model_state_dict"]`.

## Rastreabilidade

`resultados_pinn.json` e `split_indices*.json` registram exatamente quais
campanhas/simulações compuseram treino, validação e teste, além dos λ
selecionados e das métricas de cada repetição — suficiente para reproduzir uma
avaliação idêntica.
