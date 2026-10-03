"""
=============================================================================
PIPELINE LSTM COM PERDAS AUXILIARES PHYSICS-INFORMED — TCC Gabriel S. Mozel
=============================================================================
Baseado em:
    Ott, L.; Schels, J.; Unterreiner, M.; Edelmann, J.; Plöchl, M. (2025).
    "Physics-informed Auxiliary Losses for Learning Generalisable Diagnostic
    Models for Suspension Dampers." 2025 IEEE Intelligent Vehicles Symposium.
    (Referencias/Redes Neurais artificiais/Base - 2025 Ott ...)

Motivação:
    O Estágio 2 original (LSTM_Pipeline.py / NARX_Pipeline.py) prevê deg_pct
    a partir de features de janela (transm_assento, kurtosis, crest,
    peak_rel_chassi, vel_kmh) + pista_cn concatenada. O sinal de degradação é
    sutil e fica mascarado pela variabilidade de pista/velocidade — R² ≈ 0
    em val/teste nas últimas rodadas (ver diario/2026-04-08_analise_*.md).

    O artigo propõe, para o mesmo tipo de problema (diagnóstico de
    amortecedor a partir de sinais de vibração ruidosos e com poucos dados
    rotulados), substituir a concatenação "hard" de fatores de confusão
    conhecidos por um condicionamento "soft": um encoder produz um embedding
    latente c, e a partir de c treinam-se tarefas auxiliares (perdas
    physics-informed) que forçam c a representar explicitamente esses
    fatores — sem forçar a cabeça principal a depender deles como entrada
    direta. Também usam uma perda de separação de features no espaço latente
    (agrupar embeddings de estados de degradação semelhantes, separar os
    dissimilares) e uma perda de consistência sob augmentation.

Adaptação para este TCC (arquitetura: Encoder LSTM + 3 cabeças):
    Encoder  : LSTM (hidden=32, 2 camadas, dropout=0.2) — mesmo backbone do
               Estágio 1, que já funciona muito bem (99,58 % acurácia).
    Cabeça alvo (f)          : embedding → deg_pct (regressão, MSE).
    Cabeça auxiliar sensível
      atm_pista (~ "road roughness" do artigo) : embedding → pista_cn
                 (classificação, 4 classes) — pista NÃO é mais concatenada
                 como feature de entrada do Estágio 2 (diferente do pipeline
                 original); ela é aprendida apenas como sinal auxiliar,
                 removendo a dependência em cascata do Estágio 1.
      atm_rms   (~ "excitação/rugosidade" do artigo) : embedding →
                 rms_acc_chassi_win normalizado — proxy da energia de
                 excitação da via, não incluído nas 5 features de entrada
                 (que só têm razões adimensionais), então também não é
                 redundante com a entrada.
    Perda de separação (L_FS): agrupa embeddings por proximidade de deg_pct
      normalizado (limiar tr_sim=0.2 — mesmo valor do artigo; coincide bem
      com o espaçamento de 0.4 entre os 6 níveis de degradação no intervalo
      [-1, 1] usado aqui, separando "mesmo nível" de "nível vizinho").
    Perda de consistência (L_CON): reforça predição de deg_pct estável sob
      ruído multiplicativo de ±2 % nas features de entrada (robustez a
      variações de sensor/calibração).

    L_train = L_deg (MSE) + λ_fs·L_FS + λ_pista·L_pista (CE)
              + λ_rms·L_rms (MSE) + λ_con·L_CON (MSE)

    Pesos λ iniciais herdam a ordem de grandeza usada no artigo (0–0.05,
    ver Seção V-B) — não foram re-otimizados via busca de hiperparâmetros
    (fora do escopo desta primeira rodada; ver diário para próximos passos).

Estágio 1 (classificador de via) usa o mesmo backbone LSTM do
LSTM_Pipeline.py original, mas com 6 features em vez de 5 (ver SEÇÃO 0):
a primeira versão deste arquivo replicou o conjunto de 5 features
adimensionais do Estágio 2 e o classificador colapsou para ~25 % de
acurácia (nível de chance). Causa: pista_cn é definida pela AMPLITUDE do
perfil da via (Gn0 = 4^(cn+1)), e nenhuma das 5 razões adimensionais
carrega esse sinal (verificado nos dados: transm_assento tem média ~1.80
idêntica nas 4 classes). rms_acc_chassi_win foi devolvida como feature só
no Estágio 1 (não no Estágio 2) — com ela, volta a 99 % de acurácia. Ver
diário 2026-09-01 para os números completos. Inclui matriz de confusão,
como nas rodadas anteriores.

Dados desta rodada: dataset_ML.csv de UM único seed (Python/dados/
resultados_10/), 144 simulações — "parte da base". O esquema original com 3
seeds concatenados (432 sims) depende de pastas resultados/resultados_15/
resultados_35 que hoje não existem no repo (ver diário de revisão dos logs,
2026-09-01) — a geração completa fica para depois de corrigir
DoE_Simulacoes.py. Um único seed já contém a grade fatorial completa
(4 pistas × 6 graus × 6 vel = 144), suficiente para validar a arquitetura.
=============================================================================
"""

# =============================================================================
# SEÇÃO 0 — Imports e constantes
# =============================================================================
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

# --- Hiperparâmetros LSTM (mesmos do Estágio 1 original — backbone validado) ---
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

# --- Hiperparâmetros das perdas auxiliares physics-informed (Ott et al., 2025) ---
TR_SIM          = 0.2   # limiar de similaridade de deg_pct normalizado (idem artigo)
EPS_FS          = 0.5   # peso relativo d2 dentro de L_FS (idem artigo, eq. 8)
LAMBDA_FS       = 0.05  # peso de L_FS na perda total
LAMBDA_PISTA    = 0.05  # peso de L_pista (aux. classificação de via)
LAMBDA_RMS      = 0.02  # peso de L_rms   (aux. regressão de excitação)
LAMBDA_CON      = 0.05  # peso de L_CON   (consistência sob augmentation)
AUG_NOISE_P     = 0.02  # ruído multiplicativo máximo (2 %) para L_CON

# --- Caminhos — "parte da base": um único seed com a grade fatorial completa ---
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DATA_CSV   = C.DADOS / "resultados_10" / "dataset_ML.csv"
MODELS_DIR = C.MODELOS / "physics_aux"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# --- Colunas ---
# Estágio 1 (classificação de via) precisa de um sinal de AMPLITUDE: a classe
# ISO 8608 é definida pela densidade espectral do perfil (Gn0 = 4^(cn+1)),
# ou seja, pela energia/rms de excitação — não por forma de onda adimensional.
# rms_acc_chassi_win escala ~2x a cada classe (A→D) e é quase perfeitamente
# separável por classe (verificado em dados/resultados_10: médias 0.14 / 0.28
# / 0.57 / 1.13). transm_assento sozinho NÃO discrimina pista (médias ~1.80
# iguais nas 4 classes — é uma razão que cancela exatamente a amplitude de
# entrada). Por isso o Estágio 1 aqui usa 6 features (5 + rms_chassi),
# diferente do LSTM_Pipeline.py original que usa só as 5 adimensionais.
FEATURE_COLS_S1 = [
    "rms_acc_chassi_win",
    "transm_assento",
    "kurtosis_assento",
    "crest_assento",
    "peak_rel_chassi",
    "vel_kmh",
]
# Estágio 2 (regressão de degradação) mantém só razões adimensionais: aqui o
# objetivo é o oposto — isolar o ganho da suspensão (deg_pct) da amplitude de
# excitação (pista/velocidade), que já é tratada como fator de confusão via
# a cabeça auxiliar atm_pista/atm_rms (Seção 6), não como entrada direta.
FEATURE_COLS_S2 = [
    "transm_assento",
    "kurtosis_assento",
    "crest_assento",
    "peak_rel_chassi",
    "vel_kmh",
]

TARGET_S1   = "pista_cn"
TARGET_S2   = "deg_pct"
AUX_RMS_COL = "rms_acc_chassi_win"   # alvo auxiliar do Estágio 2 (não é feature de entrada nele)

N_FEATS_S1 = len(FEATURE_COLS_S1)   # 6
N_FEATS_S2 = len(FEATURE_COLS_S2)   # 5 (sem pista, sem rms_chassi)
N_CLASSES  = 4

# --- Logger — arquivo em logs/<script>/<script>_<datetime>.log (mesmo padrão) ---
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
log.info("Dataset (parte da base, 1 seed): %s", DATA_CSV)


def _excepthook(exc_type, exc_value, exc_tb):
    log.critical("Exceção não capturada", exc_info=(exc_type, exc_value, exc_tb))
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _excepthook


# =============================================================================
# SEÇÃO 1 — Carregamento e split (idêntico ao LSTM_Pipeline.py)
# =============================================================================
def load_dataset(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    return df.sort_values(["sim_id"]).reset_index(drop=True)


def split_by_degradation(df: pd.DataFrame):
    """Split estratificado por (pista_cn × deg_pct), 4 sims treino / 1 val / 1 teste
    por grupo de 6 (uma por velocidade) — todos os graus de degradação em
    todos os splits (interpolação, sem data leakage)."""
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
# SEÇÃO 2 — Normalização MinMax [-1, 1]
# =============================================================================
def fit_scalers(df_train: pd.DataFrame):
    """pista_cn não é escalada nesta arquitetura — é tratada como classe
    (0-3) tanto no alvo do Estágio 1 quanto na cabeça auxiliar atm_pista.
    Estágios 1 e 2 têm conjuntos de features distintos (ver Seção 0), logo
    scalers de entrada separados: scaler_X1 (6 cols) e scaler_X2 (5 cols)."""
    scaler_X1 = MinMaxScaler(feature_range=(-1, 1))
    scaler_X1.fit(df_train[FEATURE_COLS_S1].values)

    scaler_X2 = MinMaxScaler(feature_range=(-1, 1))
    scaler_X2.fit(df_train[FEATURE_COLS_S2].values)

    scaler_y = MinMaxScaler(feature_range=(-1, 1))
    scaler_y.fit(df_train[[TARGET_S2]].values)

    scaler_rms = MinMaxScaler(feature_range=(-1, 1))
    scaler_rms.fit(df_train[[AUX_RMS_COL]].values)

    return scaler_X1, scaler_X2, scaler_y, scaler_rms


def apply_scalers(df: pd.DataFrame, scaler_X1, scaler_X2, scaler_rms):
    X1_norm  = scaler_X1.transform(df[FEATURE_COLS_S1].values)
    X2_norm  = scaler_X2.transform(df[FEATURE_COLS_S2].values)
    rms_norm = scaler_rms.transform(df[[AUX_RMS_COL]].values).ravel()
    return X1_norm, X2_norm, rms_norm


# =============================================================================
# SEÇÃO 3 — Sequências LSTM
# =============================================================================
def build_sequences_s1(df: pd.DataFrame, X_feat: np.ndarray,
                        sim_ids: list, seq_len: int = SEQ_LEN):
    """Estágio 1 — idêntico ao LSTM_Pipeline.py original."""
    idx_map: dict[int, list[int]] = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    X_list, y_cls_list, y_cls_raw_list = [], [], []

    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        if len(indices) < seq_len:
            log.warning("sim_id=%d tem apenas %d janelas (< SEQ_LEN=%d) — ignorada",
                        sid, len(indices), seq_len)
            continue
        X_sim     = X_feat[indices]
        pista_raw = int(df[TARGET_S1].values[indices[0]])
        pista_cls = pista_raw - 1
        for t in range(len(indices) - seq_len + 1):
            X_list.append(X_sim[t: t + seq_len])
            y_cls_list.append(pista_cls)
            y_cls_raw_list.append(pista_raw)

    X_seq = np.array(X_list, dtype=np.float32)
    return (X_seq,
            np.array(y_cls_list, dtype=np.int64),
            np.array(y_cls_raw_list, dtype=np.int64))


def build_sequences_s2(df: pd.DataFrame, X_feat: np.ndarray,
                        deg_raw_col: np.ndarray, rms_norm_col: np.ndarray,
                        sim_ids: list, seq_len: int = SEQ_LEN):
    """
    Estágio 2 — sequências de features base (SEM pista concatenada).
    Também retorna, alinhados a cada sequência:
      y_pista_cls : classe de via (0-3)      — alvo da cabeça auxiliar atm_pista
      y_deg_raw   : deg_pct (50-100)          — alvo da cabeça principal
      y_rms_norm  : rms_acc_chassi_win normalizado no ÚLTIMO timestep da
                    sequência — alvo da cabeça auxiliar atm_rms (varia
                    janela-a-janela, diferente de pista/deg que são
                    constantes por simulação).
    """
    idx_map: dict[int, list[int]] = {}
    for row_i, sid in enumerate(df["sim_id"].values):
        idx_map.setdefault(int(sid), []).append(row_i)

    X_list = []
    y_pista_cls_list, y_deg_raw_list, y_rms_norm_list = [], [], []

    for sid in sorted(sim_ids):
        indices = idx_map.get(sid, [])
        if len(indices) < seq_len:
            continue
        X_sim      = X_feat[indices]
        pista_cls  = int(df[TARGET_S1].values[indices[0]]) - 1
        deg_raw    = float(deg_raw_col[indices[0]])
        rms_sim    = rms_norm_col[indices]

        for t in range(len(indices) - seq_len + 1):
            X_list.append(X_sim[t: t + seq_len])
            y_pista_cls_list.append(pista_cls)
            y_deg_raw_list.append(deg_raw)
            y_rms_norm_list.append(rms_sim[t + seq_len - 1])   # último timestep

    X_seq = np.array(X_list, dtype=np.float32)
    return (X_seq,
            np.array(y_pista_cls_list, dtype=np.int64),
            np.array(y_deg_raw_list, dtype=np.float32),
            np.array(y_rms_norm_list, dtype=np.float32))


# =============================================================================
# SEÇÃO 4 — Datasets e DataLoaders
# =============================================================================
class SeqDatasetS1(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y[i]


class SeqDatasetS2(Dataset):
    """Retorna (X, y_deg_norm, y_pista_cls, y_rms_norm)."""
    def __init__(self, X, y_deg_norm, y_pista_cls, y_rms_norm):
        self.X      = torch.tensor(X, dtype=torch.float32)
        self.y_deg  = torch.tensor(y_deg_norm, dtype=torch.float32)
        self.y_pis  = torch.tensor(y_pista_cls, dtype=torch.long)
        self.y_rms  = torch.tensor(y_rms_norm, dtype=torch.float32)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y_deg[i], self.y_pis[i], self.y_rms[i]


def make_loader_s1(X, y, shuffle=True):
    return DataLoader(SeqDatasetS1(X, y), batch_size=BATCH_SIZE, shuffle=shuffle)


def make_loader_s2(X, y_deg, y_pis, y_rms, shuffle=True):
    ds = SeqDatasetS2(X, y_deg, y_pis, y_rms)
    return DataLoader(ds, batch_size=BATCH_SIZE, shuffle=shuffle)


# =============================================================================
# SEÇÃO 5 — Modelos
# =============================================================================
class LSTMClassifier(nn.Module):
    """Estágio 1 — idêntico ao LSTM_Pipeline.py original (já validado)."""
    def __init__(self, n_feats=N_FEATS_S1, hidden_size=HIDDEN_SIZE,
                 num_layers=NUM_LAYERS, dropout=DROPOUT, n_classes=N_CLASSES):
        super().__init__()
        self.lstm = nn.LSTM(input_size=n_feats, hidden_size=hidden_size,
                            num_layers=num_layers, batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc = nn.Linear(hidden_size, n_classes)
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout,
                           n_classes=n_classes, seq_len=SEQ_LEN)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])


class PhysicsAuxRegressor(nn.Module):
    """
    Estágio 2 — Encoder LSTM compartilhado + 3 cabeças (Fig. 3 do artigo):
      encoder(x) -> c (embedding, dim=hidden_size)
      head_deg(c)   -> deg_pct normalizado           [cabeça alvo   f]
      head_pista(c) -> logits pista_cn (4 classes)    [cabeça aux.   atm_pista]
      head_rms(c)   -> rms_acc_chassi_win normalizado [cabeça aux.   atm_rms]
    Apenas head_deg é usada em inferência de produção; as cabeças auxiliares
    existem só para moldar o embedding durante o treino (perdas L_pista,
    L_rms) e são descartáveis depois — não exigem sensores extras.
    """
    def __init__(self, n_feats=N_FEATS_S2, hidden_size=HIDDEN_SIZE,
                 num_layers=NUM_LAYERS, dropout=DROPOUT, n_classes=N_CLASSES):
        super().__init__()
        self.lstm = nn.LSTM(input_size=n_feats, hidden_size=hidden_size,
                            num_layers=num_layers, batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.head_deg = nn.Linear(hidden_size, 1)
        self.head_pista = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(),
            nn.Dropout(0.2), nn.Linear(hidden_size // 2, n_classes),
        )
        self.head_rms = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(),
            nn.Dropout(0.2), nn.Linear(hidden_size // 2, 1),
        )
        self.config = dict(n_feats=n_feats, hidden_size=hidden_size,
                           num_layers=num_layers, dropout=dropout,
                           n_classes=n_classes, seq_len=SEQ_LEN)

    def encode(self, x):
        out, _ = self.lstm(x)
        return out[:, -1, :]   # embedding c

    def forward(self, x):
        c = self.encode(x)
        y_deg   = self.head_deg(c).squeeze(-1)
        y_pista = self.head_pista(c)
        y_rms   = self.head_rms(c).squeeze(-1)
        return c, y_deg, y_pista, y_rms


# =============================================================================
# SEÇÃO 6 — Perdas physics-informed (Ott et al., 2025 — eq. 6-10)
# =============================================================================
def feature_separation_loss(c: torch.Tensor, y_deg_norm: torch.Tensor,
                             tr_sim: float = TR_SIM, eps: float = EPS_FS):
    """
    L_FS (eq. 7-8 do artigo). Dentro do batch, agrupa embeddings por
    proximidade de deg_pct normalizado: pares com |Δdeg| < tr_sim são
    "mesmo nível" (empurra similaridade de cosseno -> 1); pares com
    |Δdeg| >= tr_sim são "níveis diferentes" (empurra similaridade -> 0).
        L_FS = (1 - d1) + eps * |d2|
    onde d1 = similaridade média intra-grupo, d2 = similaridade média
    inter-grupo. Guards contra grupos vazios (batch degenerado).
    """
    c_norm = c / (c.norm(dim=1, keepdim=True) + 1e-12)
    sim_matrix = c_norm @ c_norm.T                      # (Nb, Nb) cosseno

    diff = (y_deg_norm.unsqueeze(0) - y_deg_norm.unsqueeze(1)).abs()  # (Nb, Nb)
    n = c.shape[0]
    eye = torch.eye(n, dtype=torch.bool, device=c.device)

    mask_same = (diff < tr_sim) & ~eye
    mask_diff = diff >= tr_sim

    d1 = sim_matrix[mask_same].mean() if mask_same.any() else torch.tensor(1.0, device=c.device)
    d2 = sim_matrix[mask_diff].mean() if mask_diff.any() else torch.tensor(0.0, device=c.device)

    return (1.0 - d1) + eps * d2.abs()


def augment_multiplicative(x: torch.Tensor, p: float = AUG_NOISE_P) -> torch.Tensor:
    """
    Ruído multiplicativo por feature (eq. 11 do artigo, simplificado): cada
    amostra recebe um fator de escala Uniform(1-p, 1+p) por canal de
    feature, aplicado a todos os timesteps da sequência — preserva o
    padrão temporal, simula incerteza de ganho/calibração do sensor.
    """
    batch, _, n_feats = x.shape
    scale = 1.0 + (torch.rand(batch, 1, n_feats, device=x.device) * 2 - 1) * p
    return x * scale


# =============================================================================
# SEÇÃO 7 — Treinamento — Estágio 1 (idêntico ao original)
# =============================================================================
def train_stage1(model, train_loader, val_loader, ckpt_path,
                  n_epochs=MAX_EPOCHS, patience=PATIENCE):
    optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5, min_lr=1e-6)
    criterion = nn.CrossEntropyLoss()

    best_val_loss, patience_counter = float('inf'), 0

    for epoch in range(1, n_epochs + 1):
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

        model.eval()
        val_run = 0.0
        with torch.no_grad():
            for X_b, y_b in val_loader:
                val_run += criterion(model(X_b), y_b).item() * len(X_b)
        val_loss = val_run / len(val_loader.dataset)
        scheduler.step(val_loss)

        if epoch % 50 == 0 or epoch == 1:
            log.info("[S1] Epoch %4d | train=%.5f | val=%.5f | lr=%.2e",
                     epoch, train_loss, val_loss, optimizer.param_groups[0]['lr'])

        if val_loss < best_val_loss:
            best_val_loss, patience_counter = val_loss, 0
            tmp = ckpt_path.with_suffix(".tmp")
            torch.save({'model_state_dict': model.state_dict(), 'config': model.config,
                       'epoch': epoch, 'val_loss': val_loss,
                       'train_date': str(datetime.now())}, str(tmp))
            tmp.replace(ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                log.info("[S1] Early stop na epoch %d (melhor val=%.5f)", epoch, best_val_loss)
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    log.info("[S1] Melhor checkpoint: epoch=%d | val_loss=%.5f", ckpt['epoch'], ckpt['val_loss'])
    return model


# =============================================================================
# SEÇÃO 8 — Treinamento — Estágio 2 (perdas physics-informed combinadas)
# =============================================================================
def train_stage2(model, train_loader, val_loader, ckpt_path,
                  n_epochs=MAX_EPOCHS, patience=PATIENCE):
    optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=LR_PATIENCE, factor=0.5, min_lr=1e-6)
    mse = nn.MSELoss()
    ce  = nn.CrossEntropyLoss()

    best_val_loss, patience_counter = float('inf'), 0

    for epoch in range(1, n_epochs + 1):
        model.train()
        running = dict(total=0.0, deg=0.0, fs=0.0, pista=0.0, rms=0.0, con=0.0)
        n_seen = 0
        for X_b, y_deg_b, y_pis_b, y_rms_b in train_loader:
            optimizer.zero_grad()

            c, pred_deg, pred_pista, pred_rms = model(X_b)
            loss_deg   = mse(pred_deg, y_deg_b)
            loss_fs    = feature_separation_loss(c, y_deg_b)
            loss_pista = ce(pred_pista, y_pis_b)
            loss_rms   = mse(pred_rms, y_rms_b)

            X_aug = augment_multiplicative(X_b)
            _, pred_deg_aug, _, _ = model(X_aug)
            loss_con = mse(pred_deg_aug, y_deg_b)

            loss = (loss_deg + LAMBDA_FS * loss_fs + LAMBDA_PISTA * loss_pista
                   + LAMBDA_RMS * loss_rms + LAMBDA_CON * loss_con)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()

            bs = len(X_b)
            running['total'] += loss.item() * bs
            running['deg']   += loss_deg.item() * bs
            running['fs']    += loss_fs.item() * bs
            running['pista'] += loss_pista.item() * bs
            running['rms']   += loss_rms.item() * bs
            running['con']   += loss_con.item() * bs
            n_seen += bs

        train_loss = running['total'] / n_seen

        model.eval()
        val_run, val_deg_run, n_val = 0.0, 0.0, 0
        with torch.no_grad():
            for X_b, y_deg_b, y_pis_b, y_rms_b in val_loader:
                c, pred_deg, pred_pista, pred_rms = model(X_b)
                loss_deg   = mse(pred_deg, y_deg_b)
                loss_fs    = feature_separation_loss(c, y_deg_b)
                loss_pista = ce(pred_pista, y_pis_b)
                loss_rms   = mse(pred_rms, y_rms_b)
                loss = (loss_deg + LAMBDA_FS * loss_fs + LAMBDA_PISTA * loss_pista
                       + LAMBDA_RMS * loss_rms)   # sem L_CON na validação (sem augmentation)
                bs = len(X_b)
                val_run     += loss.item() * bs
                val_deg_run += loss_deg.item() * bs
                n_val += bs
        val_loss     = val_run / n_val
        val_loss_deg = val_deg_run / n_val   # usado para early stop (métrica-alvo pura)
        scheduler.step(val_loss_deg)

        if epoch % 50 == 0 or epoch == 1:
            log.info(
                "[S2] Epoch %4d | train=%.5f (deg=%.5f fs=%.5f pista=%.5f rms=%.5f con=%.5f) "
                "| val=%.5f (val_deg=%.5f) | lr=%.2e",
                epoch, train_loss, running['deg']/n_seen, running['fs']/n_seen,
                running['pista']/n_seen, running['rms']/n_seen, running['con']/n_seen,
                val_loss, val_loss_deg, optimizer.param_groups[0]['lr'],
            )

        if val_loss_deg < best_val_loss:
            best_val_loss, patience_counter = val_loss_deg, 0
            tmp = ckpt_path.with_suffix(".tmp")
            torch.save({'model_state_dict': model.state_dict(), 'config': model.config,
                       'epoch': epoch, 'val_loss': val_loss_deg,
                       'train_date': str(datetime.now())}, str(tmp))
            tmp.replace(ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                log.info("[S2] Early stop na epoch %d (melhor val_deg=%.5f)", epoch, best_val_loss)
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    log.info("[S2] Melhor checkpoint: epoch=%d | val_deg_loss=%.5f", ckpt['epoch'], ckpt['val_loss'])
    return model


# =============================================================================
# SEÇÃO 9 — Avaliação
# =============================================================================
def evaluate_classifier(model, X, y_true, label=""):
    model.eval()
    with torch.no_grad():
        preds = model(torch.tensor(X, dtype=torch.float32)).argmax(dim=1).numpy() + 1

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
        "="*60, label, "="*60, acc*100, f1*100, "\n".join(cm_lines),
        classification_report(y_true, preds, labels=[1, 2, 3, 4],
                              target_names=["A", "B", "C", "D"],
                              zero_division=0, digits=4),
    )
    return preds


def evaluate_regressor(model, X, y_true_raw, scaler_y, label=""):
    model.eval()
    with torch.no_grad():
        _, y_norm, _, _ = model(torch.tensor(X, dtype=torch.float32))
        y_norm = y_norm.numpy()

    y_pred = scaler_y.inverse_transform(y_norm.reshape(-1, 1)).ravel()
    rmse = np.sqrt(mean_squared_error(y_true_raw, y_pred))
    mae  = mean_absolute_error(y_true_raw, y_pred)
    r2   = r2_score(y_true_raw, y_pred)

    log.info(
        "\n%s\n  Estágio 2 — Regressor de Degradação (Physics-Aux)  [%s]\n%s\n"
        "  RMSE : %.4f %%\n  MAE  : %.4f %%\n  R²   : %.4f",
        "="*60, label, "="*60, rmse, mae, r2,
    )
    return y_pred


def evaluate_aux_pista_head(model, X, y_true_raw, label=""):
    """Diagnóstico: quão bem a cabeça auxiliar atm_pista (embutida no
    Estágio 2, sem depender do Estágio 1) recupera a classe de via."""
    model.eval()
    with torch.no_grad():
        _, _, pista_logits, _ = model(torch.tensor(X, dtype=torch.float32))
        preds = pista_logits.argmax(dim=1).numpy() + 1
    acc = accuracy_score(y_true_raw, preds)
    log.info("[S2 aux] Acurácia da cabeça atm_pista (embedding do Estágio 2) [%s]: %.2f %%",
             label, acc*100)
    return acc


# =============================================================================
# SEÇÃO 10 — Execução
# =============================================================================
log.info("%s\n  Carregando dataset...\n%s", "="*60, "="*60)
df = load_dataset(DATA_CSV)
log.info("%d janelas | %d simulações (1 seed — parte da base)", len(df), df.sim_id.nunique())

train_ids, val_ids, test_ids = split_by_degradation(df)
log.info("Treino: %d sims | Val: %d sims | Teste: %d sims",
         len(train_ids), len(val_ids), len(test_ids))

df_train = df[df.sim_id.isin(train_ids)].reset_index(drop=True)
df_val   = df[df.sim_id.isin(val_ids)].reset_index(drop=True)
df_test  = df[df.sim_id.isin(test_ids)].reset_index(drop=True)

log.info("Ajustando scalers no conjunto de treino...")
scaler_X1, scaler_X2, scaler_y, scaler_rms = fit_scalers(df_train)

X1_train_n, X2_train_n, rms_train_n = apply_scalers(df_train, scaler_X1, scaler_X2, scaler_rms)
X1_val_n,   X2_val_n,   rms_val_n   = apply_scalers(df_val,   scaler_X1, scaler_X2, scaler_rms)
X1_test_n,  X2_test_n,  rms_test_n  = apply_scalers(df_test,  scaler_X1, scaler_X2, scaler_rms)


# --- Estágio 1 — Classificador de Via (features com amplitude, ver Seção 0) --
log.info("%s\n  ESTÁGIO 1 — Treinando LSTMClassifier (backbone validado)\n%s", "="*60, "="*60)

X_s1_tr, y_s1_tr_cls, y_s1_tr_raw = build_sequences_s1(df_train, X1_train_n, train_ids)
X_s1_va, y_s1_va_cls, y_s1_va_raw = build_sequences_s1(df_val,   X1_val_n,   val_ids)
X_s1_te, y_s1_te_cls, y_s1_te_raw = build_sequences_s1(df_test,  X1_test_n,  test_ids)
log.info("Stage 1 — Treino: %s | Val: %s | Teste: %s", X_s1_tr.shape, X_s1_va.shape, X_s1_te.shape)

loader_s1_tr = make_loader_s1(X_s1_tr, y_s1_tr_cls)
loader_s1_va = make_loader_s1(X_s1_va, y_s1_va_cls, shuffle=False)

model1 = LSTMClassifier()
ckpt1  = MODELS_DIR / "lstm_classifier_paux.pt"
model1 = train_stage1(model1, loader_s1_tr, loader_s1_va, ckpt1)

_ = evaluate_classifier(model1, X_s1_tr, y_s1_tr_raw, "Treino")
_ = evaluate_classifier(model1, X_s1_va, y_s1_va_raw, "Val")
_ = evaluate_classifier(model1, X_s1_te, y_s1_te_raw, "Teste")


# --- Estágio 2 — Regressor de Degradação com perdas physics-informed --------
log.info("%s\n  ESTÁGIO 2 — Treinando PhysicsAuxRegressor\n%s", "="*60, "="*60)
log.info("Pesos: LAMBDA_FS=%.3f | LAMBDA_PISTA=%.3f | LAMBDA_RMS=%.3f | LAMBDA_CON=%.3f | TR_SIM=%.2f",
         LAMBDA_FS, LAMBDA_PISTA, LAMBDA_RMS, LAMBDA_CON, TR_SIM)

X_s2_tr, yp_s2_tr, yd_s2_tr, yr_s2_tr = build_sequences_s2(
    df_train, X2_train_n, df_train[TARGET_S2].values, rms_train_n, train_ids)
X_s2_va, yp_s2_va, yd_s2_va, yr_s2_va = build_sequences_s2(
    df_val, X2_val_n, df_val[TARGET_S2].values, rms_val_n, val_ids)
X_s2_te, yp_s2_te, yd_s2_te, yr_s2_te = build_sequences_s2(
    df_test, X2_test_n, df_test[TARGET_S2].values, rms_test_n, test_ids)

yd_s2_tr_n = scaler_y.transform(yd_s2_tr.reshape(-1, 1)).ravel().astype(np.float32)
yd_s2_va_n = scaler_y.transform(yd_s2_va.reshape(-1, 1)).ravel().astype(np.float32)

log.info("Stage 2 — Treino: %s | Val: %s | Teste: %s", X_s2_tr.shape, X_s2_va.shape, X_s2_te.shape)

loader_s2_tr = make_loader_s2(X_s2_tr, yd_s2_tr_n, yp_s2_tr, yr_s2_tr)
loader_s2_va = make_loader_s2(X_s2_va, yd_s2_va_n, yp_s2_va, yr_s2_va, shuffle=False)

model2 = PhysicsAuxRegressor()
ckpt2  = MODELS_DIR / "lstm_regressor_paux.pt"
model2 = train_stage2(model2, loader_s2_tr, loader_s2_va, ckpt2)

_ = evaluate_regressor(model2, X_s2_tr, yd_s2_tr, scaler_y, "Treino")
_ = evaluate_regressor(model2, X_s2_va, yd_s2_va, scaler_y, "Val")
_ = evaluate_regressor(model2, X_s2_te, yd_s2_te, scaler_y, "Teste")

log.info("%s\n  Diagnóstico — cabeça auxiliar atm_pista vs. Estágio 1 dedicado\n%s", "="*60, "="*60)
_ = evaluate_aux_pista_head(model2, X_s2_tr, yp_s2_tr + 1, "Treino")
_ = evaluate_aux_pista_head(model2, X_s2_va, yp_s2_va + 1, "Val")
_ = evaluate_aux_pista_head(model2, X_s2_te, yp_s2_te + 1, "Teste")


# =============================================================================
# SEÇÃO 11 — Salvamento de artefatos
# =============================================================================
log.info("%s\n  Salvando artefatos em Python/models/physics_aux/\n%s", "="*60, "="*60)

joblib.dump(scaler_X1,  MODELS_DIR / "scaler_X1_s1_paux.pkl")
joblib.dump(scaler_X2,  MODELS_DIR / "scaler_X2_s2_paux.pkl")
joblib.dump(scaler_y,   MODELS_DIR / "scaler_y_paux.pkl")
joblib.dump(scaler_rms, MODELS_DIR / "scaler_rms_paux.pkl")

split_info = {
    "train_sim_ids": sorted(train_ids),
    "val_sim_ids":   sorted(val_ids),
    "test_sim_ids":  sorted(test_ids),
    "dataset":       str(DATA_CSV),
    "split_criterion": "deg_pct estratificado por (pista,deg): 4 treino/1 val/1 teste por grupo",
    "seq_len":       SEQ_LEN,
    "aux_losses": {
        "lambda_fs": LAMBDA_FS, "lambda_pista": LAMBDA_PISTA,
        "lambda_rms": LAMBDA_RMS, "lambda_con": LAMBDA_CON,
        "tr_sim": TR_SIM, "eps_fs": EPS_FS, "aug_noise_p": AUG_NOISE_P,
    },
    "generated_at": str(datetime.now()),
}
with open(MODELS_DIR / "split_indices_paux.json", "w") as f:
    json.dump(split_info, f, indent=2)

salvos = [p.name for p in sorted(MODELS_DIR.iterdir())]
log.info("Salvos:\n    %s", "\n    ".join(salvos))

log.info(
    "\n=== PIPELINE CONCLUÍDA ===\n"
    "  Modelos em  : %s\n"
    "  Stage 1     : %s\n"
    "  Stage 2     : %s\n"
    "  Log         : %s",
    MODELS_DIR, ckpt1.name, ckpt2.name, _LOG_FILE,
)
