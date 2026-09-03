"""
=============================================================================
INFERÊNCIA NOS DADOS DE TESTE INDEPENDENTES
TCC Gabriel S. Mozel
=============================================================================
Carrega os modelos NARX e LSTM já treinados e avalia cada conjunto de dados
gerado com seeds diferentes em dados/resultados_<seed>/dataset_ML.csv.

Uso:
    python Inferencia_Dados.py

Pré-requisitos:
    - NARX_Pipeline.py e LSTM_Pipeline.py já rodados (modelos em Python/models/)
    - DoE_Simulacoes.py rodado (dados em dados/resultados_<seed>/)
=============================================================================
"""

import os
import sys
import glob
import json
import logging
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import torch
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix,
    classification_report, mean_squared_error,
    mean_absolute_error, r2_score,
)

# =============================================================================
# Caminhos
# =============================================================================
ROOT       = Path(__file__).resolve().parent.parent
MODELS_DIR = Path(__file__).resolve().parent / "models"
DADOS_DIR  = ROOT / "dados"

# --- Logger ---
_LOG_DIR  = Path(__file__).resolve().parent / "logs" / "Inferencia_Dados"
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_RUN_TS   = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
_LOG_FILE = _LOG_DIR / f"Inferencia_Dados_{_RUN_TS}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(_LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)

# =============================================================================
# Colunas (idênticas às pipelines de treino)
# =============================================================================
FEATURE_COLS = [
    "transm_assento",    # rms_assento / rms_chassi
    "kurtosis_assento",  # adimensional
    "crest_assento",     # peak / rms_assento
    "peak_rel_chassi",   # peak_assento / rms_chassi
    "vel_kmh",           # controlada
]
TARGET_S1 = "pista_cn"
TARGET_S2 = "deg_pct"

# =============================================================================
# Definição das arquiteturas (deve ser idêntica às pipelines de treino)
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


# =============================================================================
# Carregamento de modelos
# =============================================================================
def load_model(ckpt_path: Path, model_class, **kwargs):
    ckpt = torch.load(ckpt_path, weights_only=True)
    cfg  = ckpt["model_state_dict"]
    model = model_class(**kwargs)
    model.load_state_dict(ckpt["model_state_dict"])
    model.eval()
    return model, ckpt.get("config", {})


def load_all_models():
    """Carrega os 4 modelos e os scalers dos dois pipelines."""
    # --- NARX ---
    ckpt_nc = torch.load(MODELS_DIR / "narx_classifier.pt", weights_only=True)
    ckpt_nr = torch.load(MODELS_DIR / "narx_regressor.pt",  weights_only=True)
    cfg_nc  = ckpt_nc["config"]
    cfg_nr  = ckpt_nr["config"]

    narx_cls = NARXClassifier(**cfg_nc)
    narx_cls.load_state_dict(ckpt_nc["model_state_dict"])
    narx_cls.eval()

    narx_reg = NARXRegressor(**cfg_nr)
    narx_reg.load_state_dict(ckpt_nr["model_state_dict"])
    narx_reg.eval()

    # --- LSTM ---
    ckpt_lc = torch.load(MODELS_DIR / "lstm_classifier.pt", weights_only=True)
    ckpt_lr = torch.load(MODELS_DIR / "lstm_regressor.pt",  weights_only=True)
    cfg_lc  = ckpt_lc["config"]
    cfg_lr  = ckpt_lr["config"]

    lstm_cls = LSTMClassifier(**{k: v for k, v in cfg_lc.items() if k != "seq_len"})
    lstm_cls.load_state_dict(ckpt_lc["model_state_dict"])
    lstm_cls.eval()

    lstm_reg = LSTMRegressor(**{k: v for k, v in cfg_lr.items() if k != "seq_len"})
    lstm_reg.load_state_dict(ckpt_lr["model_state_dict"])
    lstm_reg.eval()

    # --- Scalers ---
    sx_narx = joblib.load(MODELS_DIR / "scaler_X.pkl")
    sp_narx = joblib.load(MODELS_DIR / "scaler_pista.pkl")
    sy_narx = joblib.load(MODELS_DIR / "scaler_y.pkl")

    sx_lstm = joblib.load(MODELS_DIR / "scaler_X_lstm.pkl")
    sp_lstm = joblib.load(MODELS_DIR / "scaler_pista_lstm.pkl")
    sy_lstm = joblib.load(MODELS_DIR / "scaler_y_lstm.pkl")

    log.info("Modelos e scalers carregados de %s", MODELS_DIR)
    log.info("  NARX classifier config: %s", cfg_nc)
    log.info("  NARX regressor config : %s", cfg_nr)
    log.info("  LSTM classifier config: %s", cfg_lc)
    log.info("  LSTM regressor config : %s", cfg_lr)

    return (narx_cls, narx_reg, lstm_cls, lstm_reg,
            sx_narx, sp_narx, sy_narx,
            sx_lstm, sp_lstm, sy_lstm,
            cfg_nc, cfg_lr)


# =============================================================================
# Construção de sequências NARX (tapped-delay)
# =============================================================================
def build_narx_sequences(df, X_norm, sim_ids, delay):
    idx_map = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    rows_seq, y_cls, y_reg = [], [], []
    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        X_sim = X_norm[indices]
        T_sim, n_f = X_sim.shape
        X_padded = np.vstack([np.zeros((delay, n_f)), X_sim])
        pista_raw = int(df[TARGET_S1].values[indices[0]])
        deg_raw   = float(df[TARGET_S2].values[indices[0]])
        for t in range(T_sim):
            taps = [X_padded[t + delay - k] for k in range(delay + 1)]
            rows_seq.append(np.concatenate(taps))
            y_cls.append(pista_raw)
            y_reg.append(deg_raw)

    return (np.array(rows_seq, dtype=np.float32),
            np.array(y_cls, dtype=np.int64),
            np.array(y_reg, dtype=np.float32))


def build_narx_s2(df, X_norm, pista_norm, sim_ids, delay):
    X_s2 = np.hstack([X_norm, pista_norm.reshape(-1, 1)]).astype(np.float32)
    return build_narx_sequences(df, X_s2, sim_ids, delay)


# =============================================================================
# Construção de sequências LSTM (janela deslizante)
# =============================================================================
def build_lstm_sequences(df, X_feat, sim_ids, seq_len):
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
            np.array(y_cls, dtype=np.int64),
            np.array(y_reg, dtype=np.float32))


def build_lstm_s2(df, X_norm, pista_norm, sim_ids, seq_len):
    X_s2 = np.hstack([X_norm, pista_norm.reshape(-1, 1)]).astype(np.float32)
    return build_lstm_sequences(df, X_s2, sim_ids, seq_len)


# =============================================================================
# Avaliação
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

    log.info(
        "\n%s\n  Classificador  [%s]\n%s\n"
        "  Acurácia : %.2f %%\n  F1 macro : %.2f %%\n"
        "\n  Matriz de Confusão:\n%s\n\n%s",
        "="*60, label, "="*60, acc * 100, f1 * 100,
        "\n".join(cm_lines),
        classification_report(y_true, preds, labels=[1, 2, 3, 4],
                               target_names=["A", "B", "C", "D"],
                               zero_division=0, digits=4),
    )
    return preds, acc, f1


def eval_regressor(model, X, y_true_raw, scaler_y, label):
    with torch.no_grad():
        y_norm = model(torch.tensor(X, dtype=torch.float32)).numpy()

    y_pred = scaler_y.inverse_transform(y_norm.reshape(-1, 1)).ravel()
    rmse   = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae    = mean_absolute_error(y_true_raw, y_pred)
    r2     = r2_score(y_true_raw, y_pred)

    log.info(
        "\n%s\n  Regressor  [%s]\n%s\n"
        "  RMSE : %.4f %%\n  MAE  : %.4f %%\n  R²   : %.4f",
        "="*60, label, "="*60, rmse, mae, r2,
    )
    return rmse, mae, r2


# =============================================================================
# Pipeline de inferência para um dataset
# =============================================================================
def run_inference(csv_path: Path, models_tuple, label: str):
    (narx_cls, narx_reg, lstm_cls, lstm_reg,
     sx_narx, sp_narx, sy_narx,
     sx_lstm, sp_lstm, sy_lstm,
     cfg_nc, cfg_lr) = models_tuple

    delay    = cfg_nc["delay"]
    seq_len  = cfg_lr["seq_len"]

    log.info("\n%s\n  DATASET: %s\n%s", "="*60, label, "="*60)

    df = pd.read_csv(csv_path).sort_values("sim_id").reset_index(drop=True)
    sim_ids = sorted(df["sim_id"].unique().tolist())
    log.info("%d janelas | %d simulações", len(df), len(sim_ids))

    # --- Normalização com scalers do treino ---
    X_narx = sx_narx.transform(df[FEATURE_COLS].values).astype(np.float32)
    p_narx = sp_narx.transform(df[[TARGET_S1]].values.astype(float)).ravel().astype(np.float32)

    X_lstm = sx_lstm.transform(df[FEATURE_COLS].values).astype(np.float32)
    p_lstm = sp_lstm.transform(df[[TARGET_S1]].values.astype(float)).ravel().astype(np.float32)

    results = {}

    # =========================================================================
    # NARX
    # =========================================================================
    log.info("\n--- NARX ---")
    Xn, yn_cls, yn_reg = build_narx_sequences(df, X_narx, sim_ids, delay)

    preds_narx, acc_n, f1_n = eval_classifier(
        narx_cls, Xn, yn_cls, f"NARX Classificador [{label}]")

    # S2 com pista real (referência)
    Xn2_real, _, yn_reg2 = build_narx_s2(df, X_narx, p_narx, sim_ids, delay)
    y_n2_norm = sy_narx.transform(yn_reg2.reshape(-1, 1)).ravel().astype(np.float32)
    rmse_n_real, mae_n_real, r2_n_real = eval_regressor(
        narx_reg, Xn2_real, yn_reg2, sy_narx, f"NARX Regressor pista real [{label}]")

    # S2 com pista predita (cascata)
    preds_narx_norm = sp_narx.transform(
        preds_narx.reshape(-1, 1).astype(float)).ravel().astype(np.float32)
    Xn2_pred, _, _ = build_narx_s2(df, X_narx, preds_narx_norm, sim_ids, delay)
    rmse_n_cas, mae_n_cas, r2_n_cas = eval_regressor(
        narx_reg, Xn2_pred, yn_reg2, sy_narx, f"NARX Regressor cascata [{label}]")

    log.info("NARX ΔRMSE cascata = %+.4f %%", rmse_n_cas - rmse_n_real)

    results["narx"] = dict(
        acc=acc_n, f1=f1_n,
        rmse_real=rmse_n_real, mae_real=mae_n_real, r2_real=r2_n_real,
        rmse_cas=rmse_n_cas,   mae_cas=mae_n_cas,   r2_cas=r2_n_cas,
    )

    # =========================================================================
    # LSTM
    # =========================================================================
    log.info("\n--- LSTM ---")
    Xl, yl_cls, yl_reg = build_lstm_sequences(df, X_lstm, sim_ids, seq_len)

    preds_lstm, acc_l, f1_l = eval_classifier(
        lstm_cls, Xl, yl_cls, f"LSTM Classificador [{label}]")

    # S2 com pista real (referência)
    Xl2_real, _, yl_reg2 = build_lstm_s2(df, X_lstm, p_lstm, sim_ids, seq_len)
    rmse_l_real, mae_l_real, r2_l_real = eval_regressor(
        lstm_reg, Xl2_real, yl_reg2, sy_lstm, f"LSTM Regressor pista real [{label}]")

    # S2 com pista predita (cascata)
    preds_lstm_norm = sp_lstm.transform(
        preds_lstm.reshape(-1, 1).astype(float)).ravel().astype(np.float32)

    # Mapear pista predita por sequência → por janela original via voto majoritário
    p_lstm_pred_per_row = np.zeros(len(df), dtype=np.float32)
    seq_idx = 0
    for sid in sorted(sim_ids):
        n_win = (df[df["sim_id"] == sid].shape[0] - seq_len + 1)
        n_win = max(n_win, 0)
        seqs  = preds_lstm[seq_idx: seq_idx + n_win]
        pista_pred = int(np.bincount(seqs - 1).argmax()) + 1 if len(seqs) > 0 else 1
        row_idx = df.index[df["sim_id"] == sid].tolist()
        for ri in row_idx:
            p_lstm_pred_per_row[ri] = pista_pred
        seq_idx += n_win

    p_lstm_cas_norm = sp_lstm.transform(
        p_lstm_pred_per_row.reshape(-1, 1)).ravel().astype(np.float32)
    Xl2_pred, _, _ = build_lstm_s2(df, X_lstm, p_lstm_cas_norm, sim_ids, seq_len)
    rmse_l_cas, mae_l_cas, r2_l_cas = eval_regressor(
        lstm_reg, Xl2_pred, yl_reg2, sy_lstm, f"LSTM Regressor cascata [{label}]")

    log.info("LSTM ΔRMSE cascata = %+.4f %%", rmse_l_cas - rmse_l_real)

    results["lstm"] = dict(
        acc=acc_l, f1=f1_l,
        rmse_real=rmse_l_real, mae_real=mae_l_real, r2_real=r2_l_real,
        rmse_cas=rmse_l_cas,   mae_cas=mae_l_cas,   r2_cas=r2_l_cas,
    )

    return results


# =============================================================================
# MAIN
# =============================================================================
if __name__ == "__main__":
    log.info("Carregando modelos treinados...")
    models = load_all_models()

    # Encontra todas as pastas resultados_* dentro de dados/
    pastas = sorted(glob.glob(str(DADOS_DIR / "resultados_*")))
    if not pastas:
        log.error("Nenhuma pasta encontrada em %s. "
                  "Execute DoE_Simulacoes.py primeiro.", DADOS_DIR)
        sys.exit(1)

    log.info("Pastas encontradas: %s", [Path(p).name for p in pastas])

    todos_resultados = {}
    for pasta in pastas:
        csv = Path(pasta) / "dataset_ML.csv"
        if not csv.exists():
            log.warning("dataset_ML.csv não encontrado em %s — pulando.", pasta)
            continue
        label = Path(pasta).name  # ex: resultados_10
        res   = run_inference(csv, models, label)
        todos_resultados[label] = res

    # =========================================================================
    # Tabela resumo final
    # =========================================================================
    log.info("\n%s\n  RESUMO GERAL\n%s", "="*60, "="*60)
    header = (f"{'Dataset':<20} {'Modelo':<6} {'S1 Acc':>8} {'S1 F1':>7} "
              f"{'RMSE Real':>10} {'R² Real':>8} {'RMSE Cas':>10} {'R² Cas':>8}")
    log.info(header)
    log.info("-" * len(header))

    for dataset, res in todos_resultados.items():
        for modelo, m in res.items():
            log.info(
                f"{dataset:<20} {modelo:<6} {m['acc']*100:>7.2f}%  {m['f1']:>6.4f}  "
                f"{m['rmse_real']:>9.4f}%  {m['r2_real']:>7.4f}  "
                f"{m['rmse_cas']:>9.4f}%  {m['r2_cas']:>7.4f}"
            )

    log.info("\nLog salvo em: %s", _LOG_FILE)
