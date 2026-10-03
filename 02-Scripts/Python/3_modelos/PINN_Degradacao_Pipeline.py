"""
=============================================================================
PINN PARA CLASSIFICAÇÃO ORDINAL DE DEGRADAÇÃO — TCC Gabriel S. Mozel
=============================================================================
Entrada : MFCCs (10 primeiros coeficientes) do sinal bruto de aceleração do
          chassi e do assento, agregados por simulação (média e desvio entre
          quadros de 5 s)  —  ver gerar_dataset_mfcc.py
Alvo    : deg_pct ∈ {50,60,70,80,90,100} — 6 classes ORDINAIS crescentes
Dados   : N rodadas de DoE (144 sims cada), cada rodada com suas próprias
          realizações de perfil de via. Rodado com 30 rodadas = 4320 sims;
          o script usa automaticamente todas as rodadas em dados/mfcc/.

-----------------------------------------------------------------------------
1. Por que MFCC resolveu o que as features estatísticas não resolviam
-----------------------------------------------------------------------------
deg_pct escala k1 e c1 pelo MESMO fator degf = deg_pct/100, logo:
    ωn ∝ √(k1/m) ∝ √degf        (ressonância de corpo: ~1.5 Hz → ~1.06 Hz)
    ζ  = c1/(2√(k1·m)) ∝ √degf   (amortecimento modal cai junto)
O efeito é ESPECTRAL (desloca e alarga a ressonância), não estatístico — por
isso RMS/kurtosis/crest davam |r|≈0.15 e o MFCC, que descreve o envelope
espectral, dá |r| até 0.999 na mesma comparação controlada.

-----------------------------------------------------------------------------
2. Perda ordinal (pedido: premiar ordem próxima, punir mais a discrepante)
-----------------------------------------------------------------------------
Cross-entropy trata as 6 classes como independentes: errar 90 % quando o real
é 100 % custa igual a errar 50 %. Como as classes são ordinais crescentes,
somamos à CE uma penalidade proporcional à DISTÂNCIA ordinal, calculada como
valor esperado sob a softmax (diferenciável, usa toda a distribuição):

    L_ord = Σ_k p_k · [ |k−y|/(K−1)  +  ((k−y)/(K−1))² ]
                       └ termo linear ┘  └ termo quadrático ┘
    - o termo LINEAR dá gradiente suave para erros vizinhos (não pune demais
      quem "quase acertou a ordem");
    - o termo QUADRÁTICO cresce rápido e pune muito mais as predições
      discrepantes (errar por 4 classes custa ~5x errar por 2).
    Os dois somados ("somar ambos os casos") dão o comportamento pedido.
    A normalização por (K−1) é essencial — sem ela o termo ordinal domina a
    CE e o modelo passa a "hedgear" nas classes centrais (ver ordinal_loss).

    L_total = L_CE + λ_ord · L_ord + (termos físicos, abaixo)

    RESULTADO MEDIDO: λ_ord é escolhido por varredura. Com poucos dados
    (20 rodadas) o melhor foi λ_ord=0.3, melhorando F1 e erro ordinal; com
    30 rodadas a varredura escolheu λ_ord=0 — com features MFCC e dados
    suficientes a ordenação já emerge sozinha da CE (matriz de confusão
    tridiagonal, 99 % das predições dentro de ±1 classe). Ver diário
    2026-09-02_pinn_mfcc_degradacao.md.

-----------------------------------------------------------------------------
3. O que torna a rede "Physics-Informed"
-----------------------------------------------------------------------------
(a) Cabeça auxiliar física: a partir do embedding compartilhado, prevê o fator
    modal s = √degf — a grandeza que REALMENTE governa o espectro segundo as
    equações de movimento do modelo (ωn e ζ ambos ∝ √degf), e não apenas uma
    recodificação do rótulo. Perda MSE.
(b) Resíduo de consistência física (no espírito do resíduo de PDE de uma PINN):
    a degradação esperada sob a softmax, convertida ao fator modal, tem que
    concordar com a previsão da cabeça física:
        L_res = ( √(E_p[deg]/100) − ŝ )²,  E_p[deg] = Σ_k p_k · deg_k
    Isso amarra a saída discreta do classificador à lei física contínua — se
    o classificador "vota" numa distribuição incoerente com o estado físico
    estimado do espectro, o resíduo cresce.

    L_total = L_CE + λ_ord·L_ord + λ_phys·L_phys + λ_res·L_res

-----------------------------------------------------------------------------
4. Split por SEED (não por simulação)
-----------------------------------------------------------------------------
Cada rodada tem suas próprias realizações aleatórias de perfil de via. O split
é feito por rodada (60 % treino / 20 % val / 20 % teste), então val e teste
usam vias que o modelo NUNCA viu — teste de generalização mais rigoroso que
dividir simulações da mesma rodada. Todas as combinações pista×vel×degradação
aparecem nos três conjuntos.

-----------------------------------------------------------------------------
5. Resultado (30 rodadas, 2592 sims de treino / 864 val / 864 teste)
-----------------------------------------------------------------------------
F1 macro teste = 0.650 | acurácia 64.9 % | dentro de ±1 classe: 99.07 % |
erro ordinal médio: 0.360 classes. A matriz de confusão é estritamente
tridiagonal — nenhum erro passa de 2 classes. Os termos físicos dão ganho
pequeno na média (+0.008 F1) mas reduzem ~3x a variância entre
inicializações. Comparativo: Ridge sobre features estatísticas dava F1=0.209.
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
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import (
    accuracy_score, f1_score, confusion_matrix, classification_report,
)

SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)

# --- Classes ordinais ---
# Valores default; são REDEFINIDOS na Seção 7 a partir dos níveis de degradação
# efetivamente presentes no dataset carregado, de modo que o mesmo pipeline serve
# para a grade de 10 pp (6 classes) e a de 5 pp (11 classes).
DEG_LEVELS = np.array([50, 60, 70, 80, 90, 100])
N_CLASSES  = len(DEG_LEVELS)
PASSO_PP   = 10   # distância, em pontos percentuais, entre classes vizinhas

# --- Hiperparâmetros da rede ---
HIDDEN      = 64
EMB_DIM     = 32
DROPOUT     = 0.3
BATCH_SIZE  = 64
LR          = 1e-3
WEIGHT_DECAY = 1e-4
MAX_EPOCHS  = 400
PATIENCE    = 50

# --- Pesos das perdas (apenas defaults de train_model; os valores efetivos
#     saem da varredura das ETAPAS 1 e 2, selecionados por F1 macro de val) ---
LAMBDA_ORD  = 0.30   # perda ordinal (linear + quadrática)
LAMBDA_PHYS = 0.20   # cabeça auxiliar física (prevê √degf)
LAMBDA_RES  = 0.10   # resíduo de consistência física

# --- Split por rodada (seed_base): 60 % treino / 20 % val / 20 % teste,
#     definido dinamicamente a partir das rodadas disponíveis em disco ---
FRAC_TRAIN, FRAC_VAL = 0.60, 0.20

# --- Varredura de λ (a 1ª rodada mostrou que o peso importa muito) ---
GRID_LAMBDA_ORD  = [0.0, 0.1, 0.3, 0.6, 1.0]
GRID_LAMBDA_PHYS = [0.1, 0.3]
GRID_LAMBDA_RES  = [0.05, 0.2]

# --- Caminhos ---
# Diretório de dados: default `dados/mfcc` (grade de 10 pp). Pode ser trocado pelo
# 1º argumento de linha de comando, ex.:  python PINN_Degradacao_Pipeline.py mfcc_5pp
_SUBDIR    = sys.argv[1] if len(sys.argv) > 1 else "mfcc"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DATA_DIR   = C.DADOS / _SUBDIR
MODELS_DIR = C.MODELOS / f"pinn_degradacao_{_SUBDIR}"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# --- Logger ---
_SCRIPT_NAME = Path(__file__).stem
_LOG_DIR     = C.LOGS / _SCRIPT_NAME
_LOG_DIR.mkdir(parents=True, exist_ok=True)
_RUN_TS      = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
_LOG_FILE    = _LOG_DIR / f"{_SCRIPT_NAME}_{_RUN_TS}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.FileHandler(_LOG_FILE, encoding="utf-8"),
              logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)
log.info("Log iniciado: %s", _LOG_FILE)


def _excepthook(exc_type, exc_value, exc_tb):
    log.critical("Exceção não capturada", exc_info=(exc_type, exc_value, exc_tb))
    sys.__excepthook__(exc_type, exc_value, exc_tb)


sys.excepthook = _excepthook


# =============================================================================
# SEÇÃO 1 — Carregamento
# =============================================================================
def load_all_seeds(data_dir: Path) -> pd.DataFrame:
    csvs = sorted(data_dir.glob("mfcc_seed*.csv"))
    if not csvs:
        raise FileNotFoundError(
            f"Nenhum CSV de MFCC em {data_dir} — rode gerar_dataset_mfcc.py primeiro.")
    df = pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)
    log.info("%d simulações carregadas de %d rodadas: %s",
             len(df), df.seed_base.nunique(), sorted(df.seed_base.unique()))
    return df


def mfcc_columns(df: pd.DataFrame) -> list:
    return [c for c in df.columns if c.startswith("mfcc_")]


def build_features(df: pd.DataFrame, mfcc_cols: list, ohe: OneHotEncoder, fit: bool):
    """MFCCs + pista (one-hot) + velocidade (linear e quadrática, pois a
    amplitude de vibração não escala linearmente com vel_kmh)."""
    pista_oh = ohe.fit_transform(df[["pista_cn"]]) if fit else ohe.transform(df[["pista_cn"]])
    return np.hstack([
        df[mfcc_cols].values,
        df[["vel_kmh"]].values,
        (df[["vel_kmh"]].values ** 2),
        pista_oh,
    ]).astype(np.float32)


def deg_to_class(deg_values: np.ndarray) -> np.ndarray:
    return np.searchsorted(DEG_LEVELS, deg_values).astype(np.int64)


# =============================================================================
# SEÇÃO 2 — Dataset
# =============================================================================
class MFCCDataset(Dataset):
    def __init__(self, X, y_cls, s_phys):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y_cls, dtype=torch.long)
        self.s = torch.tensor(s_phys, dtype=torch.float32)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, i):
        return self.X[i], self.y[i], self.s[i]


# =============================================================================
# SEÇÃO 3 — Modelo: encoder + cabeça de classe + cabeça física
# =============================================================================
class PINNDegradacao(nn.Module):
    def __init__(self, n_feats, hidden=HIDDEN, emb_dim=EMB_DIM,
                 dropout=DROPOUT, n_classes=None):
        super().__init__()
        # Resolvido em tempo de CHAMADA, não de definição: N_CLASSES só é
        # conhecido depois de carregar o dataset (Seção 7). Usar N_CLASSES como
        # valor default congelaria o número de classes do módulo (6).
        n_classes = N_CLASSES if n_classes is None else n_classes
        self.encoder = nn.Sequential(
            nn.Linear(n_feats, hidden), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(hidden, emb_dim), nn.ReLU(), nn.Dropout(dropout),
        )
        self.head_cls  = nn.Linear(emb_dim, n_classes)
        self.head_phys = nn.Linear(emb_dim, 1)   # prevê s = √degf
        self.config = dict(n_feats=n_feats, hidden=hidden, emb_dim=emb_dim,
                           dropout=dropout, n_classes=n_classes)

    def forward(self, x):
        c = self.encoder(x)
        return self.head_cls(c), self.head_phys(c).squeeze(-1)


# =============================================================================
# SEÇÃO 4 — Perdas
# =============================================================================
def _k_idx() -> torch.Tensor:
    """Índices de classe 0…K−1. Calculado sob demanda porque N_CLASSES só é
    conhecido depois de carregar o dataset (Seção 7)."""
    return torch.arange(N_CLASSES, dtype=torch.float32)


def _deg_tensor() -> torch.Tensor:
    return torch.tensor(DEG_LEVELS, dtype=torch.float32)


def ordinal_loss(logits: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """
    L_ord = Σ_k p_k · [ |k−y|/(K−1) + ((k−y)/(K−1))² ]  (média no batch).

    Termo linear: gradiente suave para erros de ordem vizinha ("quase acertou
    a ordem" custa pouco). Termo quadrático: cresce rápido e pune muito mais
    predições ordinalmente discrepantes. Os dois somados dão o comportamento
    pedido (premiar ordem próxima, punir forte a discrepante).

    NORMALIZAÇÃO por (K−1): sem ela o custo chega a |5|+25 = 30 contra uma CE
    de ~1.8, o termo ordinal domina a perda total e o modelo passa a "hedgear"
    nas classes centrais (minimizar distância esperada favorece prever a
    média) — medido na 1ª rodada: F1 caiu de 0.478 para 0.411 e o próprio
    erro ordinal PIOROU (0.722 → 0.785). Normalizado, L_ord ∈ [0, 2], mesma
    ordem de grandeza da CE.
    """
    p = torch.softmax(logits, dim=1)                     # (B, K)
    dist = (_k_idx().unsqueeze(0) - y.unsqueeze(1).float()) / (N_CLASSES - 1)
    custo = dist.abs() + dist.pow(2)
    return (p * custo).sum(dim=1).mean()


def physics_residual(logits: torch.Tensor, s_pred: torch.Tensor) -> torch.Tensor:
    """
    Resíduo da lei física: ωn, ζ ∝ √degf. A degradação esperada sob a softmax,
    convertida ao fator modal √(E[deg]/100), tem que bater com o fator modal
    previsto pela cabeça física a partir do espectro.
    """
    p = torch.softmax(logits, dim=1)
    deg_esperado = (p * _deg_tensor().unsqueeze(0)).sum(dim=1)
    s_do_classificador = torch.sqrt(deg_esperado / 100.0)
    return torch.mean((s_do_classificador - s_pred) ** 2)


# =============================================================================
# SEÇÃO 5 — Treinamento
# =============================================================================
def train_model(model, train_loader, val_loader, ckpt_path,
                lambda_ord=LAMBDA_ORD, lambda_phys=LAMBDA_PHYS,
                lambda_res=LAMBDA_RES, n_epochs=MAX_EPOCHS, patience=PATIENCE,
                tag=""):
    optimizer = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='max', patience=15, factor=0.5, min_lr=1e-6)
    ce  = nn.CrossEntropyLoss()
    mse = nn.MSELoss()

    best_f1, patience_counter = -1.0, 0

    for epoch in range(1, n_epochs + 1):
        model.train()
        acc_losses = dict(total=0.0, ce=0.0, ord=0.0, phys=0.0, res=0.0)
        n_seen = 0
        for X_b, y_b, s_b in train_loader:
            optimizer.zero_grad()
            logits, s_pred = model(X_b)

            l_ce   = ce(logits, y_b)
            l_ord  = ordinal_loss(logits, y_b)
            l_phys = mse(s_pred, s_b)
            l_res  = physics_residual(logits, s_pred)

            loss = l_ce + lambda_ord * l_ord + lambda_phys * l_phys + lambda_res * l_res
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()

            bs = len(X_b)
            acc_losses['total'] += loss.item() * bs
            acc_losses['ce']    += l_ce.item() * bs
            acc_losses['ord']   += l_ord.item() * bs
            acc_losses['phys']  += l_phys.item() * bs
            acc_losses['res']   += l_res.item() * bs
            n_seen += bs

        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for X_b, y_b, _ in val_loader:
                logits, _ = model(X_b)
                preds.append(logits.argmax(dim=1).numpy())
                trues.append(y_b.numpy())
        preds = np.concatenate(preds); trues = np.concatenate(trues)
        val_f1 = f1_score(trues, preds, average='macro', zero_division=0)
        scheduler.step(val_f1)

        if epoch % 25 == 0 or epoch == 1:
            log.info("%s Epoch %4d | total=%.4f (ce=%.4f ord=%.4f phys=%.4f res=%.4f) "
                     "| val_F1=%.4f | lr=%.2e",
                     tag, epoch, acc_losses['total']/n_seen, acc_losses['ce']/n_seen,
                     acc_losses['ord']/n_seen, acc_losses['phys']/n_seen,
                     acc_losses['res']/n_seen, val_f1, optimizer.param_groups[0]['lr'])

        if val_f1 > best_f1:
            best_f1, patience_counter = val_f1, 0
            tmp = ckpt_path.with_suffix(".tmp")
            torch.save({'model_state_dict': model.state_dict(), 'config': model.config,
                        'epoch': epoch, 'val_f1_macro': val_f1,
                        'train_date': str(datetime.now())}, str(tmp))
            tmp.replace(ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= patience:
                log.info("%s Early stop na epoch %d (melhor val_F1=%.4f)", tag, epoch, best_f1)
                break

    ckpt = torch.load(ckpt_path, weights_only=True)
    model.load_state_dict(ckpt['model_state_dict'])
    log.info("%s Melhor checkpoint: epoch=%d | val_F1_macro=%.4f",
             tag, ckpt['epoch'], ckpt['val_f1_macro'])
    return model


# =============================================================================
# SEÇÃO 6 — Avaliação: matriz de confusão completa + métricas ordinais
# =============================================================================
def evaluate(model, X, y_cls, label=""):
    model.eval()
    with torch.no_grad():
        logits, _ = model(torch.tensor(X, dtype=torch.float32))
        preds = logits.argmax(dim=1).numpy()

    acc      = accuracy_score(y_cls, preds)
    f1_macro = f1_score(y_cls, preds, average='macro', zero_division=0)
    f1_wtd   = f1_score(y_cls, preds, average='weighted', zero_division=0)
    dist     = np.abs(preds - y_cls)
    tol_acc  = float(np.mean(dist <= 1))
    mae_ord  = float(dist.mean())

    labels = list(range(N_CLASSES))
    cm = confusion_matrix(y_cls, preds, labels=labels)
    header = "          " + "".join(f"{d:>6d}" for d in DEG_LEVELS)
    cm_lines = [header]
    for i, row in enumerate(cm):
        cm_lines.append(f"   {DEG_LEVELS[i]:>4d}   " + "".join(f"{v:6d}" for v in row))

    report = classification_report(
        y_cls, preds, labels=labels,
        target_names=[f"{d}%" for d in DEG_LEVELS], zero_division=0, digits=4)

    # Erro em pontos percentuais de degradação: torna comparáveis grades de
    # granularidade diferente (10 pp × 6 classes vs 5 pp × 11 classes), já que
    # "1 classe" significa coisas diferentes em cada grade.
    mae_pp = mae_ord * PASSO_PP

    log.info(
        "\n%s\n  PINN — Degradação (%d classes ordinais, passo %d pp)  [%s]\n%s\n"
        "  Acurácia                       : %.2f %%\n"
        "  Acurácia tolerante (±1 classe) : %.2f %%\n"
        "  Erro ordinal médio (classes)   : %.3f\n"
        "  Erro ordinal médio (p.p.)      : %.2f\n"
        "  F1 macro                       : %.4f\n"
        "  F1 weighted                    : %.4f\n"
        "\n  Matriz de Confusão (linhas=real, colunas=predito, valores=deg_pct):\n%s\n\n%s",
        "="*74, N_CLASSES, PASSO_PP, label, "="*74,
        acc*100, tol_acc*100, mae_ord, mae_pp, f1_macro, f1_wtd,
        "\n".join(cm_lines), report)

    return dict(acc=acc, tol_acc=tol_acc, mae_ordinal=mae_ord, mae_pp=mae_pp,
                f1_macro=f1_macro, f1_weighted=f1_wtd)


# =============================================================================
# SEÇÃO 7 — Execução
# =============================================================================
log.info("%s\n  Carregando dataset MFCC...\n%s", "="*60, "="*60)
df = load_all_seeds(DATA_DIR)
mfcc_cols = mfcc_columns(df)
log.info("%d features MFCC agregadas por simulação", len(mfcc_cols))

# Classes ordinais derivadas do próprio dataset — permite usar o mesmo pipeline
# para a grade de 10 pp (6 classes) e a de 5 pp (11 classes).
DEG_LEVELS = np.sort(df.deg_pct.unique())
N_CLASSES  = len(DEG_LEVELS)
PASSO_PP   = int(np.min(np.diff(DEG_LEVELS))) if N_CLASSES > 1 else 0
log.info("Grade de degradação: %d classes, passo de %d pp — %s",
         N_CLASSES, PASSO_PP, DEG_LEVELS.tolist())

seeds_todos = sorted(df.seed_base.unique())
n_tr = int(round(FRAC_TRAIN * len(seeds_todos)))
n_va = int(round(FRAC_VAL * len(seeds_todos)))
SEEDS_TRAIN = seeds_todos[:n_tr]
SEEDS_VAL   = seeds_todos[n_tr:n_tr + n_va]
SEEDS_TEST  = seeds_todos[n_tr + n_va:]

df_train = df[df.seed_base.isin(SEEDS_TRAIN)].reset_index(drop=True)
df_val   = df[df.seed_base.isin(SEEDS_VAL)].reset_index(drop=True)
df_test  = df[df.seed_base.isin(SEEDS_TEST)].reset_index(drop=True)
log.info("Split por rodada — Treino: %d sims (%s) | Val: %d (%s) | Teste: %d (%s)",
         len(df_train), SEEDS_TRAIN, len(df_val), SEEDS_VAL, len(df_test), SEEDS_TEST)

ohe = OneHotEncoder(sparse_output=False)
X_train_raw = build_features(df_train, mfcc_cols, ohe, fit=True)
X_val_raw   = build_features(df_val,   mfcc_cols, ohe, fit=False)
X_test_raw  = build_features(df_test,  mfcc_cols, ohe, fit=False)

scaler = StandardScaler().fit(X_train_raw)
X_train = scaler.transform(X_train_raw).astype(np.float32)
X_val   = scaler.transform(X_val_raw).astype(np.float32)
X_test  = scaler.transform(X_test_raw).astype(np.float32)

y_train = deg_to_class(df_train.deg_pct.values)
y_val   = deg_to_class(df_val.deg_pct.values)
y_test  = deg_to_class(df_test.deg_pct.values)

# alvo físico: s = √degf  (fator que escala ωn e ζ nas equações de movimento)
s_train = np.sqrt(df_train.deg_pct.values / 100.0).astype(np.float32)
s_val   = np.sqrt(df_val.deg_pct.values   / 100.0).astype(np.float32)
s_test  = np.sqrt(df_test.deg_pct.values  / 100.0).astype(np.float32)

loader_tr = DataLoader(MFCCDataset(X_train, y_train, s_train), batch_size=BATCH_SIZE, shuffle=True)
loader_va = DataLoader(MFCCDataset(X_val,   y_val,   s_val),   batch_size=BATCH_SIZE, shuffle=False)


# --- Varredura de λ + ablação -----------------------------------------------
# Etapa 1: λ_ord (sem termos físicos). λ_ord=0 é o baseline só com CE.
# Etapa 2: com o melhor λ_ord, varre os pesos físicos.
# Seleção sempre pelo F1 macro de VALIDAÇÃO (rodadas que o modelo nunca viu).
def treinar_config(nome, l_ord, l_phys, l_res, avaliar_teste=False, init_seed=SEED):
    torch.manual_seed(init_seed)   # mesma inicialização para comparação justa
    modelo = PINNDegradacao(n_feats=X_train.shape[1])
    ckpt   = MODELS_DIR / f"pinn_{nome}.pt"
    modelo = train_model(modelo, loader_tr, loader_va, ckpt,
                         lambda_ord=l_ord, lambda_phys=l_phys, lambda_res=l_res,
                         tag=f"[{nome}]")
    saida = dict(modelo=modelo, lambdas=(l_ord, l_phys, l_res),
                 val=evaluate(modelo, X_val, y_val, f"{nome} — Val"))
    if avaliar_teste:
        saida['test'] = evaluate(modelo, X_test, y_test, f"{nome} — Teste")
    return saida


log.info("%s\n  ETAPA 1 — varredura de λ_ord (perda ordinal, sem termos físicos)\n%s",
         "#"*74, "#"*74)
etapa1 = {}
for l_ord in GRID_LAMBDA_ORD:
    nome = f"ord{l_ord:g}"
    etapa1[nome] = treinar_config(nome, l_ord, 0.0, 0.0)
    etapa1[nome]['l_ord'] = l_ord

melhor_ord_nome = max(etapa1, key=lambda k: etapa1[k]['val']['f1_macro'])
melhor_l_ord = etapa1[melhor_ord_nome]['l_ord']
log.info("Melhor λ_ord por F1 macro de validação: %.2f (val F1=%.4f)",
         melhor_l_ord, etapa1[melhor_ord_nome]['val']['f1_macro'])

log.info("%s\n  ETAPA 2 — varredura dos pesos físicos (λ_ord fixo em %.2f)\n%s",
         "#"*74, melhor_l_ord, "#"*74)
etapa2 = {}
for l_phys in GRID_LAMBDA_PHYS:
    for l_res in GRID_LAMBDA_RES:
        nome = f"phys{l_phys:g}_res{l_res:g}"
        etapa2[nome] = treinar_config(nome, melhor_l_ord, l_phys, l_res)
        etapa2[nome]['l_phys'], etapa2[nome]['l_res'] = l_phys, l_res

melhor_phys_nome = max(etapa2, key=lambda k: etapa2[k]['val']['f1_macro'])
LAMBDA_PHYS = etapa2[melhor_phys_nome]['l_phys']
LAMBDA_RES  = etapa2[melhor_phys_nome]['l_res']
log.info("Melhores pesos físicos: λ_phys=%.2f, λ_res=%.2f (val F1=%.4f)",
         LAMBDA_PHYS, LAMBDA_RES, etapa2[melhor_phys_nome]['val']['f1_macro'])

# --- Ablação final: as 3 configurações comparáveis, todas avaliadas no teste --
log.info("%s\n  ABLAÇÃO FINAL — CE puro × CE+ordinal × PINN completa\n%s", "#"*74, "#"*74)
CONFIGS = [
    ("A_baseline_CE",   0.0,          0.0,          0.0),
    ("B_CE_ordinal",    melhor_l_ord, 0.0,          0.0),
    ("C_PINN_completa", melhor_l_ord, LAMBDA_PHYS,  LAMBDA_RES),
]

# Repetido com N_REPEATS inicializações: as diferenças entre configs na
# validação são da ordem de 0.003, dentro do ruído de inicialização — uma
# única rodada não permite concluir nada. Reporta média ± desvio.
N_REPEATS = 3
INIT_SEEDS = [SEED + i for i in range(N_REPEATS)]

resultados, modelos, repeticoes = {}, {}, {}
for nome, l_ord, l_phys, l_res in CONFIGS:
    log.info("%s\n  Treinando: %s  (λ_ord=%.2f, λ_phys=%.2f, λ_res=%.2f) × %d inits\n%s",
             "="*70, nome, l_ord, l_phys, l_res, N_REPEATS, "="*70)
    runs = []
    for init_seed in INIT_SEEDS:
        saida = treinar_config(f"{nome}_init{init_seed}", l_ord, l_phys, l_res,
                               avaliar_teste=True, init_seed=init_seed)
        runs.append(saida)
    # guarda o modelo da primeira init para as matrizes de confusão detalhadas
    modelos[nome] = runs[0]['modelo']
    agrega = lambda conj, chave: (
        float(np.mean([r[conj][chave] for r in runs])),
        float(np.std([r[conj][chave] for r in runs])))
    resultados[nome] = dict(
        val=runs[0]['val'], test=runs[0]['test'],
        lambdas=dict(ord=l_ord, phys=l_phys, res=l_res),
        val_f1_mean_std=agrega('val', 'f1_macro'),
        test_f1_mean_std=agrega('test', 'f1_macro'),
        test_acc_mean_std=agrega('test', 'acc'),
        test_tol_mean_std=agrega('test', 'tol_acc'),
        test_ord_mean_std=agrega('test', 'mae_ordinal'),
    )
    repeticoes[nome] = [{k: v for k, v in r.items() if k != 'modelo'} for r in runs]
    log.info("[%s] val F1 = %.4f ± %.4f | teste F1 = %.4f ± %.4f | erro ord = %.3f ± %.3f",
             nome, *resultados[nome]['val_f1_mean_std'],
             *resultados[nome]['test_f1_mean_std'], *resultados[nome]['test_ord_mean_std'])

# --- Modelo final: PINN completa, com matriz de confusão dos 3 conjuntos -----
melhor_nome = max(resultados, key=lambda k: resultados[k]['val_f1_mean_std'][0])
log.info("%s\n  Melhor configuração por F1 macro de validação: %s\n%s",
         "="*70, melhor_nome, "="*70)
modelo_final = modelos[melhor_nome]

log.info("%s\n  MATRIZES DE CONFUSÃO — modelo final (%s)\n%s", "#"*74, melhor_nome, "#"*74)
m_train = evaluate(modelo_final, X_train, y_train, f"{melhor_nome} — Treino")
m_val   = resultados[melhor_nome]['val']
m_test  = resultados[melhor_nome]['test']

# --- Tabela comparativa da ablação (média ± desvio de N_REPEATS inits) -------
linhas = ["",
          f"  (média ± desvio de {N_REPEATS} inicializações)",
          "",
          "  Config             |    Val F1     |   Teste F1    |  Teste Acc   |  Teste ±1    |  Erro ord.",
          "  -------------------|---------------|---------------|--------------|--------------|-------------"]
for nome, _, _, _ in CONFIGS:
    r = resultados[nome]
    linhas.append(
        f"  {nome:<18} | {r['val_f1_mean_std'][0]:.4f}±{r['val_f1_mean_std'][1]:.4f} | "
        f"{r['test_f1_mean_std'][0]:.4f}±{r['test_f1_mean_std'][1]:.4f} | "
        f"{r['test_acc_mean_std'][0]*100:5.2f}±{r['test_acc_mean_std'][1]*100:.2f} % | "
        f"{r['test_tol_mean_std'][0]*100:5.2f}±{r['test_tol_mean_std'][1]*100:.2f} % | "
        f"{r['test_ord_mean_std'][0]:.3f}±{r['test_ord_mean_std'][1]:.3f}")
log.info("\n%s\n  ABLAÇÃO — contribuição de cada termo da perda\n%s%s",
         "="*74, "="*74, "\n".join(linhas))


# =============================================================================
# SEÇÃO 8 — Salvamento
# =============================================================================
joblib.dump(scaler, MODELS_DIR / "scaler_pinn.pkl")
joblib.dump(ohe,    MODELS_DIR / "onehot_pista_pinn.pkl")

info = {
    "melhor_config": melhor_nome,
    "seeds_train": SEEDS_TRAIN, "seeds_val": SEEDS_VAL, "seeds_test": SEEDS_TEST,
    "n_train": len(df_train), "n_val": len(df_val), "n_test": len(df_test),
    "n_features": int(X_train.shape[1]),
    "lambdas_escolhidos": dict(ord=melhor_l_ord, phys=LAMBDA_PHYS, res=LAMBDA_RES),
    "varredura_lambda_ord": {k: v['val']['f1_macro'] for k, v in etapa1.items()},
    "varredura_fisica":     {k: v['val']['f1_macro'] for k, v in etapa2.items()},
    "metricas": {k: v for k, v in resultados.items()},
    "repeticoes": repeticoes,
    "metricas_treino_modelo_final": m_train,
    "generated_at": str(datetime.now()),
}
with open(MODELS_DIR / "resultados_pinn.json", "w") as f:
    json.dump(info, f, indent=2, default=float)

log.info(
    "\n=== PIPELINE CONCLUÍDA ===\n"
    "  Melhor config : %s\n"
    "  F1 macro (teste)      : %.4f\n"
    "  Acurácia (teste)      : %.2f %%\n"
    "  Acc tolerante (teste) : %.2f %%\n"
    "  Erro ordinal (teste)  : %.3f classes\n"
    "  Log : %s",
    melhor_nome, m_test['f1_macro'], m_test['acc']*100,
    m_test['tol_acc']*100, m_test['mae_ordinal'], _LOG_FILE)
