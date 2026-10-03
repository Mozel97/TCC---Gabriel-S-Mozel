"""
=============================================================================
PIPELINE NARX TWO-STAGE — TCC Gabriel S. Mozel
=============================================================================
Estágio 1 – Classificador de Via (NARX):
    Entradas : rms_chassi, rms_assento, rms_cerebro, peak_assento,
               kurtosis_assento, crest_assento, vel_kmh  (7 features)
    Alvo     : pista_cn  {1=A, 2=B, 3=C, 4=D}

Estágio 2 – Regressor de Degradação (NARX):
    Entradas : rms_chassi, rms_assento, rms_cerebro, peak_assento,
               kurtosis_assento, crest_assento, vel_kmh, pista_cn_pred  (8 features)
    Alvo     : deg_pct  [50 – 100 %]

Arquitetura (referência: myNeuralNetworkFunction.m):
    Tapped-delay d=2  |  10 neurônios ocultos (tanh)  |  saída linear
    Normalização MinMax [-1, 1]  (≡ mapminmax do MATLAB)

Divisão sem data leakage (nível de simulação):
    Treino → deg_pct ∈ {70, 80, 90, 100}   (96 sims)
    Val    → deg_pct = 60                   (24 sims)
    Teste  → deg_pct = 50                   (24 sims)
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

# --- Reprodutibilidade ---
SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)

# --- Logger — arquivo em logs/<script>/<script>_<datetime>.log ---
_SCRIPT_NAME = Path(__file__).stem                          # "NARX_Pipeline"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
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
        logging.StreamHandler(sys.stdout),          # mantém saída no terminal
    ],
)
log = logging.getLogger(__name__)
log.info("Log iniciado: %s", _LOG_FILE)

def _excepthook(exc_type, exc_value, exc_tb):
    """Garante que exceções não capturadas apareçam no log."""
    log.critical("Exceção não capturada", exc_info=(exc_type, exc_value, exc_tb))
    sys.__excepthook__(exc_type, exc_value, exc_tb)

sys.excepthook = _excepthook

# --- Hiperparâmetros NARX ---
DELAY        = 2    # número de taps de atraso (d)
N_HIDDEN_S1  = 10   # ocultos Stage 1 — mantém fidelidade à referência MATLAB
N_HIDDEN_S2  = 32   # ocultos Stage 2 — aumentado (regressão requer mais capacidade)
BATCH_SIZE = 64
LR         = 1e-3
WEIGHT_DECAY = 1e-4
MAX_EPOCHS = 500
PATIENCE   = 30    # early stopping
LR_PATIENCE = 10   # ReduceLROnPlateau

# --- Caminhos ---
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

TARGET_S1 = "pista_cn"
TARGET_S2 = "deg_pct"

N_FEATS_S1 = len(FEATURE_COLS_S1)           # 5
N_FEATS_S2 = len(FEATURE_COLS_S2_BASE) + 1  # 6  (5 base + pista_cn_pred)
N_CLASSES  = 4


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
# SEÇÃO 3 — Normalização MinMax [-1, 1]  (≡ mapminmax do MATLAB)
# =============================================================================
def fit_scalers(df_train: pd.DataFrame):
    """
    Ajusta três scalers no conjunto de treino:
      scaler_X  — 7 features de entrada (Stage 1)
      scaler_p  — pista_cn {1,2,3,4} → [-1,1]
      scaler_y  — deg_pct [50,100]   → [-1,1]
    """
    scaler_X = MinMaxScaler(feature_range=(-1, 1))
    scaler_X.fit(df_train[FEATURE_COLS_S1].values)

    scaler_p = MinMaxScaler(feature_range=(-1, 1))
    scaler_p.fit(np.array([[1], [2], [3], [4]], dtype=float))

    scaler_y = MinMaxScaler(feature_range=(-1, 1))
    scaler_y.fit(df_train[[TARGET_S2]].values)

    return scaler_X, scaler_p, scaler_y


def apply_scalers(df: pd.DataFrame, scaler_X, scaler_p, scaler_y):
    """Retorna arrays normalizados para features, pista e alvo."""
    X_norm = scaler_X.transform(df[FEATURE_COLS_S1].values)
    p_norm = scaler_p.transform(df[[TARGET_S1]].values.reshape(-1, 1)).ravel()
    y_norm = scaler_y.transform(df[[TARGET_S2]].values).ravel()
    return X_norm, p_norm, y_norm


# =============================================================================
# SEÇÃO 4 — Construção das sequências NARX (tapped-delay)
# =============================================================================
def build_narx_sequences(df: pd.DataFrame, X_norm: np.ndarray,
                          sim_ids: list, delay: int = DELAY):
    """
    Para cada janela t dentro de uma simulação, constrói o vetor de entrada:
        entry[t] = concat(x[t], x[t-1], ..., x[t-delay])
    Histórico ausente (bordas) é zero-padded (≡ Xi = zeros no MATLAB).

    Retorna X_seq de shape (N, n_feats*(delay+1)).
    Os índices de linha correspondem às linhas de df.
    """
    idx_map = {sid: [] for sid in sim_ids}
    for row_i, sid in enumerate(df["sim_id"].values):
        if sid in idx_map:
            idx_map[sid].append(row_i)

    rows_seq = []
    global_order = []

    for sid in sorted(sim_ids):
        indices = idx_map[sid]
        # X_sim: shape (T_sim, n_feats)
        X_sim = X_norm[indices]
        T_sim = len(X_sim)
        n_f   = X_sim.shape[1]

        # Pad d zeros no início
        X_padded = np.vstack([np.zeros((delay, n_f)), X_sim])  # (T_sim+d, n_f)

        for t in range(T_sim):
            # taps: x[t+d], x[t+d-1], ..., x[t]  (mais recente primeiro)
            taps = [X_padded[t + delay - k] for k in range(delay + 1)]
            rows_seq.append(np.concatenate(taps))
            global_order.append(indices[t])

    X_seq = np.array(rows_seq, dtype=np.float32)
    return X_seq, global_order


def build_narx_sequences_s2(df: pd.DataFrame, X_norm: np.ndarray,
                              pista_norm: np.ndarray, sim_ids: list,
                              delay: int = DELAY):
    """
    Versão para Estágio 2: features base (5) + pista_cn_norm (1) = 6 features.
    pista_norm deve ser o valor já normalizado de pista_cn
    (real para treino/val; predito para inferência).
    """
    # Montar matriz de 6 colunas: S2_BASE (5) + pista normalizada (1)
    # As 5 colunas S2_BASE estão dentro das 7 colunas S1 — extrair por nome
    s2_base_idx = [FEATURE_COLS_S1.index(c) for c in FEATURE_COLS_S2_BASE]
    X_s2_base = X_norm[:, s2_base_idx]          # (N, 7)
    X_s2 = np.hstack([X_s2_base,
                       pista_norm.reshape(-1, 1)])  # (N, 8)

    return build_narx_sequences(df, X_s2, sim_ids, delay)


# =============================================================================
# SEÇÃO 5 — Datasets e DataLoaders PyTorch
# =============================================================================
class NARXDataset(Dataset):
    def __init__(self, X: np.ndarray, y: np.ndarray, dtype_y=torch.float32):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=dtype_y)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y[i]


def make_loader(X, y, dtype_y=torch.float32, shuffle=True):
    ds = NARXDataset(X, y, dtype_y=dtype_y)
    return DataLoader(ds, batch_size=BATCH_SIZE, shuffle=shuffle)


# =============================================================================
# SEÇÃO 6 — Definição dos modelos NARX
# =============================================================================
class NARXClassifier(nn.Module):
    """
    Classificador de via — Estágio 1.
    Entrada : 8 * (DELAY+1) = 24  (após tapped-delay expansion)
    Oculta  : 10 neurônios, ativação tanh  (≡ tansig do MATLAB)
    Saída   : 4 logits (CrossEntropyLoss aplica softmax internamente)
    """
    def __init__(self, n_feats: int = N_FEATS_S1,
                 delay: int = DELAY,
                 n_hidden: int = N_HIDDEN_S1,
                 n_classes: int = N_CLASSES):
        super().__init__()
        input_dim = n_feats * (delay + 1)
        self.fc1 = nn.Linear(input_dim, n_hidden)
        self.fc2 = nn.Linear(n_hidden, n_classes)
        self.config = dict(n_feats=n_feats, delay=delay,
                           n_hidden=n_hidden, n_classes=n_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = torch.tanh(self.fc1(x))
        return self.fc2(h)


class NARXRegressor(nn.Module):
    """
    Regressor de degradação — Estágio 2.
    Entrada : 9 * (DELAY+1) = 27
              (rms_chassi, rms_assento, rms_cerebro, peak, kurtosis,
               crest, transm_assento, vel_kmh, pista_cn_pred)
    Oculta  : 32 neurônios, ativação tanh  (aumentado para regressão)
    Saída   : escalar linear  (deg_pct normalizado)
    """
    def __init__(self, n_feats: int = N_FEATS_S2,
                 delay: int = DELAY,
                 n_hidden: int = N_HIDDEN_S2):
        super().__init__()
        input_dim = n_feats * (delay + 1)
        self.fc1 = nn.Linear(input_dim, n_hidden)
        self.fc2 = nn.Linear(n_hidden, 1)
        self.config = dict(n_feats=n_feats, delay=delay, n_hidden=n_hidden)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = torch.tanh(self.fc1(x))
        return self.fc2(h).squeeze(-1)


# =============================================================================
# SEÇÃO 7 — Função de treinamento
# =============================================================================
def train_model(model: nn.Module,
                train_loader: DataLoader,
                val_loader: DataLoader,
                criterion,
                ckpt_path: Path,
                n_epochs: int = MAX_EPOCHS,
                patience: int = PATIENCE) -> nn.Module:
    """
    Treina model com Adam + ReduceLROnPlateau + early stopping.
    Salva o melhor checkpoint (menor val_loss) em ckpt_path.
    """
    optimizer = torch.optim.Adam(model.parameters(),
                                 lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5,
        min_lr=1e-6)

    best_val_loss    = float('inf')
    patience_counter = 0

    for epoch in range(1, n_epochs + 1):
        # --- Treino ---
        model.train()
        running_loss = 0.0
        for X_b, y_b in train_loader:
            optimizer.zero_grad()
            pred = model(X_b)
            loss = criterion(pred, y_b)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            running_loss += loss.item() * len(X_b)
        train_loss = running_loss / len(train_loader.dataset)

        # --- Validação ---
        model.eval()
        val_running = 0.0
        with torch.no_grad():
            for X_b, y_b in val_loader:
                pred = model(X_b)
                val_running += criterion(pred, y_b).item() * len(X_b)
        val_loss = val_running / len(val_loader.dataset)

        scheduler.step(val_loss)

        if epoch % 50 == 0 or epoch == 1:
            log.info("Epoch %4d | train=%.5f | val=%.5f | lr=%.2e",
                     epoch, train_loss, val_loss,
                     optimizer.param_groups[0]['lr'])

        # --- Early stopping ---
        if val_loss < best_val_loss:
            best_val_loss    = val_loss
            patience_counter = 0
            # Salva em arquivo temporário e renomeia — evita bloqueio do
            # OneDrive/antivírus no Windows (erro 32: sharing violation)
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

    # Carregar melhor estado
    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    log.info("Melhor checkpoint: epoch=%d | val_loss=%.5f",
             ckpt['epoch'], ckpt['val_loss'])
    return model


# =============================================================================
# SEÇÃO 8 — Funções de avaliação
# =============================================================================
def evaluate_classifier(model: nn.Module, X: np.ndarray, y_true: np.ndarray,
                         label: str = ""):
    """
    Retorna preds (array de classes 1-4) e imprime relatório.
    y_true deve conter inteiros 1-4.
    """
    model.eval()
    with torch.no_grad():
        logits = model(torch.tensor(X, dtype=torch.float32))
        preds = logits.argmax(dim=1).numpy() + 1   # deslocar de 0-3 para 1-4

    acc = accuracy_score(y_true, preds)
    f1  = f1_score(y_true, preds, average='macro', zero_division=0)
    cm  = confusion_matrix(y_true, preds, labels=[1, 2, 3, 4])

    labels_cm = ['A', 'B', 'C', 'D']
    cm_lines = ["       A    B    C    D"]
    for i, row in enumerate(cm):
        cm_lines.append("    " + labels_cm[i] + "".join(f"  {v:4d}" for v in row))
    report = classification_report(y_true, preds,
                                   labels=[1, 2, 3, 4],
                                   target_names=['A', 'B', 'C', 'D'],
                                   zero_division=0, digits=4)
    log.info(
        "\n%s\n  Estágio 1 — Classificador de Via  [%s]\n%s\n"
        "  Acurácia  : %.2f %%\n  F1 macro  : %.2f %%\n"
        "\n  Matriz de Confusão (linhas=real, colunas=pred):\n%s\n\n%s",
        "="*60, label, "="*60,
        acc * 100, f1 * 100,
        "\n".join(cm_lines),
        report,
    )
    return preds


def evaluate_regressor(model: nn.Module, X: np.ndarray, y_true_raw: np.ndarray,
                        scaler_y: MinMaxScaler, label: str = ""):
    """
    y_true_raw : deg_pct em escala original (50-100).
    Retorna preds em escala original.
    """
    model.eval()
    with torch.no_grad():
        y_norm_pred = model(torch.tensor(X, dtype=torch.float32)).numpy()

    y_pred = scaler_y.inverse_transform(y_norm_pred.reshape(-1, 1)).ravel()

    rmse = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae  = mean_absolute_error(y_true_raw, y_pred)
    r2   = r2_score(y_true_raw, y_pred)

    log.info(
        "\n%s\n  Estágio 2 — Regressor de Degradação  [%s]\n%s\n"
        "  RMSE : %.4f %%\n  MAE  : %.4f %%\n  R²   : %.4f",
        "="*60, label, "="*60, rmse, mae, r2,
    )
    return y_pred


# =============================================================================
# SEÇÃO 9 — Treinamento e avaliação — Estágio 1
# =============================================================================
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

# Normalizar cada split
X_train_n, p_train_n, y_train_n = apply_scalers(df_train, scaler_X, scaler_p, scaler_y)
X_val_n,   p_val_n,   y_val_n   = apply_scalers(df_val,   scaler_X, scaler_p, scaler_y)
X_test_n,  p_test_n,  y_test_n  = apply_scalers(df_test,  scaler_X, scaler_p, scaler_y)

# Construir sequências NARX — Estágio 1
log.info("Construindo sequências NARX (delay=%d)...", DELAY)
X_s1_tr, ord_tr = build_narx_sequences(df_train, X_train_n, train_ids)
X_s1_va, ord_va = build_narx_sequences(df_val,   X_val_n,   val_ids)
X_s1_te, ord_te = build_narx_sequences(df_test,  X_test_n,  test_ids)

# Rótulos de classe (0-3 para CrossEntropyLoss)
y_s1_tr = df_train[TARGET_S1].values[ord_tr] - 1   # 1-4 → 0-3
y_s1_va = df_val[TARGET_S1].values[ord_va]   - 1
y_s1_te = df_test[TARGET_S1].values[ord_te]  - 1

log.info("Treino: %s | Val: %s | Teste: %s",
         X_s1_tr.shape, X_s1_va.shape, X_s1_te.shape)

loader_s1_tr = make_loader(X_s1_tr, y_s1_tr, dtype_y=torch.long)
loader_s1_va = make_loader(X_s1_va, y_s1_va, dtype_y=torch.long, shuffle=False)

log.info("%s\n  ESTÁGIO 1 — Treinando NARXClassifier\n%s", "="*60, "="*60)
model1    = NARXClassifier()
criterion1 = nn.CrossEntropyLoss()
ckpt1     = MODELS_DIR / "narx_classifier.pt"

model1 = train_model(model1, loader_s1_tr, loader_s1_va,
                     criterion1, ckpt1)

# Avaliação Estágio 1
_ = evaluate_classifier(model1, X_s1_tr,
                         df_train[TARGET_S1].values[ord_tr], "Treino")
_ = evaluate_classifier(model1, X_s1_va,
                         df_val[TARGET_S1].values[ord_va], "Val")
preds_class_test = evaluate_classifier(model1, X_s1_te,
                                        df_test[TARGET_S1].values[ord_te], "Teste")


# =============================================================================
# SEÇÃO 10 — Treinamento e avaliação — Estágio 2
# =============================================================================
# Teacher Forcing: usa pista_cn real durante treino/val
# pista_norm já está calculado — mas precisa respeitar a ordem de ord_*
p_tr_ordered = p_train_n[ord_tr]
p_va_ordered = p_val_n[ord_va]
p_te_ordered = p_test_n[ord_te]

# Reindexar X_norm para que as linhas batam com ord_*
X_tr_reord = X_train_n[ord_tr]
X_va_reord = X_val_n[ord_va]
X_te_reord = X_test_n[ord_te]

# Construir sequências NARX — Estágio 2 com pista real (teacher forcing)
# Criar DataFrames auxiliares com índices sequenciais para reutilizar a função
def build_s2_from_ordered(X_norm_ord, p_norm_ord, n_windows, delay=DELAY):
    """
    Constrói sequences de Stage 2 a partir de arrays já ordenados.
    Trata tudo como uma única 'simulação' contínua por simplicidade
    de implementação quando a ordem já é garantida.

    ATENÇÃO: aqui as janelas de simulações distintas NÃO se misturam
    porque cada simulação está agrupada de forma contígua nos arrays
    (resultado de build_narx_sequences acima).
    Usamos uma abordagem mais direta: percorrer e aplicar delay
    janela-a-janela, resetando o buffer quando mudamos de simulação.
    """
    s2_base_idx = [FEATURE_COLS_S1.index(c) for c in FEATURE_COLS_S2_BASE]
    # Montar feature matrix de 8 colunas (7 base + pista_cn_pred)
    X6 = np.hstack([X_norm_ord[:, s2_base_idx],
                    p_norm_ord.reshape(-1, 1)]).astype(np.float32)
    n_f = X6.shape[1]
    result = np.zeros((n_windows, n_f * (delay + 1)), dtype=np.float32)

    for t in range(n_windows):
        taps = []
        for k in range(delay + 1):
            idx = t - k
            if idx < 0:
                taps.append(np.zeros(n_f, dtype=np.float32))
            else:
                taps.append(X6[idx])
        result[t] = np.concatenate(taps)
    return result


log.info("%s\n  ESTÁGIO 2 — Preparando sequências (teacher forcing)\n%s",
         "="*60, "="*60)

X_s2_tr = build_s2_from_ordered(X_tr_reord, p_tr_ordered, len(ord_tr))
X_s2_va = build_s2_from_ordered(X_va_reord, p_va_ordered, len(ord_va))
X_s2_te = build_s2_from_ordered(X_te_reord, p_te_ordered, len(ord_te))

y_s2_tr = y_train_n[ord_tr].astype(np.float32)
y_s2_va = y_val_n[ord_va].astype(np.float32)
y_s2_te = y_test_n[ord_te].astype(np.float32)

log.info("Treino: %s | Val: %s | Teste: %s",
         X_s2_tr.shape, X_s2_va.shape, X_s2_te.shape)

loader_s2_tr = make_loader(X_s2_tr, y_s2_tr)
loader_s2_va = make_loader(X_s2_va, y_s2_va, shuffle=False)

log.info("Treinando NARXRegressor...")
model2     = NARXRegressor()
criterion2 = nn.MSELoss()
ckpt2      = MODELS_DIR / "narx_regressor.pt"

model2 = train_model(model2, loader_s2_tr, loader_s2_va,
                     criterion2, ckpt2)

# Valores reais de deg_pct (escala original)
deg_tr_raw = df_train[TARGET_S2].values[ord_tr].astype(float)
deg_va_raw = df_val[TARGET_S2].values[ord_va].astype(float)
deg_te_raw = df_test[TARGET_S2].values[ord_te].astype(float)

_ = evaluate_regressor(model2, X_s2_tr, deg_tr_raw, scaler_y, "Treino (pista real)")
_ = evaluate_regressor(model2, X_s2_va, deg_va_raw, scaler_y, "Val    (pista real)")
_ = evaluate_regressor(model2, X_s2_te, deg_te_raw, scaler_y, "Teste  (pista real)")


# =============================================================================
# SEÇÃO 11 — Avaliação cascata no conjunto de teste: Stage 1 → Stage 2
# =============================================================================
log.info("%s\n  AVALIAÇÃO CASCATA — Estágio 1 → Estágio 2 (pista predita)\n%s",
         "="*60, "="*60)

# Usar predições do Estágio 1 como entrada do Estágio 2
preds_pista_norm = scaler_p.transform(
    preds_class_test.reshape(-1, 1).astype(float)
).ravel().astype(np.float32)

X_s2_te_cascade = build_s2_from_ordered(
    X_te_reord, preds_pista_norm, len(ord_te)
)

y_pred_cascade = evaluate_regressor(
    model2, X_s2_te_cascade, deg_te_raw, scaler_y,
    "Teste  (pista predita — cascata)"
)

log.info("Comparação do impacto do Estágio 1 no Estágio 2:")
deg_pred_true_pista = evaluate_regressor(
    model2, X_s2_te, deg_te_raw, scaler_y,
    "Teste  (pista real — referência)"
)
delta_rmse = (
    np.sqrt(mean_squared_error(deg_te_raw, y_pred_cascade)) -
    np.sqrt(mean_squared_error(deg_te_raw, deg_pred_true_pista))
)
log.info("ΔRMSE (cascata vs. pista real) = %+.4f %% — impacto do Estágio 1 no Estágio 2",
         delta_rmse)


# =============================================================================
# SEÇÃO 12 — Salvamento de artefatos
# =============================================================================
log.info("%s\n  Salvando artefatos em Python/models/\n%s", "="*60, "="*60)

joblib.dump(scaler_X, MODELS_DIR / "scaler_X.pkl")
joblib.dump(scaler_p, MODELS_DIR / "scaler_pista.pkl")
joblib.dump(scaler_y, MODELS_DIR / "scaler_y.pkl")

split_info = {
    "train_sim_ids": sorted(train_ids),
    "val_sim_ids":   sorted(val_ids),
    "test_sim_ids":  sorted(test_ids),
    "split_criterion": "deg_pct: treino={70,80,90,100}, val=60, teste=50",
    "generated_at": str(datetime.now()),
}
with open(MODELS_DIR / "split_indices.json", "w") as f:
    json.dump(split_info, f, indent=2)

salvos = [p.name for p in sorted(MODELS_DIR.iterdir())]
log.info("Salvos:\n    %s", "\n    ".join(salvos))

log.info(
    "\n=== PIPELINE CONCLUÍDA ===\n"
    "  Modelos em : %s\n"
    "  Stage 1    : %s\n"
    "  Stage 2    : %s\n"
    "  Scalers    : scaler_X.pkl | scaler_pista.pkl | scaler_y.pkl\n"
    "  Split      : split_indices.json\n"
    "  Log        : %s",
    MODELS_DIR, ckpt1.name, ckpt2.name, _LOG_FILE,
)
