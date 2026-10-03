"""
=============================================================================
PIPELINE LSTM TWO-STAGE — TCC Gabriel S. Mozel
=============================================================================
Estágio 1 – Classificador de Via (LSTM):
    Entradas : sequência de janelas com rms_chassi, rms_assento, rms_cerebro,
               peak_assento, kurtosis_assento, crest_assento, vel_kmh  (7 features)
    Alvo     : pista_cn  {1=A, 2=B, 3=C, 4=D}

Estágio 2 – Regressor de Degradação (LSTM):
    Entradas : mesmas 7 features + pista_cn_pred do Estágio 1  (8 features)
    Alvo     : deg_pct  [50 – 100 %]

Arquitetura:
    LSTM (hidden=32, 2 camadas, dropout=0.2)  +  camada linear na saída
    Normalização MinMax [-1, 1]
    Sequências de SEQ_LEN janelas consecutivas dentro de cada simulação

Divisão sem data leakage (nível de simulação):
    Treino → deg_pct ∈ {70, 80, 90, 100}   (96 sims)
    Val    → deg_pct = 60                   (24 sims)
    Teste  → deg_pct = 50                   (24 sims)

Databricks:
    - MLflow é usado automaticamente quando disponível (logging de métricas,
      parâmetros e artefatos)
    - Ajuste DATA_CSV e MODELS_DIR para caminhos DBFS quando necessário
      (ex.: DATA_CSV = Path("/dbfs/mnt/tcc/resultados/dataset_ML.csv"))
=============================================================================
"""

# =============================================================================
# SEÇÃO 0 — Imports e constantes
# =============================================================================
import os
import json
import logging
import sys
import joblib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix,
    classification_report, mean_squared_error,
    mean_absolute_error, r2_score,
)

# --- MLflow (opcional — ativo automaticamente no Databricks) ---
try:
    import mlflow
    import mlflow.pytorch
    MLFLOW_AVAILABLE = True
except ImportError:
    MLFLOW_AVAILABLE = False

# --- Detectar ambiente Databricks ---
ON_DATABRICKS = "DATABRICKS_RUNTIME_VERSION" in os.environ

# --- Reprodutibilidade ---
SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)

# --- Hiperparâmetros LSTM ---
SEQ_LEN     = 10    # janelas consecutivas por sequência (5 s de contexto)
HIDDEN_SIZE = 32    # neurônios ocultos por camada LSTM
NUM_LAYERS  = 2     # camadas LSTM empilhadas
DROPOUT     = 0.2   # dropout entre camadas (aplicado se NUM_LAYERS > 1)
BATCH_SIZE  = 64
LR          = 1e-3
WEIGHT_DECAY = 1e-4
MAX_EPOCHS  = 500
PATIENCE    = 30    # early stopping
LR_PATIENCE = 10    # ReduceLROnPlateau

# --- Caminhos ---
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
# sementes de abril (1, 15 e 35, fase variavel). A semente 1 nao faz parte da
# campanha A atual: gere com DoE_Simulacoes.run_doe(str(C.DADOS / "resultados"), seed_base=1)
ROOT       = C.DADOS
# 3 seeds de treino: 1, 15, 35 (sim_id offsets 0, 1000, 2000)
DATA_CSVS  = [
    ROOT / "resultados"    / "dataset_ML.csv",
    ROOT / "resultados_15" / "dataset_ML.csv",
    ROOT / "resultados_35" / "dataset_ML.csv",
]
MODELS_DIR = C.MODELOS
MODELS_DIR.mkdir(exist_ok=True)

# --- Colunas ---
# Apenas features adimensionais ou controladas — sem RMS absolutos nem cérebro.
# Sensores necessários em campo: chassi + assento (2 acelerômetros).
FEATURE_COLS_S1 = [
    "transm_assento",    # rms_assento / rms_chassi
    "kurtosis_assento",  # adimensional
    "crest_assento",     # peak / rms_assento
    "peak_rel_chassi",   # peak_assento / rms_chassi
    "vel_kmh",           # controlada
]
FEATURE_COLS_S2_BASE = FEATURE_COLS_S1   # mesmo conjunto para Estágio 2

TARGET_S1  = "pista_cn"
TARGET_S2  = "deg_pct"

N_FEATS_S1 = len(FEATURE_COLS_S1)           # 5
N_FEATS_S2 = len(FEATURE_COLS_S2_BASE) + 1  # 6  (5 base + pista_cn_pred)
N_CLASSES  = 4

# --- Logger — arquivo em logs/<script>/<script>_<datetime>.log ---
_SCRIPT_NAME = Path(__file__).stem
_LOG_DIR     = C.LOGS / _SCRIPT_NAME
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_RUN_TS      = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
_LOG_FILE    = _LOG_DIR / f"{_SCRIPT_NAME}_{_RUN_TS}.log"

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
log.info("Log iniciado: %s", _LOG_FILE)
log.info("Ambiente: %s", "Databricks" if ON_DATABRICKS else "Local")
log.info("MLflow disponível: %s", MLFLOW_AVAILABLE)

def _excepthook(exc_type, exc_value, exc_tb):
    log.critical("Exceção não capturada", exc_info=(exc_type, exc_value, exc_tb))
    sys.__excepthook__(exc_type, exc_value, exc_tb)

sys.excepthook = _excepthook


# =============================================================================
# SEÇÃO 1 — Carregamento de dados
# =============================================================================
def load_dataset(csv_paths: list) -> pd.DataFrame:
    """Carrega e concatena múltiplos datasets (seeds diferentes).
    Os sim_ids já vêm com offset aplicado pelo DoE_Simulacoes, sem colisão."""
    dfs = [pd.read_csv(p) for p in csv_paths if Path(p).exists()]
    df  = pd.concat(dfs, ignore_index=True)
    df  = df.sort_values(["sim_id"]).reset_index(drop=True)
    return df


# =============================================================================
# SEÇÃO 2 — Divisão por simulação (sem data leakage)
# =============================================================================
def split_by_degradation(df: pd.DataFrame):
    """
    Split estratificado ao nível de simulação por (pista_cn × deg_pct).

    O dataset tem 4 pistas × 6 graus × 6 velocidades = 144 sims.
    Para cada um dos 24 grupos (pista, deg_pct) com 6 sims (uma por vel):
        Treino : 4 sims  (≈ 67 %)
        Val    : 1 sim   (≈ 17 %)
        Teste  : 1 sim   (≈ 17 %)

    Resultado: Treino=96 | Val=24 | Teste=24
    Todas as 4 pistas e todos os graus de degradação aparecem em cada split,
    garantindo interpolação (não extrapolação) e sem data leakage.
    """
    sim_info = (df[["sim_id", "pista_cn", "deg_pct"]]
                .drop_duplicates()
                .sort_values("sim_id")
                .reset_index(drop=True))

    rng = np.random.default_rng(SEED)
    train_ids, val_ids, test_ids = [], [], []

    for (_, _), group in sim_info.groupby(["pista_cn", "deg_pct"]):
        sims = group["sim_id"].tolist()
        rng.shuffle(sims)
        train_ids += sims[:4]
        val_ids   += sims[4:5]
        test_ids  += sims[5:6]

    return sorted(train_ids), sorted(val_ids), sorted(test_ids)


# =============================================================================
# SEÇÃO 3 — Normalização MinMax [-1, 1]
# =============================================================================
def fit_scalers(df_train: pd.DataFrame):
    scaler_X = MinMaxScaler(feature_range=(-1, 1))
    scaler_X.fit(df_train[FEATURE_COLS_S1].values)

    scaler_p = MinMaxScaler(feature_range=(-1, 1))
    scaler_p.fit(np.array([[1], [2], [3], [4]], dtype=float))

    scaler_y = MinMaxScaler(feature_range=(-1, 1))
    scaler_y.fit(df_train[[TARGET_S2]].values)

    return scaler_X, scaler_p, scaler_y


def apply_scalers(df: pd.DataFrame, scaler_X, scaler_p, scaler_y):
    X_norm = scaler_X.transform(df[FEATURE_COLS_S1].values)
    p_norm = scaler_p.transform(df[[TARGET_S1]].values.reshape(-1, 1)).ravel()
    y_norm = scaler_y.transform(df[[TARGET_S2]].values).ravel()
    return X_norm, p_norm, y_norm


# =============================================================================
# SEÇÃO 4 — Construção das sequências LSTM
# =============================================================================
def build_lstm_sequences(df: pd.DataFrame, X_feat: np.ndarray,
                          sim_ids: list, seq_len: int = SEQ_LEN):
    """
    Para cada simulação, cria sequências deslizantes de comprimento seq_len.
    Cada amostra: X.shape = (seq_len, n_feats), alvo = label da simulação.
    Simulações distintas nunca se misturam em uma mesma sequência.

    Retorna:
        X_seq  : (N, seq_len, n_feats)  float32
        y_cls  : (N,)  int   — pista_cn − 1  (0-3)
        y_reg  : (N,)  float — deg_pct normalizado
        y_cls_raw : (N,)  int — pista_cn (1-4, para avaliação)
        y_reg_raw : (N,)  float — deg_pct original (50-100)
    """
    idx_map: dict[int, list[int]] = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    X_list, y_cls_list, y_reg_list = [], [], []
    y_cls_raw_list, y_reg_raw_list = [], []

    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        if len(indices) < seq_len:
            log.warning("sim_id=%d tem apenas %d janelas (< SEQ_LEN=%d) — ignorada",
                        sid, len(indices), seq_len)
            continue

        X_sim     = X_feat[indices]                          # (T, n_feats)
        pista_raw = int(df[TARGET_S1].values[indices[0]])    # constante na sim
        deg_raw   = float(df[TARGET_S2].values[indices[0]])  # constante na sim
        pista_cls = pista_raw - 1                            # 0-3

        for t in range(len(indices) - seq_len + 1):
            X_list.append(X_sim[t: t + seq_len])
            y_cls_list.append(pista_cls)
            y_reg_list.append(deg_raw)
            y_cls_raw_list.append(pista_raw)
            y_reg_raw_list.append(deg_raw)

    X_seq = np.array(X_list, dtype=np.float32)   # (N, seq_len, n_feats)
    return (X_seq,
            np.array(y_cls_list, dtype=np.int64),
            np.array(y_reg_list, dtype=np.float32),
            np.array(y_cls_raw_list, dtype=np.int64),
            np.array(y_reg_raw_list, dtype=np.float32))


def build_lstm_sequences_s2(df: pd.DataFrame, X_norm: np.ndarray,
                              pista_norm: np.ndarray, scaler_y,
                              sim_ids: list, seq_len: int = SEQ_LEN):
    """
    Variante para Estágio 2: acrescenta pista_cn_norm como 8ª feature.
    pista_norm pode ser real (teacher forcing) ou predita (inferência).
    """
    s2_base_idx = [FEATURE_COLS_S1.index(c) for c in FEATURE_COLS_S2_BASE]
    X_s2 = np.hstack([
        X_norm[:, s2_base_idx],           # (N, 7)
        pista_norm.reshape(-1, 1),         # (N, 1)
    ]).astype(np.float32)                  # (N, 8)

    X_seq, _, y_reg_raw_arr, _, y_reg_raw_ret = build_lstm_sequences(
        df, X_s2, sim_ids, seq_len
    )
    # Normalizar target para treino
    y_reg_norm = scaler_y.transform(y_reg_raw_ret.reshape(-1, 1)).ravel().astype(np.float32)
    return X_seq, y_reg_norm, y_reg_raw_ret


# =============================================================================
# SEÇÃO 5 — Dataset e DataLoader
# =============================================================================
class SeqDataset(Dataset):
    def __init__(self, X: np.ndarray, y: np.ndarray, dtype_y=torch.float32):
        self.X = torch.tensor(X, dtype=torch.float32)  # (N, seq_len, n_feats)
        self.y = torch.tensor(y, dtype=dtype_y)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y[i]


def make_loader(X, y, dtype_y=torch.float32, shuffle=True):
    return DataLoader(SeqDataset(X, y, dtype_y), batch_size=BATCH_SIZE,
                      shuffle=shuffle)


# =============================================================================
# SEÇÃO 6 — Modelos LSTM
# =============================================================================
class LSTMClassifier(nn.Module):
    """
    Classificador de via — Estágio 1.
    Entrada : (batch, SEQ_LEN, 8)   — inclui transm_assento
    LSTM    : hidden=32, 2 camadas, dropout=0.2
    Saída   : 4 logits → CrossEntropyLoss
    """
    def __init__(self, n_feats: int = N_FEATS_S1,
                 hidden_size: int = HIDDEN_SIZE,
                 num_layers: int = NUM_LAYERS,
                 dropout: float = DROPOUT,
                 n_classes: int = N_CLASSES):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=n_feats,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.fc = nn.Linear(hidden_size, n_classes)
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout,
                           n_classes=n_classes, seq_len=SEQ_LEN)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch, seq_len, n_feats)
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])   # último timestep → logits


class LSTMRegressor(nn.Module):
    """
    Regressor de degradação — Estágio 2.
    Entrada : (batch, SEQ_LEN, 9)   — 8 base + pista_cn_pred
    LSTM    : hidden=32, 2 camadas, dropout=0.2
    Saída   : escalar linear (deg_pct normalizado)
    """
    def __init__(self, n_feats: int = N_FEATS_S2,
                 hidden_size: int = HIDDEN_SIZE,
                 num_layers: int = NUM_LAYERS,
                 dropout: float = DROPOUT):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=n_feats,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.fc = nn.Linear(hidden_size, 1)
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout,
                           seq_len=SEQ_LEN)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :]).squeeze(-1)


# =============================================================================
# SEÇÃO 7 — Função de treinamento
# =============================================================================
def train_model(model: nn.Module,
                train_loader: DataLoader,
                val_loader: DataLoader,
                criterion,
                ckpt_path: Path,
                stage_name: str = "",
                n_epochs: int = MAX_EPOCHS,
                patience: int = PATIENCE) -> nn.Module:
    """
    Treina com Adam + ReduceLROnPlateau + early stopping.
    Registra métricas no MLflow quando disponível.
    """
    optimizer = torch.optim.Adam(model.parameters(),
                                 lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5, min_lr=1e-6)

    best_val_loss    = float('inf')
    patience_counter = 0

    # Log hiperparâmetros no MLflow
    if MLFLOW_AVAILABLE:
        mlflow.log_params({
            f"{stage_name}_hidden_size": HIDDEN_SIZE,
            f"{stage_name}_num_layers":  NUM_LAYERS,
            f"{stage_name}_dropout":     DROPOUT,
            f"{stage_name}_seq_len":     SEQ_LEN,
            f"{stage_name}_lr":          LR,
            f"{stage_name}_batch_size":  BATCH_SIZE,
        })

    for epoch in range(1, n_epochs + 1):
        # --- Treino ---
        model.train()
        running = 0.0
        for X_b, y_b in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(X_b), y_b)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            running += loss.item() * len(X_b)
        train_loss = running / len(train_loader.dataset)

        # --- Validação ---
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
            log.info("Epoch %4d | train=%.5f | val=%.5f | lr=%.2e",
                     epoch, train_loss, val_loss,
                     optimizer.param_groups[0]['lr'])

        # --- Early stopping + checkpoint atômico ---
        if val_loss < best_val_loss:
            best_val_loss    = val_loss
            patience_counter = 0
            tmp_path = ckpt_path.with_suffix(".tmp")
            torch.save({
                'model_state_dict': model.state_dict(),
                'config': model.config,
                'epoch': epoch,
                'val_loss': val_loss,
                'train_date': str(datetime.now()),
            }, str(tmp_path))
            tmp_path.replace(ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                log.info("Early stop na epoch %d (melhor val=%.5f)",
                         epoch, best_val_loss)
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    log.info("Melhor checkpoint: epoch=%d | val_loss=%.5f",
             ckpt['epoch'], ckpt['val_loss'])

    # Salvar modelo no MLflow
    if MLFLOW_AVAILABLE:
        mlflow.pytorch.log_model(model, artifact_path=stage_name)
        log.info("Modelo '%s' salvo no MLflow", stage_name)

    return model


# =============================================================================
# SEÇÃO 8 — Funções de avaliação
# =============================================================================
def evaluate_classifier(model: nn.Module, X: np.ndarray, y_true: np.ndarray,
                         label: str = "") -> np.ndarray:
    """y_true: inteiros 1-4. Retorna preds 1-4."""
    model.eval()
    with torch.no_grad():
        preds = (model(torch.tensor(X, dtype=torch.float32))
                 .argmax(dim=1).numpy() + 1)

    acc = accuracy_score(y_true, preds)
    f1  = f1_score(y_true, preds, average='macro', zero_division=0)
    cm  = confusion_matrix(y_true, preds, labels=[1, 2, 3, 4])

    cm_lines = ["       A    B    C    D"]
    for i, row in enumerate(cm):
        cm_lines.append("    " + "ABCD"[i] + "".join(f"  {v:4d}" for v in row))

    log.info(
        "\n%s\n  Estágio 1 — Classificador de Via  [%s]\n%s\n"
        "  Acurácia : %.2f %%\n  F1 macro : %.2f %%\n"
        "\n  Matriz de Confusão:\n%s\n\n%s",
        "="*60, label, "="*60, acc * 100, f1 * 100,
        "\n".join(cm_lines),
        classification_report(y_true, preds,
                               labels=[1, 2, 3, 4],
                               target_names=["A", "B", "C", "D"],
                               zero_division=0, digits=4),
    )

    if MLFLOW_AVAILABLE:
        mlflow.log_metrics({
            f"s1_{label.replace(' ', '_')}_accuracy": acc,
            f"s1_{label.replace(' ', '_')}_f1_macro": f1,
        })

    return preds


def evaluate_regressor(model: nn.Module, X: np.ndarray, y_true_raw: np.ndarray,
                        scaler_y: MinMaxScaler, label: str = "") -> np.ndarray:
    """y_true_raw: deg_pct em escala original (50-100)."""
    model.eval()
    with torch.no_grad():
        y_norm = model(torch.tensor(X, dtype=torch.float32)).numpy()

    y_pred = scaler_y.inverse_transform(y_norm.reshape(-1, 1)).ravel()
    rmse   = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae    = mean_absolute_error(y_true_raw, y_pred)
    r2     = r2_score(y_true_raw, y_pred)

    log.info(
        "\n%s\n  Estágio 2 — Regressor de Degradação  [%s]\n%s\n"
        "  RMSE : %.4f %%\n  MAE  : %.4f %%\n  R²   : %.4f",
        "="*60, label, "="*60, rmse, mae, r2,
    )

    if MLFLOW_AVAILABLE:
        tag = label.replace(' ', '_').replace('(', '').replace(')', '')
        mlflow.log_metrics({
            f"s2_{tag}_rmse": rmse,
            f"s2_{tag}_mae":  mae,
            f"s2_{tag}_r2":   r2,
        })

    return y_pred


# =============================================================================
# SEÇÃO 9 — Carregamento e preparação dos dados
# =============================================================================
if MLFLOW_AVAILABLE:
    mlflow.set_experiment("TCC_LSTM_Pipeline")
    mlflow.start_run(run_name=f"LSTM_{_RUN_TS}")
    log.info("MLflow run iniciado: %s", mlflow.active_run().info.run_id)

log.info("%s\n  Carregando dataset...\n%s", "="*60, "="*60)
df = load_dataset(DATA_CSVS)
log.info("%d janelas | %d simulações | %d seeds",
         len(df), df.sim_id.nunique(), len([p for p in DATA_CSVS if Path(p).exists()]))

train_ids, val_ids, test_ids = split_by_degradation(df)
log.info("Treino: %d sims | Val: %d sims | Teste: %d sims",
         len(train_ids), len(val_ids), len(test_ids))

df_train = df[df.sim_id.isin(train_ids)].reset_index(drop=True)
df_val   = df[df.sim_id.isin(val_ids)].reset_index(drop=True)
df_test  = df[df.sim_id.isin(test_ids)].reset_index(drop=True)

log.info("Ajustando scalers no conjunto de treino...")
scaler_X, scaler_p, scaler_y = fit_scalers(df_train)

X_train_n, p_train_n, y_train_n = apply_scalers(df_train, scaler_X, scaler_p, scaler_y)
X_val_n,   p_val_n,   y_val_n   = apply_scalers(df_val,   scaler_X, scaler_p, scaler_y)
X_test_n,  p_test_n,  y_test_n  = apply_scalers(df_test,  scaler_X, scaler_p, scaler_y)


# =============================================================================
# SEÇÃO 10 — Estágio 1: Classificador de Via (LSTM)
# =============================================================================
log.info("Construindo sequências LSTM (SEQ_LEN=%d)...", SEQ_LEN)

X_s1_tr, y_s1_tr_cls, _, y_s1_tr_raw, _ = build_lstm_sequences(
    df_train, X_train_n, train_ids)
X_s1_va, y_s1_va_cls, _, y_s1_va_raw, _ = build_lstm_sequences(
    df_val,   X_val_n,   val_ids)
X_s1_te, y_s1_te_cls, _, y_s1_te_raw, _ = build_lstm_sequences(
    df_test,  X_test_n,  test_ids)

log.info("Stage 1 — Treino: %s | Val: %s | Teste: %s",
         X_s1_tr.shape, X_s1_va.shape, X_s1_te.shape)

loader_s1_tr = make_loader(X_s1_tr, y_s1_tr_cls, dtype_y=torch.long)
loader_s1_va = make_loader(X_s1_va, y_s1_va_cls, dtype_y=torch.long, shuffle=False)

log.info("%s\n  ESTÁGIO 1 — Treinando LSTMClassifier\n%s", "="*60, "="*60)
model1     = LSTMClassifier()
criterion1 = nn.CrossEntropyLoss()
ckpt1      = MODELS_DIR / "lstm_classifier.pt"

model1 = train_model(model1, loader_s1_tr, loader_s1_va,
                     criterion1, ckpt1, stage_name="stage1_classifier")

_  = evaluate_classifier(model1, X_s1_tr, y_s1_tr_raw, "Treino")
_  = evaluate_classifier(model1, X_s1_va, y_s1_va_raw, "Val")
preds_class_test = evaluate_classifier(model1, X_s1_te, y_s1_te_raw, "Teste")


# =============================================================================
# SEÇÃO 11 — Estágio 2: Regressor de Degradação (LSTM)  — Teacher Forcing
# =============================================================================
log.info("%s\n  ESTÁGIO 2 — Preparando sequências (teacher forcing)\n%s",
         "="*60, "="*60)

# Usa pista_cn real durante treino/val (teacher forcing)
X_s2_tr, y_s2_tr_n, y_s2_tr_raw = build_lstm_sequences_s2(
    df_train, X_train_n, p_train_n, scaler_y, train_ids)
X_s2_va, y_s2_va_n, y_s2_va_raw = build_lstm_sequences_s2(
    df_val,   X_val_n,   p_val_n,   scaler_y, val_ids)
X_s2_te, y_s2_te_n, y_s2_te_raw = build_lstm_sequences_s2(
    df_test,  X_test_n,  p_test_n,  scaler_y, test_ids)

log.info("Stage 2 — Treino: %s | Val: %s | Teste: %s",
         X_s2_tr.shape, X_s2_va.shape, X_s2_te.shape)

loader_s2_tr = make_loader(X_s2_tr, y_s2_tr_n)
loader_s2_va = make_loader(X_s2_va, y_s2_va_n, shuffle=False)

log.info("Treinando LSTMRegressor...")
model2     = LSTMRegressor()
criterion2 = nn.MSELoss()
ckpt2      = MODELS_DIR / "lstm_regressor.pt"

model2 = train_model(model2, loader_s2_tr, loader_s2_va,
                     criterion2, ckpt2, stage_name="stage2_regressor")

_ = evaluate_regressor(model2, X_s2_tr, y_s2_tr_raw, scaler_y, "Treino pista real")
_ = evaluate_regressor(model2, X_s2_va, y_s2_va_raw, scaler_y, "Val    pista real")
_ = evaluate_regressor(model2, X_s2_te, y_s2_te_raw, scaler_y, "Teste  pista real")


# =============================================================================
# SEÇÃO 12 — Avaliação cascata: Estágio 1 → Estágio 2 (pista predita)
# =============================================================================
log.info("%s\n  AVALIAÇÃO CASCATA — Estágio 1 → Estágio 2 (pista predita)\n%s",
         "="*60, "="*60)

# Obter pista_cn predita para cada sequência de teste
# preds_class_test já contém 1-4 para cada sequência
preds_pista_norm_te = scaler_p.transform(
    preds_class_test.reshape(-1, 1).astype(float)
).ravel().astype(np.float32)

# Reconstruir X_test_n linha a linha expandindo pista predita por simulação
# Mapear sequências de volta para janelas originais para construir X_s2 cascata
# Abordagem: para cada simulação de teste, usar a pista predita (moda das
# sequências dessa sim) como entrada do Estágio 2
def majority_vote_per_sim(df_split, sim_ids_split, seq_preds, seq_len):
    """Retorna dict {sim_id: pista_predita} usando voto majoritário."""
    result = {}
    seq_idx = 0
    for sid in sorted(sim_ids_split):
        n_windows = (df_split[df_split.sim_id == sid].shape[0] - seq_len + 1)
        n_windows = max(n_windows, 0)
        seqs_sim  = seq_preds[seq_idx: seq_idx + n_windows]
        if len(seqs_sim) > 0:
            result[sid] = int(np.bincount(seqs_sim - 1).argmax()) + 1
        seq_idx += n_windows
    return result

pista_pred_per_sim = majority_vote_per_sim(
    df_test, test_ids, preds_class_test, SEQ_LEN)

# Construir p_test_cascade: para cada linha de df_test, usar a pista predita
p_test_cascade_raw = np.array(
    [pista_pred_per_sim.get(int(sid), 1)
     for sid in df_test["sim_id"].values], dtype=float)
p_test_cascade_n = scaler_p.transform(
    p_test_cascade_raw.reshape(-1, 1)).ravel().astype(np.float32)

X_s2_te_cas, y_s2_te_cas_n, y_s2_te_cas_raw = build_lstm_sequences_s2(
    df_test, X_test_n, p_test_cascade_n, scaler_y, test_ids)

y_pred_cascade = evaluate_regressor(
    model2, X_s2_te_cas, y_s2_te_cas_raw, scaler_y,
    "Teste  pista predita cascata")

delta_rmse = (
    np.sqrt(mean_squared_error(y_s2_te_cas_raw, y_pred_cascade)) -
    np.sqrt(mean_squared_error(y_s2_te_raw,
                               evaluate_regressor(model2, X_s2_te, y_s2_te_raw,
                                                  scaler_y, "Teste pista real ref")))
)
log.info("ΔRMSE (cascata vs. pista real) = %+.4f %% — impacto do Estágio 1",
         delta_rmse)

if MLFLOW_AVAILABLE:
    mlflow.log_metric("delta_rmse_cascade_vs_true", delta_rmse)


# =============================================================================
# SEÇÃO 13 — Salvamento de artefatos
# =============================================================================
log.info("%s\n  Salvando artefatos em Python/models/\n%s", "="*60, "="*60)

joblib.dump(scaler_X, MODELS_DIR / "scaler_X_lstm.pkl")
joblib.dump(scaler_p, MODELS_DIR / "scaler_pista_lstm.pkl")
joblib.dump(scaler_y, MODELS_DIR / "scaler_y_lstm.pkl")

split_info = {
    "train_sim_ids":   sorted(train_ids),
    "val_sim_ids":     sorted(val_ids),
    "test_sim_ids":    sorted(test_ids),
    "split_criterion": "deg_pct: treino={70,80,90,100}, val=60, teste=50",
    "seq_len":         SEQ_LEN,
    "generated_at":    str(datetime.now()),
}
with open(MODELS_DIR / "split_indices_lstm.json", "w") as f:
    json.dump(split_info, f, indent=2)

if MLFLOW_AVAILABLE:
    mlflow.log_artifact(str(MODELS_DIR / "split_indices_lstm.json"))
    mlflow.log_artifact(str(_LOG_FILE))
    mlflow.end_run()

salvos = [p.name for p in sorted(MODELS_DIR.iterdir())]
log.info("Salvos:\n    %s", "\n    ".join(salvos))

log.info(
    "\n=== PIPELINE CONCLUÍDA ===\n"
    "  Modelos em  : %s\n"
    "  Stage 1     : %s\n"
    "  Stage 2     : %s\n"
    "  Scalers     : scaler_X_lstm.pkl | scaler_pista_lstm.pkl | scaler_y_lstm.pkl\n"
    "  Split       : split_indices_lstm.json\n"
    "  Log         : %s",
    MODELS_DIR, ckpt1.name, ckpt2.name, _LOG_FILE,
)
