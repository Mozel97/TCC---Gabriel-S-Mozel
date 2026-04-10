# Databricks notebook source
# TCC - Gabriel S. Mozel | UFRGS
# Inferência nos dados de teste independentes — Databricks
# Pré-requisitos: NARX_Pipeline.py e LSTM_Pipeline.py já executados
# Importar: Workspace > Import > File (.py)

# COMMAND ----------

# =============================================================================
# CÉLULA 1 — Configurações
# =============================================================================

DBFS_ROOT  = "/tmp/tcc-mozel"
MODELS_DIR = f"{DBFS_ROOT}/models"
DADOS_DIR  = f"{DBFS_ROOT}/dados"   # pastas resultados_10, resultados_20, ...

FEATURE_COLS = [
    "transm_assento",
    "kurtosis_assento",
    "crest_assento",
    "peak_rel_chassi",
    "vel_kmh",
]
TARGET_S1 = "pista_cn"
TARGET_S2 = "deg_pct"

import os
print(f"MODELS_DIR : {MODELS_DIR}")
print(f"DADOS_DIR  : {DADOS_DIR}")

# COMMAND ----------

# =============================================================================
# CÉLULA 2 — Imports
# =============================================================================

import os, glob
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import joblib
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix,
    classification_report, mean_squared_error,
    mean_absolute_error, r2_score,
)

print(f"PyTorch {torch.__version__}")

# COMMAND ----------

# =============================================================================
# CÉLULA 3 — Definição das arquiteturas
# (deve ser idêntica às usadas no treino)
# =============================================================================

class NARXClassifier(nn.Module):
    def __init__(self, n_feats, delay, n_hidden, n_classes):
        super().__init__()
        self.fc1 = nn.Linear(n_feats * (delay + 1), n_hidden)
        self.fc2 = nn.Linear(n_hidden, n_classes)
    def forward(self, x):
        return self.fc2(torch.tanh(self.fc1(x)))


class NARXRegressor(nn.Module):
    def __init__(self, n_feats, delay, n_hidden):
        super().__init__()
        self.fc1 = nn.Linear(n_feats * (delay + 1), n_hidden)
        self.fc2 = nn.Linear(n_hidden, 1)
    def forward(self, x):
        return self.fc2(torch.tanh(self.fc1(x))).squeeze(-1)


class LSTMClassifier(nn.Module):
    def __init__(self, n_feats, hidden_size, num_layers, dropout, n_classes):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers,
                            batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc = nn.Linear(hidden_size, n_classes)
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])


class LSTMRegressor(nn.Module):
    def __init__(self, n_feats, hidden_size, num_layers, dropout):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers,
                            batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc = nn.Linear(hidden_size, 1)
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :]).squeeze(-1)


print("Arquiteturas definidas")

# COMMAND ----------

# =============================================================================
# CÉLULA 4 — Carregamento dos modelos e scalers treinados
# =============================================================================

def load_all_models(models_dir):
    """Carrega 4 modelos + 6 scalers salvos pelos pipelines Databricks."""

    # --- NARX ---
    ckpt_nc = torch.load(f"{models_dir}/narx_classifier.pt", weights_only=True)
    ckpt_nr = torch.load(f"{models_dir}/narx_regressor.pt",  weights_only=True)
    cfg_nc, cfg_nr = ckpt_nc["config"], ckpt_nr["config"]

    narx_cls = NARXClassifier(**cfg_nc)
    narx_cls.load_state_dict(ckpt_nc["model_state_dict"])
    narx_cls.eval()

    narx_reg = NARXRegressor(**cfg_nr)
    narx_reg.load_state_dict(ckpt_nr["model_state_dict"])
    narx_reg.eval()

    # --- LSTM ---
    ckpt_lc = torch.load(f"{models_dir}/lstm_classifier.pt", weights_only=True)
    ckpt_lr = torch.load(f"{models_dir}/lstm_regressor.pt",  weights_only=True)
    cfg_lc, cfg_lr = ckpt_lc["config"], ckpt_lr["config"]

    # seq_len não é parâmetro do __init__ — remover se presente
    lstm_cls = LSTMClassifier(**{k: v for k, v in cfg_lc.items() if k != "seq_len"})
    lstm_cls.load_state_dict(ckpt_lc["model_state_dict"])
    lstm_cls.eval()

    lstm_reg = LSTMRegressor(**{k: v for k, v in cfg_lr.items() if k != "seq_len"})
    lstm_reg.load_state_dict(ckpt_lr["model_state_dict"])
    lstm_reg.eval()

    # --- Scalers (nomes do Databricks_NARX/LSTM_Pipeline) ---
    sx_narx = joblib.load(f"{models_dir}/narx_scaler_X.pkl")
    sp_narx = joblib.load(f"{models_dir}/narx_scaler_pista.pkl")
    sy_narx = joblib.load(f"{models_dir}/narx_scaler_y.pkl")

    sx_lstm = joblib.load(f"{models_dir}/lstm_scaler_X.pkl")
    sp_lstm = joblib.load(f"{models_dir}/lstm_scaler_pista.pkl")
    sy_lstm = joblib.load(f"{models_dir}/lstm_scaler_y.pkl")

    print(f"  NARX classifier config : {cfg_nc}")
    print(f"  NARX regressor  config : {cfg_nr}")
    print(f"  LSTM classifier config : {cfg_lc}")
    print(f"  LSTM regressor  config : {cfg_lr}")

    return (narx_cls, narx_reg, lstm_cls, lstm_reg,
            sx_narx, sp_narx, sy_narx,
            sx_lstm, sp_lstm, sy_lstm,
            cfg_nc, cfg_lr)


print("Carregando modelos...")
models = load_all_models(MODELS_DIR)
print("Modelos carregados.")

# COMMAND ----------

# =============================================================================
# CÉLULA 5 — Funções de construção de sequências
# =============================================================================

def build_narx_sequences(df, X_norm, sim_ids, delay):
    """Tapped-delay embedding para NARX."""
    idx_map = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    rows_seq, y_cls, y_reg = [], [], []
    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        X_sim   = X_norm[indices]
        T_sim, n_f = X_sim.shape
        X_pad   = np.vstack([np.zeros((delay, n_f)), X_sim])
        pista_raw = int(df[TARGET_S1].values[indices[0]])
        deg_raw   = float(df[TARGET_S2].values[indices[0]])
        for t in range(T_sim):
            taps = [X_pad[t + delay - k] for k in range(delay + 1)]
            rows_seq.append(np.concatenate(taps))
            y_cls.append(pista_raw)
            y_reg.append(deg_raw)

    return (np.array(rows_seq, dtype=np.float32),
            np.array(y_cls,    dtype=np.int64),
            np.array(y_reg,    dtype=np.float32))


def build_narx_s2(df, X_norm, pista_norm, sim_ids, delay):
    X_s2 = np.hstack([X_norm, pista_norm.reshape(-1, 1)]).astype(np.float32)
    return build_narx_sequences(df, X_s2, sim_ids, delay)


def build_lstm_sequences(df, X_feat, sim_ids, seq_len):
    """Janela deslizante para LSTM."""
    idx_map = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    X_list, y_cls, y_reg = [], [], []
    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        if len(indices) < seq_len:
            continue
        X_sim     = X_feat[indices]
        pista_raw = int(df[TARGET_S1].values[indices[0]])
        deg_raw   = float(df[TARGET_S2].values[indices[0]])
        for t in range(len(indices) - seq_len + 1):
            X_list.append(X_sim[t: t + seq_len])
            y_cls.append(pista_raw)
            y_reg.append(deg_raw)

    return (np.array(X_list, dtype=np.float32),
            np.array(y_cls,  dtype=np.int64),
            np.array(y_reg,  dtype=np.float32))


def build_lstm_s2(df, X_norm, pista_norm, sim_ids, seq_len):
    X_s2 = np.hstack([X_norm, pista_norm.reshape(-1, 1)]).astype(np.float32)
    return build_lstm_sequences(df, X_s2, sim_ids, seq_len)


print("Funções de sequência definidas")

# COMMAND ----------

# =============================================================================
# CÉLULA 6 — Funções de avaliação
# =============================================================================

def eval_classifier(model, X, y_true, label):
    with torch.no_grad():
        preds = model(torch.tensor(X, dtype=torch.float32)).argmax(dim=1).numpy() + 1

    acc = accuracy_score(y_true, preds)
    f1  = f1_score(y_true, preds, average="macro", zero_division=0)
    cm  = confusion_matrix(y_true, preds, labels=[1, 2, 3, 4])

    cm_lines = ["       A    B    C    D"]
    for i, row in enumerate(cm):
        cm_lines.append("    " + "ABCD"[i] + "".join(f"  {v:4d}" for v in row))

    print(f"\n{'='*55}")
    print(f"  Classificador [{label}]")
    print(f"{'='*55}")
    print(f"  Acurácia : {acc*100:.2f}%   F1 macro : {f1*100:.2f}%")
    print("\n  Matriz de Confusão:\n" + "\n".join(cm_lines))
    print("\n" + classification_report(y_true, preds, labels=[1,2,3,4],
          target_names=["A","B","C","D"], zero_division=0, digits=4))

    return preds, acc, f1


def eval_regressor(model, X, y_true_raw, scaler_y, label):
    with torch.no_grad():
        y_pred = scaler_y.inverse_transform(
            model(torch.tensor(X, dtype=torch.float32)).numpy().reshape(-1, 1)
        ).ravel()

    rmse = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae  = mean_absolute_error(y_true_raw, y_pred)
    r2   = r2_score(y_true_raw, y_pred)

    print(f"\n{'='*55}")
    print(f"  Regressor [{label}]")
    print(f"{'='*55}")
    print(f"  RMSE : {rmse:.4f}%   MAE : {mae:.4f}%   R² : {r2:.4f}")

    return rmse, mae, r2


print("Funções de avaliação definidas")

# COMMAND ----------

# =============================================================================
# CÉLULA 7 — Pipeline de inferência para um dataset
# =============================================================================

def run_inference(csv_path, models_tuple, label):
    (narx_cls, narx_reg, lstm_cls, lstm_reg,
     sx_narx, sp_narx, sy_narx,
     sx_lstm, sp_lstm, sy_lstm,
     cfg_nc, cfg_lr) = models_tuple

    delay   = cfg_nc["delay"]
    seq_len = cfg_lr.get("seq_len", 10)

    print(f"\n{'#'*60}")
    print(f"  DATASET: {label}")
    print(f"{'#'*60}")

    df = pd.read_csv(csv_path).sort_values("sim_id").reset_index(drop=True)
    sim_ids = sorted(df["sim_id"].unique().tolist())
    print(f"  {len(df)} janelas | {len(sim_ids)} simulações")

    # Normalização com scalers do treino
    X_narx = sx_narx.transform(df[FEATURE_COLS].values).astype(np.float32)
    p_narx = sp_narx.transform(df[[TARGET_S1]].values.astype(float)).ravel().astype(np.float32)
    X_lstm = sx_lstm.transform(df[FEATURE_COLS].values).astype(np.float32)
    p_lstm = sp_lstm.transform(df[[TARGET_S1]].values.astype(float)).ravel().astype(np.float32)

    results = {}

    # --- NARX ---
    print("\n--- NARX ---")
    Xn, yn_cls, yn_reg = build_narx_sequences(df, X_narx, sim_ids, delay)

    preds_narx, acc_n, f1_n = eval_classifier(narx_cls, Xn, yn_cls,
                                               f"NARX [{label}]")

    Xn2_real, _, yn_reg2 = build_narx_s2(df, X_narx, p_narx, sim_ids, delay)
    rmse_n_r, mae_n_r, r2_n_r = eval_regressor(narx_reg, Xn2_real, yn_reg2, sy_narx,
                                                f"NARX pista real [{label}]")

    preds_narx_norm = sp_narx.transform(
        preds_narx.reshape(-1,1).astype(float)).ravel().astype(np.float32)
    Xn2_pred, _, _ = build_narx_s2(df, X_narx, preds_narx_norm, sim_ids, delay)
    rmse_n_c, mae_n_c, r2_n_c = eval_regressor(narx_reg, Xn2_pred, yn_reg2, sy_narx,
                                                f"NARX cascata [{label}]")

    print(f"  NARX ΔRMSE cascata = {rmse_n_c - rmse_n_r:+.4f}%")
    results["narx"] = dict(acc=acc_n, f1=f1_n,
                           rmse_real=rmse_n_r, r2_real=r2_n_r,
                           rmse_cas=rmse_n_c,  r2_cas=r2_n_c)

    # --- LSTM ---
    print("\n--- LSTM ---")
    Xl, yl_cls, yl_reg = build_lstm_sequences(df, X_lstm, sim_ids, seq_len)

    preds_lstm, acc_l, f1_l = eval_classifier(lstm_cls, Xl, yl_cls,
                                               f"LSTM [{label}]")

    Xl2_real, _, yl_reg2 = build_lstm_s2(df, X_lstm, p_lstm, sim_ids, seq_len)
    rmse_l_r, mae_l_r, r2_l_r = eval_regressor(lstm_reg, Xl2_real, yl_reg2, sy_lstm,
                                                f"LSTM pista real [{label}]")

    # Voto majoritário por simulação para pista predita
    p_lstm_pred = np.zeros(len(df), dtype=np.float32)
    seq_idx = 0
    for sid in sorted(sim_ids):
        n_win = max(df[df["sim_id"] == sid].shape[0] - seq_len + 1, 0)
        seqs  = preds_lstm[seq_idx: seq_idx + n_win]
        pista_pred = int(np.bincount(seqs - 1).argmax()) + 1 if len(seqs) > 0 else 1
        for ri in df.index[df["sim_id"] == sid].tolist():
            p_lstm_pred[ri] = pista_pred
        seq_idx += n_win

    p_lstm_cas = sp_lstm.transform(
        p_lstm_pred.reshape(-1,1)).ravel().astype(np.float32)
    Xl2_pred, _, _ = build_lstm_s2(df, X_lstm, p_lstm_cas, sim_ids, seq_len)
    rmse_l_c, mae_l_c, r2_l_c = eval_regressor(lstm_reg, Xl2_pred, yl_reg2, sy_lstm,
                                                f"LSTM cascata [{label}]")

    print(f"  LSTM ΔRMSE cascata = {rmse_l_c - rmse_l_r:+.4f}%")
    results["lstm"] = dict(acc=acc_l, f1=f1_l,
                           rmse_real=rmse_l_r, r2_real=r2_l_r,
                           rmse_cas=rmse_l_c,  r2_cas=r2_l_c)

    return results


print("run_inference definida")

# COMMAND ----------

# =============================================================================
# CÉLULA 8 — Executar inferência em todos os datasets de teste
# =============================================================================

pastas = sorted(glob.glob(f"{DADOS_DIR}/resultados_*"))
if not pastas:
    raise FileNotFoundError(
        f"Nenhuma pasta encontrada em {DADOS_DIR}.\n"
        "Execute o notebook DoE_Simulacoes.py primeiro (Célula 9 — seeds de teste)."
    )

print(f"Pastas encontradas: {[os.path.basename(p) for p in pastas]}\n")

todos_resultados = {}
for pasta in pastas:
    csv = os.path.join(pasta, "dataset_ML.csv")
    if not os.path.exists(csv):
        print(f"AVISO: dataset_ML.csv não encontrado em {pasta} — pulando.")
        continue
    label = os.path.basename(pasta)   # ex: resultados_10
    todos_resultados[label] = run_inference(csv, models, label)

# COMMAND ----------

# =============================================================================
# CÉLULA 9 — Tabela resumo final
# =============================================================================

print("\n" + "="*90)
print("  RESUMO GERAL — Inferência em Seeds Independentes")
print("="*90)

header = (f"{'Dataset':<20} {'Modelo':<6} {'S1 Acc':>8} {'S1 F1':>7} "
          f"{'RMSE Real':>10} {'R² Real':>8} {'RMSE Casc':>10} {'R² Casc':>8}")
print(header)
print("-" * len(header))

for dataset, res in sorted(todos_resultados.items()):
    for modelo, m in res.items():
        print(
            f"{dataset:<20} {modelo:<6} {m['acc']*100:>7.2f}%  {m['f1']:>6.4f}  "
            f"{m['rmse_real']:>9.4f}%  {m['r2_real']:>7.4f}  "
            f"{m['rmse_cas']:>9.4f}%  {m['r2_cas']:>7.4f}"
        )

print("="*90)

# COMMAND ----------

# =============================================================================
# CÉLULA 10 — Tabela consolidada como DataFrame (para display)
# =============================================================================

rows = []
for dataset, res in sorted(todos_resultados.items()):
    for modelo, m in res.items():
        rows.append({
            "dataset":    dataset,
            "modelo":     modelo.upper(),
            "s1_acc_%":   round(m["acc"] * 100, 2),
            "s1_f1":      round(m["f1"], 4),
            "rmse_real_%": round(m["rmse_real"], 4),
            "r2_real":    round(m["r2_real"], 4),
            "rmse_cas_%": round(m["rmse_cas"], 4),
            "r2_cas":     round(m["r2_cas"], 4),
        })

df_resumo = pd.DataFrame(rows)
display(df_resumo)
