# Databricks notebook source
# TCC - Gabriel S. Mozel | UFRGS
# Pipeline LSTM Two-Stage — treinar e avaliar no Databricks
# Importar: Workspace > Import > File (.py)

# COMMAND ----------

# =============================================================================
# CÉLULA 1 — Configurações
# =============================================================================

DBFS_ROOT  = "/tmp/tcc-mozel"

DATA_CSVS  = [
    f"{DBFS_ROOT}/resultados/dataset_ML.csv",
    f"{DBFS_ROOT}/resultados_15/dataset_ML.csv",
    f"{DBFS_ROOT}/resultados_35/dataset_ML.csv",
]
MODELS_DIR = f"{DBFS_ROOT}/models"

# --- Hiperparâmetros LSTM ---
SEED        = 42
SEQ_LEN     = 10
HIDDEN_SIZE = 32
NUM_LAYERS  = 2
DROPOUT     = 0.2
BATCH_SIZE  = 64
LR          = 1e-3
WEIGHT_DECAY = 1e-4
MAX_EPOCHS  = 500
PATIENCE    = 30
LR_PATIENCE = 10

# --- Features ---
FEATURE_COLS_S1 = [
    "transm_assento",
    "kurtosis_assento",
    "crest_assento",
    "peak_rel_chassi",
    "vel_kmh",
]
FEATURE_COLS_S2_BASE = FEATURE_COLS_S1
TARGET_S1  = "pista_cn"
TARGET_S2  = "deg_pct"
N_FEATS_S1 = len(FEATURE_COLS_S1)           # 5
N_FEATS_S2 = len(FEATURE_COLS_S2_BASE) + 1  # 6
N_CLASSES  = 4

import os
os.makedirs(MODELS_DIR, exist_ok=True)

print(f"DATA_CSVS  : {DATA_CSVS}")
print(f"MODELS_DIR : {MODELS_DIR}")
print(f"SEQ_LEN={SEQ_LEN} | HIDDEN={HIDDEN_SIZE} | LAYERS={NUM_LAYERS} | DROPOUT={DROPOUT}")
print(f"N_FEATS_S1={N_FEATS_S1} | N_FEATS_S2={N_FEATS_S2}")

# COMMAND ----------

# =============================================================================
# CÉLULA 2 — Imports
# =============================================================================

import os, json
from datetime import datetime

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import joblib
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix,
    classification_report, mean_squared_error,
    mean_absolute_error, r2_score,
)

torch.manual_seed(SEED)
np.random.seed(SEED)

try:
    import mlflow
    import mlflow.pytorch
    MLFLOW_AVAILABLE = True
    print("MLflow disponível")
except ImportError:
    MLFLOW_AVAILABLE = False
    print("MLflow não disponível")

print(f"PyTorch {torch.__version__}")

# COMMAND ----------

# =============================================================================
# CÉLULA 3 — Carregamento e split dos dados
# =============================================================================

def load_dataset(csv_paths):
    dfs = [pd.read_csv(p) for p in csv_paths if os.path.exists(p)]
    if not dfs:
        raise FileNotFoundError(f"Nenhum CSV encontrado: {csv_paths}")
    df = pd.concat(dfs, ignore_index=True)
    df = df.sort_values("sim_id").reset_index(drop=True)
    return df


def split_by_degradation(df):
    """Split estratificado por (pista_cn × deg_pct): 4/1/1 sims por grupo."""
    sim_info = (df[["sim_id","pista_cn","deg_pct"]]
                .drop_duplicates().sort_values("sim_id").reset_index(drop=True))
    rng = np.random.default_rng(SEED)
    train_ids, val_ids, test_ids = [], [], []
    for (_, _), group in sim_info.groupby(["pista_cn","deg_pct"]):
        sims = group["sim_id"].tolist()
        rng.shuffle(sims)
        train_ids += sims[:4]
        val_ids   += sims[4:5]
        test_ids  += sims[5:6]
    return sorted(train_ids), sorted(val_ids), sorted(test_ids)


df = load_dataset(DATA_CSVS)
print(f"Dataset: {len(df)} janelas | {df.sim_id.nunique()} sims | "
      f"{len([p for p in DATA_CSVS if os.path.exists(p)])} seeds")

train_ids, val_ids, test_ids = split_by_degradation(df)
print(f"Treino: {len(train_ids)} sims | Val: {len(val_ids)} sims | Teste: {len(test_ids)} sims")

df_train = df[df.sim_id.isin(train_ids)].reset_index(drop=True)
df_val   = df[df.sim_id.isin(val_ids)].reset_index(drop=True)
df_test  = df[df.sim_id.isin(test_ids)].reset_index(drop=True)

# COMMAND ----------

# =============================================================================
# CÉLULA 4 — Scalers MinMax [-1, 1]
# =============================================================================

def fit_scalers(df_train):
    scaler_X = MinMaxScaler(feature_range=(-1,1))
    scaler_X.fit(df_train[FEATURE_COLS_S1].values)

    scaler_p = MinMaxScaler(feature_range=(-1,1))
    scaler_p.fit(np.array([[1],[2],[3],[4]], dtype=float))

    scaler_y = MinMaxScaler(feature_range=(-1,1))
    scaler_y.fit(df_train[[TARGET_S2]].values)

    return scaler_X, scaler_p, scaler_y


def apply_scalers(df, scaler_X, scaler_p, scaler_y):
    X_norm = scaler_X.transform(df[FEATURE_COLS_S1].values)
    p_norm = scaler_p.transform(df[[TARGET_S1]].values.reshape(-1,1)).ravel()
    y_norm = scaler_y.transform(df[[TARGET_S2]].values).ravel()
    return X_norm, p_norm, y_norm


scaler_X, scaler_p, scaler_y = fit_scalers(df_train)
print("Scalers ajustados no conjunto de treino")

X_train_n, p_train_n, y_train_n = apply_scalers(df_train, scaler_X, scaler_p, scaler_y)
X_val_n,   p_val_n,   y_val_n   = apply_scalers(df_val,   scaler_X, scaler_p, scaler_y)
X_test_n,  p_test_n,  y_test_n  = apply_scalers(df_test,  scaler_X, scaler_p, scaler_y)

# COMMAND ----------

# =============================================================================
# CÉLULA 5 — Sequências LSTM (janela deslizante)
# =============================================================================

def build_lstm_sequences(df, X_feat, sim_ids, seq_len=SEQ_LEN):
    """
    Cria sequências deslizantes de comprimento seq_len por simulação.
    Simulações distintas nunca se misturam numa mesma sequência.
    """
    idx_map = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    X_list, y_cls_list, y_cls_raw_list, y_reg_raw_list = [], [], [], []

    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        if len(indices) < seq_len:
            print(f"  AVISO: sim_id={sid} tem {len(indices)} janelas < SEQ_LEN={seq_len} — ignorada")
            continue
        X_sim     = X_feat[indices]
        pista_raw = int(df[TARGET_S1].values[indices[0]])
        deg_raw   = float(df[TARGET_S2].values[indices[0]])
        pista_cls = pista_raw - 1

        for t in range(len(indices) - seq_len + 1):
            X_list.append(X_sim[t: t + seq_len])
            y_cls_list.append(pista_cls)
            y_cls_raw_list.append(pista_raw)
            y_reg_raw_list.append(deg_raw)

    X_seq = np.array(X_list, dtype=np.float32)
    return (X_seq,
            np.array(y_cls_list, dtype=np.int64),
            np.array(y_cls_raw_list, dtype=np.int64),
            np.array(y_reg_raw_list, dtype=np.float32))


def build_lstm_sequences_s2(df, X_norm, pista_norm, scaler_y, sim_ids, seq_len=SEQ_LEN):
    """Stage 2: acrescenta pista_cn_norm como última feature."""
    s2_idx = [FEATURE_COLS_S1.index(c) for c in FEATURE_COLS_S2_BASE]
    X_s2   = np.hstack([X_norm[:, s2_idx],
                        pista_norm.reshape(-1,1)]).astype(np.float32)

    X_seq, _, _, y_reg_raw = build_lstm_sequences(df, X_s2, sim_ids, seq_len)
    y_reg_norm = scaler_y.transform(y_reg_raw.reshape(-1,1)).ravel().astype(np.float32)
    return X_seq, y_reg_norm, y_reg_raw


print(f"Construindo sequências LSTM (SEQ_LEN={SEQ_LEN})...")

X_s1_tr, y_s1_tr_cls, y_s1_tr_raw, _ = build_lstm_sequences(df_train, X_train_n, train_ids)
X_s1_va, y_s1_va_cls, y_s1_va_raw, _ = build_lstm_sequences(df_val,   X_val_n,   val_ids)
X_s1_te, y_s1_te_cls, y_s1_te_raw, _ = build_lstm_sequences(df_test,  X_test_n,  test_ids)

print(f"Stage 1 — Treino: {X_s1_tr.shape} | Val: {X_s1_va.shape} | Teste: {X_s1_te.shape}")

# COMMAND ----------

# =============================================================================
# CÉLULA 6 — Dataset, DataLoader e Modelos LSTM
# =============================================================================

class SeqDataset(Dataset):
    def __init__(self, X, y, dtype_y=torch.float32):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=dtype_y)
    def __len__(self): return len(self.X)
    def __getitem__(self, i): return self.X[i], self.y[i]

def make_loader(X, y, dtype_y=torch.float32, shuffle=True):
    return DataLoader(SeqDataset(X, y, dtype_y), batch_size=BATCH_SIZE, shuffle=shuffle)


class LSTMClassifier(nn.Module):
    def __init__(self, n_feats=N_FEATS_S1, hidden_size=HIDDEN_SIZE,
                 num_layers=NUM_LAYERS, dropout=DROPOUT, n_classes=N_CLASSES):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers,
                            batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc   = nn.Linear(hidden_size, n_classes)
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout, n_classes=n_classes)
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])


class LSTMRegressor(nn.Module):
    def __init__(self, n_feats=N_FEATS_S2, hidden_size=HIDDEN_SIZE,
                 num_layers=NUM_LAYERS, dropout=DROPOUT):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers,
                            batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc   = nn.Linear(hidden_size, 1)
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout)
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :]).squeeze(-1)


print("Modelos definidos")
print(f"  LSTMClassifier: LSTM(input={N_FEATS_S1}, hidden={HIDDEN_SIZE}, layers={NUM_LAYERS}) → Linear(4)")
print(f"  LSTMRegressor : LSTM(input={N_FEATS_S2}, hidden={HIDDEN_SIZE}, layers={NUM_LAYERS}) → Linear(1)")

# COMMAND ----------

# =============================================================================
# CÉLULA 7 — Função de treinamento
# =============================================================================

def train_model(model, train_loader, val_loader, criterion,
                ckpt_path, stage_name="", n_epochs=MAX_EPOCHS, patience=PATIENCE):

    optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5, min_lr=1e-6)

    if MLFLOW_AVAILABLE:
        mlflow.log_params({
            f"{stage_name}_hidden_size":  HIDDEN_SIZE,
            f"{stage_name}_num_layers":   NUM_LAYERS,
            f"{stage_name}_dropout":      DROPOUT,
            f"{stage_name}_seq_len":      SEQ_LEN,
            f"{stage_name}_lr":           LR,
            f"{stage_name}_batch_size":   BATCH_SIZE,
        })

    best_val_loss, patience_counter = float('inf'), 0

    for epoch in range(1, n_epochs + 1):
        # Treino
        model.train()
        running = 0.0
        for X_b, y_b in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(X_b), y_b)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            running += loss.item() * len(X_b)
        train_loss = running / len(train_loader.dataset)

        # Validação
        model.eval()
        val_run = 0.0
        with torch.no_grad():
            for X_b, y_b in val_loader:
                val_run += criterion(model(X_b), y_b).item() * len(X_b)
        val_loss = val_run / len(val_loader.dataset)

        scheduler.step(val_loss)

        if MLFLOW_AVAILABLE:
            mlflow.log_metrics({
                f"{stage_name}_train_loss": train_loss,
                f"{stage_name}_val_loss":   val_loss,
            }, step=epoch)

        if epoch % 50 == 0 or epoch == 1:
            print(f"  Epoch {epoch:4d} | train={train_loss:.5f} | "
                  f"val={val_loss:.5f} | lr={optimizer.param_groups[0]['lr']:.2e}")

        if val_loss < best_val_loss:
            best_val_loss, patience_counter = val_loss, 0
            tmp_path = ckpt_path + ".tmp"
            torch.save({'model_state_dict': model.state_dict(),
                        'config': model.config, 'epoch': epoch,
                        'val_loss': val_loss,
                        'train_date': str(datetime.now())}, tmp_path)
            os.replace(tmp_path, ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"  Early stop epoch {epoch} | melhor val={best_val_loss:.5f}")
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    print(f"  Melhor checkpoint: epoch={ckpt['epoch']} | val_loss={ckpt['val_loss']:.5f}")

    if MLFLOW_AVAILABLE:
        mlflow.pytorch.log_model(model, artifact_path=stage_name)

    return model


print("Função de treinamento definida")

# COMMAND ----------

# =============================================================================
# CÉLULA 8 — Funções de avaliação
# =============================================================================

def evaluate_classifier(model, X, y_true, label=""):
    model.eval()
    with torch.no_grad():
        preds = model(torch.tensor(X, dtype=torch.float32)).argmax(dim=1).numpy() + 1

    acc = accuracy_score(y_true, preds)
    f1  = f1_score(y_true, preds, average='macro', labels=[1,2,3,4], zero_division=0)
    cm  = confusion_matrix(y_true, preds, labels=[1,2,3,4])

    cm_lines = ["       A    B    C    D"]
    for i, row in enumerate(cm):
        cm_lines.append("    " + "ABCD"[i] + "".join(f"  {v:4d}" for v in row))

    print(f"\n{'='*55}")
    print(f"  Estágio 1 — Classificador [{label}]")
    print(f"{'='*55}")
    print(f"  Acurácia : {acc*100:.2f}%   F1 macro : {f1*100:.2f}%")
    print("\n  Matriz de Confusão:\n" + "\n".join(cm_lines))
    print("\n" + classification_report(y_true, preds,
          labels=[1,2,3,4], target_names=['A','B','C','D'],
          zero_division=0, digits=4))

    if MLFLOW_AVAILABLE:
        tag = label.replace(' ','_')
        mlflow.log_metrics({f"s1_{tag}_acc": acc, f"s1_{tag}_f1": f1})

    return preds


def evaluate_regressor(model, X, y_true_raw, scaler_y, label=""):
    model.eval()
    with torch.no_grad():
        y_pred = scaler_y.inverse_transform(
            model(torch.tensor(X, dtype=torch.float32)).numpy().reshape(-1,1)
        ).ravel()

    rmse = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae  = mean_absolute_error(y_true_raw, y_pred)
    r2   = r2_score(y_true_raw, y_pred)

    print(f"\n{'='*55}")
    print(f"  Estágio 2 — Regressor [{label}]")
    print(f"{'='*55}")
    print(f"  RMSE : {rmse:.4f}%   MAE : {mae:.4f}%   R² : {r2:.4f}")

    if MLFLOW_AVAILABLE:
        tag = label.replace(' ','_').replace('(','').replace(')','')
        mlflow.log_metrics({f"s2_{tag}_rmse": rmse,
                            f"s2_{tag}_mae":  mae, f"s2_{tag}_r2": r2})
    return y_pred


print("Funções de avaliação definidas")

# COMMAND ----------

# =============================================================================
# CÉLULA 9 — Treinar Estágio 1: LSTMClassifier
# =============================================================================

if MLFLOW_AVAILABLE:
    mlflow.set_experiment("TCC_LSTM_Pipeline")
    mlflow.start_run(run_name=f"LSTM_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}")

loader_s1_tr = make_loader(X_s1_tr, y_s1_tr_cls, dtype_y=torch.long)
loader_s1_va = make_loader(X_s1_va, y_s1_va_cls, dtype_y=torch.long, shuffle=False)

print("="*55)
print("  ESTÁGIO 1 — Treinando LSTMClassifier")
print("="*55)

model1     = LSTMClassifier()
criterion1 = nn.CrossEntropyLoss()
ckpt1      = f"{MODELS_DIR}/lstm_classifier.pt"

model1 = train_model(model1, loader_s1_tr, loader_s1_va,
                     criterion1, ckpt1, stage_name="stage1_classifier")

_  = evaluate_classifier(model1, X_s1_tr, y_s1_tr_raw, "Treino")
_  = evaluate_classifier(model1, X_s1_va, y_s1_va_raw, "Val")
preds_class_test = evaluate_classifier(model1, X_s1_te, y_s1_te_raw, "Teste")

# COMMAND ----------

# =============================================================================
# CÉLULA 10 — Treinar Estágio 2: LSTMRegressor (teacher forcing)
# =============================================================================

X_s2_tr, y_s2_tr_n, y_s2_tr_raw = build_lstm_sequences_s2(
    df_train, X_train_n, p_train_n, scaler_y, train_ids)
X_s2_va, y_s2_va_n, y_s2_va_raw = build_lstm_sequences_s2(
    df_val,   X_val_n,   p_val_n,   scaler_y, val_ids)
X_s2_te, y_s2_te_n, y_s2_te_raw = build_lstm_sequences_s2(
    df_test,  X_test_n,  p_test_n,  scaler_y, test_ids)

print(f"Stage 2 — Treino: {X_s2_tr.shape} | Val: {X_s2_va.shape} | Teste: {X_s2_te.shape}")

loader_s2_tr = make_loader(X_s2_tr, y_s2_tr_n)
loader_s2_va = make_loader(X_s2_va, y_s2_va_n, shuffle=False)

print("="*55)
print("  ESTÁGIO 2 — Treinando LSTMRegressor")
print("="*55)

model2     = LSTMRegressor()
criterion2 = nn.MSELoss()
ckpt2      = f"{MODELS_DIR}/lstm_regressor.pt"

model2 = train_model(model2, loader_s2_tr, loader_s2_va,
                     criterion2, ckpt2, stage_name="stage2_regressor")

_ = evaluate_regressor(model2, X_s2_tr, y_s2_tr_raw, scaler_y, "Treino pista real")
_ = evaluate_regressor(model2, X_s2_va, y_s2_va_raw, scaler_y, "Val    pista real")
_ = evaluate_regressor(model2, X_s2_te, y_s2_te_raw, scaler_y, "Teste  pista real")

# COMMAND ----------

# =============================================================================
# CÉLULA 11 — Avaliação cascata: Estágio 1 → Estágio 2
# =============================================================================

def majority_vote_per_sim(df_split, sim_ids_split, seq_preds, seq_len):
    """Voto majoritário das sequências para estimar pista por simulação."""
    result, seq_idx = {}, 0
    for sid in sorted(sim_ids_split):
        n_win = max(df_split[df_split.sim_id == sid].shape[0] - seq_len + 1, 0)
        seqs  = seq_preds[seq_idx: seq_idx + n_win]
        if len(seqs) > 0:
            result[sid] = int(np.bincount(seqs - 1).argmax()) + 1
        seq_idx += n_win
    return result


pista_pred_per_sim = majority_vote_per_sim(df_test, test_ids, preds_class_test, SEQ_LEN)

p_test_cascade_raw = np.array(
    [pista_pred_per_sim.get(int(sid), 1) for sid in df_test["sim_id"].values], dtype=float)
p_test_cascade_n = scaler_p.transform(
    p_test_cascade_raw.reshape(-1,1)).ravel().astype(np.float32)

X_s2_te_cas, y_s2_te_cas_n, y_s2_te_cas_raw = build_lstm_sequences_s2(
    df_test, X_test_n, p_test_cascade_n, scaler_y, test_ids)

y_pred_cascade = evaluate_regressor(
    model2, X_s2_te_cas, y_s2_te_cas_raw, scaler_y,
    "Teste  pista predita (cascata)")

y_pred_ref = evaluate_regressor(
    model2, X_s2_te, y_s2_te_raw, scaler_y,
    "Teste  pista real (referência)")

delta_rmse = (np.sqrt(mean_squared_error(y_s2_te_cas_raw, y_pred_cascade)) -
              np.sqrt(mean_squared_error(y_s2_te_raw, y_pred_ref)))
print(f"\nDelta RMSE cascata vs pista real: {delta_rmse:+.4f}%")

if MLFLOW_AVAILABLE:
    mlflow.log_metric("delta_rmse_cascade", delta_rmse)

# COMMAND ----------

# =============================================================================
# CÉLULA 12 — Salvar artefatos
# =============================================================================

joblib.dump(scaler_X, f"{MODELS_DIR}/lstm_scaler_X.pkl")
joblib.dump(scaler_p, f"{MODELS_DIR}/lstm_scaler_pista.pkl")
joblib.dump(scaler_y, f"{MODELS_DIR}/lstm_scaler_y.pkl")

split_info = {
    "train_sim_ids": sorted(train_ids),
    "val_sim_ids":   sorted(val_ids),
    "test_sim_ids":  sorted(test_ids),
    "seq_len":       SEQ_LEN,
    "generated_at":  str(datetime.now()),
}
with open(f"{MODELS_DIR}/lstm_split_indices.json", "w") as f:
    json.dump(split_info, f, indent=2)

if MLFLOW_AVAILABLE:
    mlflow.log_artifact(f"{MODELS_DIR}/lstm_split_indices.json")
    mlflow.end_run()

print("\n=== PIPELINE LSTM CONCLUÍDA ===")
for fname in sorted(os.listdir(MODELS_DIR)):
    size_kb = os.path.getsize(f"{MODELS_DIR}/{fname}") // 1024
    print(f"  {fname:45s}  {size_kb:5d} KB")
