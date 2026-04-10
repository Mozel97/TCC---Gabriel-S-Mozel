"""
Pipeline NARX Two-Stage — TCC Gabriel S. Mozel | UFRGS
Uso: python NARX_Pipeline.py
Pré-requisito: DoE_Simulacoes.py já executado
"""

import os
import json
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

try:
    import mlflow
    import mlflow.pytorch
    MLFLOW_AVAILABLE = True
except ImportError:
    MLFLOW_AVAILABLE = False

# =============================================================================
# Configurações
# =============================================================================
WORKSPACE  = "/Workspace/Users/gabriel.silva.mozel@gmail.com/TCC---Gabriel-S-Mozel/Databricks"
SIM_DIR    = f"{WORKSPACE}/dados/simulation"
MODELS_DIR = f"{WORKSPACE}/dados/diario"    # modelos, scalers, split indices
LOG_DIR    = f"{WORKSPACE}/dados/log"        # métricas de run (opcionais)

DATA_CSVS  = [
    f"{SIM_DIR}/resultados/dataset_ML.csv",
    f"{SIM_DIR}/resultados_15/dataset_ML.csv",
    f"{SIM_DIR}/resultados_35/dataset_ML.csv",
]

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(LOG_DIR,    exist_ok=True)

SEED         = 42
DELAY        = 2
N_HIDDEN_S1  = 10
N_HIDDEN_S2  = 32
BATCH_SIZE   = 64
LR           = 1e-3
WEIGHT_DECAY = 1e-4
MAX_EPOCHS   = 500
PATIENCE     = 30
LR_PATIENCE  = 10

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
N_FEATS_S1 = len(FEATURE_COLS_S1)
N_FEATS_S2 = len(FEATURE_COLS_S2_BASE) + 1
N_CLASSES  = 4

torch.manual_seed(SEED)
np.random.seed(SEED)

# =============================================================================
# Dados
# =============================================================================
def load_dataset(csv_paths):
    dfs = [pd.read_csv(p) for p in csv_paths if os.path.exists(p)]
    if not dfs:
        raise FileNotFoundError(f"Nenhum CSV encontrado: {csv_paths}")
    df = pd.concat(dfs, ignore_index=True)
    return df.sort_values("sim_id").reset_index(drop=True)


def split_by_degradation(df):
    sim_info = (df[["sim_id", "pista_cn", "deg_pct"]]
                .drop_duplicates().sort_values("sim_id").reset_index(drop=True))
    rng = np.random.default_rng(SEED)
    train_ids, val_ids, test_ids = [], [], []
    for (_, _), group in sim_info.groupby(["pista_cn", "deg_pct"]):
        sims = group["sim_id"].tolist()
        rng.shuffle(sims)
        train_ids += sims[:4]
        val_ids   += sims[4:5]
        test_ids  += sims[5:6]
    return sorted(train_ids), sorted(val_ids), sorted(test_ids)


def fit_scalers(df_train):
    scaler_X = MinMaxScaler(feature_range=(-1, 1))
    scaler_X.fit(df_train[FEATURE_COLS_S1].values)
    scaler_p = MinMaxScaler(feature_range=(-1, 1))
    scaler_p.fit(np.array([[1],[2],[3],[4]], dtype=float))
    scaler_y = MinMaxScaler(feature_range=(-1, 1))
    scaler_y.fit(df_train[[TARGET_S2]].values)
    return scaler_X, scaler_p, scaler_y


def apply_scalers(df, scaler_X, scaler_p, scaler_y):
    X_norm = scaler_X.transform(df[FEATURE_COLS_S1].values)
    p_norm = scaler_p.transform(df[[TARGET_S1]].values.reshape(-1,1)).ravel()
    y_norm = scaler_y.transform(df[[TARGET_S2]].values).ravel()
    return X_norm, p_norm, y_norm

# =============================================================================
# Sequências NARX
# =============================================================================
def build_narx_sequences(df, X_norm, sim_ids, delay=DELAY):
    idx_map = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)
    rows_seq, global_order = [], []
    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        X_sim   = X_norm[indices]
        T_sim, n_f = X_sim.shape
        X_pad   = np.vstack([np.zeros((delay, n_f)), X_sim])
        for t in range(T_sim):
            taps = [X_pad[t + delay - k] for k in range(delay + 1)]
            rows_seq.append(np.concatenate(taps))
            global_order.append(indices[t])
    return np.array(rows_seq, dtype=np.float32), global_order


def build_s2_from_ordered(X_norm_ord, p_norm_ord, n_windows, delay=DELAY):
    s2_idx = [FEATURE_COLS_S1.index(c) for c in FEATURE_COLS_S2_BASE]
    X6 = np.hstack([X_norm_ord[:, s2_idx],
                    p_norm_ord.reshape(-1,1)]).astype(np.float32)
    n_f    = X6.shape[1]
    result = np.zeros((n_windows, n_f * (delay + 1)), dtype=np.float32)
    for t in range(n_windows):
        taps = [X6[t-k] if (t-k) >= 0 else np.zeros(n_f, dtype=np.float32)
                for k in range(delay + 1)]
        result[t] = np.concatenate(taps)
    return result

# =============================================================================
# Dataset e modelos
# =============================================================================
class NARXDataset(Dataset):
    def __init__(self, X, y, dtype_y=torch.float32):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=dtype_y)
    def __len__(self): return len(self.X)
    def __getitem__(self, i): return self.X[i], self.y[i]

def make_loader(X, y, dtype_y=torch.float32, shuffle=True):
    return DataLoader(NARXDataset(X, y, dtype_y), batch_size=BATCH_SIZE, shuffle=shuffle)


class NARXClassifier(nn.Module):
    def __init__(self, n_feats=N_FEATS_S1, delay=DELAY,
                 n_hidden=N_HIDDEN_S1, n_classes=N_CLASSES):
        super().__init__()
        self.fc1 = nn.Linear(n_feats * (delay + 1), n_hidden)
        self.fc2 = nn.Linear(n_hidden, n_classes)
        self.config = dict(n_feats=n_feats, delay=delay,
                           n_hidden=n_hidden, n_classes=n_classes)
    def forward(self, x):
        return self.fc2(torch.tanh(self.fc1(x)))


class NARXRegressor(nn.Module):
    def __init__(self, n_feats=N_FEATS_S2, delay=DELAY, n_hidden=N_HIDDEN_S2):
        super().__init__()
        self.fc1 = nn.Linear(n_feats * (delay + 1), n_hidden)
        self.fc2 = nn.Linear(n_hidden, 1)
        self.config = dict(n_feats=n_feats, delay=delay, n_hidden=n_hidden)
    def forward(self, x):
        return self.fc2(torch.tanh(self.fc1(x))).squeeze(-1)

# =============================================================================
# Treinamento
# =============================================================================
def train_model(model, train_loader, val_loader, criterion,
                ckpt_path, stage_name="", n_epochs=MAX_EPOCHS, patience=PATIENCE):
    optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5, min_lr=1e-6)

    if MLFLOW_AVAILABLE:
        mlflow.log_params({
            f"{stage_name}_n_hidden":   model.config.get("n_hidden", ""),
            f"{stage_name}_delay":      DELAY,
            f"{stage_name}_lr":         LR,
            f"{stage_name}_batch_size": BATCH_SIZE,
        })

    best_val_loss, patience_counter = float('inf'), 0

    for epoch in range(1, n_epochs + 1):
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
            tmp = ckpt_path + ".tmp"
            torch.save({"model_state_dict": model.state_dict(),
                        "config": model.config, "epoch": epoch,
                        "val_loss": val_loss,
                        "train_date": str(datetime.now())}, tmp)
            os.replace(tmp, ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"  Early stop epoch {epoch} | melhor val={best_val_loss:.5f}")
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt["model_state_dict"])
    print(f"  Checkpoint: epoch={ckpt['epoch']} | val_loss={ckpt['val_loss']:.5f}")
    if MLFLOW_AVAILABLE:
        mlflow.pytorch.log_model(model, artifact_path=stage_name)
    return model

# =============================================================================
# Avaliação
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
    print(f"\n{'='*55}\n  Estágio 1 [{label}]\n{'='*55}")
    print(f"  Acurácia : {acc*100:.2f}%   F1 macro : {f1*100:.2f}%")
    print("\n  Matriz de Confusão:\n" + "\n".join(cm_lines))
    print("\n" + classification_report(y_true, preds, labels=[1,2,3,4],
          target_names=["A","B","C","D"], zero_division=0, digits=4))
    if MLFLOW_AVAILABLE:
        mlflow.log_metrics({f"s1_{label}_acc": acc, f"s1_{label}_f1": f1})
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
    print(f"\n{'='*55}\n  Estágio 2 [{label}]\n{'='*55}")
    print(f"  RMSE : {rmse:.4f}%   MAE : {mae:.4f}%   R² : {r2:.4f}")
    if MLFLOW_AVAILABLE:
        tag = label.replace(' ','_').replace('(','').replace(')','')
        mlflow.log_metrics({f"s2_{tag}_rmse": rmse,
                            f"s2_{tag}_mae": mae, f"s2_{tag}_r2": r2})
    return y_pred

# =============================================================================
# Execução principal
# =============================================================================
if __name__ == "__main__":
    if MLFLOW_AVAILABLE:
        mlflow.set_experiment("TCC_NARX_Pipeline")
        mlflow.start_run(run_name=f"NARX_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}")

    print(f"Carregando datasets: {[p for p in DATA_CSVS if os.path.exists(p)]}")
    df = load_dataset(DATA_CSVS)
    print(f"{len(df)} janelas | {df.sim_id.nunique()} sims")

    train_ids, val_ids, test_ids = split_by_degradation(df)
    print(f"Treino: {len(train_ids)} | Val: {len(val_ids)} | Teste: {len(test_ids)}")

    df_train = df[df.sim_id.isin(train_ids)].reset_index(drop=True)
    df_val   = df[df.sim_id.isin(val_ids)].reset_index(drop=True)
    df_test  = df[df.sim_id.isin(test_ids)].reset_index(drop=True)

    scaler_X, scaler_p, scaler_y = fit_scalers(df_train)

    X_train_n, p_train_n, y_train_n = apply_scalers(df_train, scaler_X, scaler_p, scaler_y)
    X_val_n,   p_val_n,   y_val_n   = apply_scalers(df_val,   scaler_X, scaler_p, scaler_y)
    X_test_n,  p_test_n,  y_test_n  = apply_scalers(df_test,  scaler_X, scaler_p, scaler_y)

    print(f"\nConstruindo sequências NARX (delay={DELAY})...")
    X_s1_tr, ord_tr = build_narx_sequences(df_train, X_train_n, train_ids)
    X_s1_va, ord_va = build_narx_sequences(df_val,   X_val_n,   val_ids)
    X_s1_te, ord_te = build_narx_sequences(df_test,  X_test_n,  test_ids)
    y_s1_tr = df_train[TARGET_S1].values[ord_tr] - 1
    y_s1_va = df_val[TARGET_S1].values[ord_va]   - 1
    y_s1_te = df_test[TARGET_S1].values[ord_te]  - 1

    # --- Estágio 1 ---
    print(f"\n{'='*55}\n  ESTÁGIO 1 — NARXClassifier\n{'='*55}")
    model1     = NARXClassifier()
    criterion1 = nn.CrossEntropyLoss()
    ckpt1      = f"{MODELS_DIR}/narx_classifier.pt"
    model1 = train_model(model1,
                         make_loader(X_s1_tr, y_s1_tr, dtype_y=torch.long),
                         make_loader(X_s1_va, y_s1_va, dtype_y=torch.long, shuffle=False),
                         criterion1, ckpt1, stage_name="stage1_classifier")

    _  = evaluate_classifier(model1, X_s1_tr, df_train[TARGET_S1].values[ord_tr], "Treino")
    _  = evaluate_classifier(model1, X_s1_va, df_val[TARGET_S1].values[ord_va],   "Val")
    preds_test = evaluate_classifier(model1, X_s1_te, df_test[TARGET_S1].values[ord_te], "Teste")

    # --- Estágio 2 ---
    X_tr_r = X_train_n[ord_tr];  X_va_r = X_val_n[ord_va];   X_te_r = X_test_n[ord_te]
    p_tr_r = p_train_n[ord_tr];  p_va_r = p_val_n[ord_va];   p_te_r = p_test_n[ord_te]
    deg_tr = df_train[TARGET_S2].values[ord_tr].astype(float)
    deg_va = df_val[TARGET_S2].values[ord_va].astype(float)
    deg_te = df_test[TARGET_S2].values[ord_te].astype(float)

    X_s2_tr = build_s2_from_ordered(X_tr_r, p_tr_r, len(ord_tr))
    X_s2_va = build_s2_from_ordered(X_va_r, p_va_r, len(ord_va))
    X_s2_te = build_s2_from_ordered(X_te_r, p_te_r, len(ord_te))
    y_s2_tr = y_train_n[ord_tr].astype(np.float32)
    y_s2_va = y_val_n[ord_va].astype(np.float32)

    print(f"\n{'='*55}\n  ESTÁGIO 2 — NARXRegressor\n{'='*55}")
    model2     = NARXRegressor()
    criterion2 = nn.MSELoss()
    ckpt2      = f"{MODELS_DIR}/narx_regressor.pt"
    model2 = train_model(model2,
                         make_loader(X_s2_tr, y_s2_tr),
                         make_loader(X_s2_va, y_s2_va, shuffle=False),
                         criterion2, ckpt2, stage_name="stage2_regressor")

    _ = evaluate_regressor(model2, X_s2_tr, deg_tr, scaler_y, "Treino pista real")
    _ = evaluate_regressor(model2, X_s2_va, deg_va, scaler_y, "Val    pista real")
    _ = evaluate_regressor(model2, X_s2_te, deg_te, scaler_y, "Teste  pista real")

    # --- Cascata ---
    preds_norm = scaler_p.transform(
        preds_test.reshape(-1,1).astype(float)).ravel().astype(np.float32)
    X_s2_cas   = build_s2_from_ordered(X_te_r, preds_norm, len(ord_te))
    y_pred_cas = evaluate_regressor(model2, X_s2_cas, deg_te, scaler_y,
                                    "Teste  pista predita (cascata)")
    y_pred_ref = evaluate_regressor(model2, X_s2_te,  deg_te, scaler_y,
                                    "Teste  pista real (referência)")
    delta = (np.sqrt(mean_squared_error(deg_te, y_pred_cas)) -
             np.sqrt(mean_squared_error(deg_te, y_pred_ref)))
    print(f"\n  ΔRMSE cascata vs pista real: {delta:+.4f}%")
    if MLFLOW_AVAILABLE:
        mlflow.log_metric("delta_rmse_cascade", delta)

    # --- Salvar artefatos ---
    joblib.dump(scaler_X, f"{MODELS_DIR}/narx_scaler_X.pkl")
    joblib.dump(scaler_p, f"{MODELS_DIR}/narx_scaler_pista.pkl")
    joblib.dump(scaler_y, f"{MODELS_DIR}/narx_scaler_y.pkl")
    with open(f"{MODELS_DIR}/narx_split_indices.json", "w") as f:
        json.dump({"train_sim_ids": sorted(train_ids),
                   "val_sim_ids":   sorted(val_ids),
                   "test_sim_ids":  sorted(test_ids),
                   "generated_at":  str(datetime.now())}, f, indent=2)

    if MLFLOW_AVAILABLE:
        mlflow.log_artifact(f"{MODELS_DIR}/narx_split_indices.json")
        mlflow.end_run()

    print("\n=== PIPELINE NARX CONCLUÍDA ===")
    for fname in sorted(os.listdir(MODELS_DIR)):
        print(f"  {fname}")
