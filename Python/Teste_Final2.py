"""
=============================================================================
TESTE FINAL — SIMULAÇÕES EXTERNAS (MATLAB DO PROFESSOR) — TCC Gabriel S. Mozel
=============================================================================
Recebe arquivos CSV no formato de intercâmbio (ver interop_csv.py), contendo
APENAS os dois sinais de aceleração, a velocidade e a taxa de amostragem, e
executa a cadeia completa de diagnóstico:

    a1, a8, vel_kmh
        │
        ├─ features de janela ──▶ ESTÁGIO 1 (LSTM) ──▶ pista_cn PREDITA
        │                                                   │
        └─ MFCC ─────────────────────────────────────────────┤
                                                             ▼
                                          ESTÁGIO 2 (4 modelos) ──▶ deg_pct

`pista` e `deg_pct` no arquivo são GABARITO: não entram em nenhum modelo,
servem só para calcular acurácia e montar as matrizes de confusão. A classe
da via usada pelo Estágio 2 é a PREDITA pelo Estágio 1 — avaliação em
cascata, como num uso real em campo.

-----------------------------------------------------------------------------
Modelos avaliados no Estágio 2
-----------------------------------------------------------------------------
| modelo                | features                          | referência |
|-----------------------|-----------------------------------|------------|
| Ridge MFCC            | 46 (40 MFCC + vel + vel² + pista) | final      |
| PINN MFCC             | as mesmas 46                      | §6.3       |
| Ridge estatístico     | 16 (log-RMS, razões, interações)  | §6.2       |
| LSTM PhysicsAux       | 5 razões adimensionais, seq. 10   | §6.2       |

Os pipelines LSTM/NARX ORIGINAIS ficam de fora: foram treinados com 8 e 9
features incluindo `rms_acc_cerebro_win` — aceleração da cabeça (DOF 20),
que não é mensurável em campo e não pode ser reconstruída a partir de a1/a8.
Isso é registrado no relatório de saída.

Uso:
    python Teste_Final.py <pasta_com_csv> [--saida <pasta>]
=============================================================================
"""

import argparse
import json
import logging
import sys
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from scipy.stats import kurtosis as scipy_kurtosis
from sklearn.metrics import (accuracy_score, f1_score, confusion_matrix,
                             classification_report)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_dataset_mfcc as gm
import interop_csv as ic

warnings.filterwarnings("ignore", category=UserWarning)      # nomes de feature no sklearn
warnings.filterwarnings("ignore", message=".*InconsistentVersion.*")

RAIZ    = Path(__file__).resolve().parent
MODELOS = RAIZ / "models"
NIVEIS  = np.array([50, 60, 70, 80, 90, 100])
PISTAS  = [1, 2, 3, 4]

# janelamento das features estatísticas (idêntico ao DoE_Simulacoes)
WIN_S, STRIDE_S = 1.0, 0.5
SEQ_LEN = 10          # sequências do LSTM (5 s de contexto)


# =============================================================================
# SEÇÃO 1 — Features a partir dos sinais brutos
# =============================================================================
def features_janela(a1, a8, fs):
    """
    Reconstrói as features estatísticas de janela a partir de a1 e a8.
    Equivalente bit-a-bit ao bloco de janelamento do DoE_Simulacoes.py —
    `rms_acc_cerebro_win` é a única feature original que não sai daqui, e
    nenhum dos modelos avaliados a utiliza.
    """
    win, stride = int(round(WIN_S * fs)), int(round(STRIDE_S * fs))
    linhas, i = [], 0
    while i + win <= len(a8):
        sc, ss = a1[i:i + win], a8[i:i + win]
        rc = np.sqrt(np.mean(sc ** 2))
        rs = np.sqrt(np.mean(ss ** 2))
        pk = np.abs(ss).max()
        linhas.append(dict(
            rms_acc_chassi_win=rc,
            rms_acc_assento_win=rs,
            peak_acc_assento=pk,
            kurtosis_assento=float(scipy_kurtosis(ss, fisher=False)),
            crest_assento=pk / (rs + 1e-12),
            transm_assento=rs / (rc + 1e-12),
            peak_rel_chassi=pk / (rc + 1e-12),
        ))
        i += stride
    return pd.DataFrame(linhas)


def features_mfcc(a1, a8, fs):
    """40 features MFCC agregadas, na ordem exata usada no treino."""
    frame_pts = int(round(gm.FRAME_S * fs))
    hop_pts = frame_pts // 2
    if len(a8) < frame_pts:
        raise ValueError(f"sinal curto demais: {len(a8)} amostras "
                         f"(mínimo {frame_pts} = {gm.FRAME_S:g} s a {fs:g} Hz)")
    fb = gm.build_mel_filterbank(frame_pts, fs)
    mf_a = gm.mfcc_frames(a8, fs, fb, frame_pts, hop_pts)   # assento
    mf_c = gm.mfcc_frames(a1, fs, fb, frame_pts, hop_pts)   # chassi
    f40 = []
    for j in range(gm.N_MFCC):
        f40 += [mf_a[:, j].mean(), mf_a[:, j].std(),
                mf_c[:, j].mean(), mf_c[:, j].std()]
    return np.array(f40), len(mf_a)


# =============================================================================
# SEÇÃO 2 — Modelos
# =============================================================================
class LSTMClassifier(nn.Module):
    """Arquitetura do Estágio 1 (idêntica a LSTM_PhysicsAux_Pipeline)."""
    def __init__(self, n_feats, hidden_size, num_layers, dropout, n_classes):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers, batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.fc = nn.Linear(hidden_size, n_classes)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])


class PhysicsAuxRegressor(nn.Module):
    """Encoder LSTM + 3 cabeças; só a cabeça de degradação é usada aqui."""
    def __init__(self, n_feats, hidden_size, num_layers, dropout, n_classes):
        super().__init__()
        self.lstm = nn.LSTM(n_feats, hidden_size, num_layers, batch_first=True,
                            dropout=dropout if num_layers > 1 else 0.0)
        self.head_deg = nn.Linear(hidden_size, 1)
        self.head_pista = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(),
            nn.Dropout(0.2), nn.Linear(hidden_size // 2, n_classes))
        self.head_rms = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(),
            nn.Dropout(0.2), nn.Linear(hidden_size // 2, 1))

    def forward(self, x):
        c, _ = self.lstm(x)
        c = c[:, -1, :]
        return c, self.head_deg(c).squeeze(-1), self.head_pista(c), self.head_rms(c).squeeze(-1)


class PINNDegradacao(nn.Module):
    def __init__(self, n_feats, hidden, emb_dim, dropout, n_classes):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(n_feats, hidden), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(hidden, emb_dim), nn.ReLU(), nn.Dropout(dropout))
        self.head_cls = nn.Linear(emb_dim, n_classes)
        self.head_phys = nn.Linear(emb_dim, 1)

    def forward(self, x):
        c = self.encoder(x)
        return self.head_cls(c), self.head_phys(c).squeeze(-1)


def carregar_modelos(log):
    """Carrega tudo o que estiver disponível; ausências são reportadas."""
    m = {}

    # --- Estágio 1: classificador de via (6 features, o validado) ---
    p = MODELOS / "physics_aux" / "lstm_classifier_paux.pt"
    ck = torch.load(p, weights_only=True)
    net = LSTMClassifier(ck["config"]["n_feats"], ck["config"]["hidden_size"],
                         ck["config"]["num_layers"], ck["config"]["dropout"],
                         ck["config"]["n_classes"])
    net.load_state_dict(ck["model_state_dict"]); net.eval()
    m["s1"] = dict(net=net, scaler=joblib.load(MODELOS / "physics_aux" / "scaler_X1_s1_paux.pkl"),
                   cols=["rms_acc_chassi_win", "transm_assento", "kurtosis_assento",
                         "crest_assento", "peak_rel_chassi", "vel_kmh"])
    log.info("Estágio 1  : LSTM (%d features, seq=%d) — época %d, val_loss=%.5f",
             ck["config"]["n_feats"], ck["config"]["seq_len"], ck["epoch"], ck["val_loss"])

    # --- Estágio 2 ---
    m["s2"] = {}

    d = MODELOS / "regressao_mfcc"
    m["s2"]["Ridge MFCC"] = dict(tipo="mfcc_sk", modelo=joblib.load(d / "ridge_mfcc.pkl"),
                                 scaler=joblib.load(d / "scaler.pkl"),
                                 ohe=joblib.load(d / "onehot_pista.pkl"))

    d = MODELOS / "pinn_degradacao"
    info = json.loads((d / "resultados_pinn.json").read_text())
    ckp = torch.load(d / f"pinn_{info['melhor_config']}_init42.pt", weights_only=True)
    cfg = ckp["config"]
    net = PINNDegradacao(cfg["n_feats"], cfg["hidden"], cfg["emb_dim"],
                         cfg["dropout"], cfg["n_classes"])
    net.load_state_dict(ckp["model_state_dict"]); net.eval()
    m["s2"]["PINN MFCC"] = dict(tipo="mfcc_pinn", net=net,
                                scaler=joblib.load(d / "scaler_pinn.pkl"),
                                ohe=joblib.load(d / "onehot_pista_pinn.pkl"))

    d = MODELOS / "degradacao"
    m["s2"]["Ridge estatístico"] = dict(tipo="estat", modelo=joblib.load(d / "ridge_degradacao.pkl"),
                                        scaler=joblib.load(d / "scaler_X_deg.pkl"),
                                        ohe=joblib.load(d / "onehot_pista_deg.pkl"))

    d = MODELOS / "physics_aux"
    ckr = torch.load(d / "lstm_regressor_paux.pt", weights_only=True)
    cfg = ckr["config"]
    net = PhysicsAuxRegressor(cfg["n_feats"], cfg["hidden_size"], cfg["num_layers"],
                              cfg["dropout"], cfg["n_classes"])
    net.load_state_dict(ckr["model_state_dict"]); net.eval()
    m["s2"]["LSTM PhysicsAux"] = dict(tipo="lstm_paux", net=net,
                                      scaler=joblib.load(d / "scaler_X2_s2_paux.pkl"),
                                      scaler_y=joblib.load(d / "scaler_y_paux.pkl"),
                                      cols=["transm_assento", "kurtosis_assento",
                                            "crest_assento", "peak_rel_chassi", "vel_kmh"])
    # --- variante SÓ-ASSENTO: cadeia própria, dispensa o chassi ---
    d = MODELOS / "so_assento_mfcc"
    if d.exists():
        m["sa"] = dict(
            clf=joblib.load(d / "estagio1_pista.pkl"),
            sc1=joblib.load(d / "estagio1_scaler.pkl"),
            reg=joblib.load(d / "estagio2_degradacao.pkl"),
            sc2=joblib.load(d / "estagio2_scaler.pkl"),
            ohe=joblib.load(d / "onehot_pista.pkl"))
        log.info("Só-assento : Estágio 1 (22 feat.) + Estágio 2 (26 feat.) — dispensa o chassi")
    else:
        m["sa"] = None
        log.warning("Variante só-assento indisponível (rode Pipeline_SoAssento.py)")

    log.info("Estágio 2  : %d modelos — %s", len(m["s2"]), ", ".join(m["s2"]))
    return m


# =============================================================================
# SEÇÃO 3 — Predição de uma simulação
# =============================================================================
def _sequencias(X, seq_len=SEQ_LEN):
    """Janela deslizante sobre as features normalizadas de uma simulação."""
    return np.stack([X[t:t + seq_len] for t in range(len(X) - seq_len + 1)]).astype(np.float32)


def _mfcc_assento(a8, fs):
    """20 features MFCC só do assento, na ordem usada no Pipeline_SoAssento."""
    frame_pts = int(round(gm.FRAME_S * fs)); hop_pts = frame_pts // 2
    fb = gm.build_mel_filterbank(frame_pts, fs)
    mf = gm.mfcc_frames(a8, fs, fb, frame_pts, hop_pts)
    f20 = []
    for j in range(gm.N_MFCC):
        f20 += [mf[:, j].mean(), mf[:, j].std()]
    return np.array(f20), len(mf)


def predizer_so_assento(sim, sa):
    """Cadeia completa usando apenas o acelerômetro do assento."""
    f20, n_frames = _mfcc_assento(sim["a8"], sim["fs"])
    x1 = np.hstack([f20, [sim["vel_kmh"]], [sim["vel_kmh"] ** 2]]).reshape(1, -1)
    pista = int(sa["clf"].predict(sa["sc1"].transform(x1))[0])
    x2 = np.hstack([x1.ravel(), sa["ohe"].transform([[pista]])[0]]).reshape(1, -1)
    cont = float(sa["reg"].predict(sa["sc2"].transform(x2))[0])
    return pista, cont, n_frames


def predizer(sim, mods):
    """Roda a cadeia completa numa simulação. Devolve dict de resultados.
    Sem `a1`, só a variante só-assento é executada."""
    tem_chassi = sim["a1"] is not None

    if not tem_chassi:
        if mods.get("sa") is None:
            raise ValueError("arquivo sem 'a1' e variante só-assento indisponível")
        pista_sa, cont_sa, n_frames = predizer_so_assento(sim, mods["sa"])
        return dict(arquivo=sim["arquivo"], vel_kmh=sim["vel_kmh"], n_frames=n_frames,
                    pista_real=sim["pista_cn"], pista_pred=pista_sa,
                    pista_confianca=np.nan, deg_real=sim["deg_pct"],
                    **{"Só-assento (contínuo)": cont_sa,
                       "Só-assento": int(NIVEIS[np.argmin(np.abs(NIVEIS - cont_sa))])})

    jan = features_janela(sim["a1"], sim["a8"], sim["fs"])
    jan["vel_kmh"] = sim["vel_kmh"]
    f40, n_frames = features_mfcc(sim["a1"], sim["a8"], sim["fs"])

    # ---- Estágio 1: classe da via (voto majoritário das sequências) ----
    s1 = mods["s1"]
    X = s1["scaler"].transform(jan[s1["cols"]].values)
    with torch.no_grad():
        logits = s1["net"](torch.tensor(_sequencias(X)))
        votos = logits.argmax(1).numpy() + 1
    pista_pred = int(np.bincount(votos, minlength=5)[1:].argmax() + 1)
    confianca = float((votos == pista_pred).mean())

    res = dict(arquivo=sim["arquivo"], vel_kmh=sim["vel_kmh"], n_frames=n_frames,
               pista_real=sim["pista_cn"], pista_pred=pista_pred,
               pista_confianca=confianca, deg_real=sim["deg_pct"])

    # ---- Estágio 2: usa a pista PREDITA (cascata) ----
    for nome, mo in mods["s2"].items():
        if mo["tipo"] in ("mfcc_sk", "mfcc_pinn"):
            oh = mo["ohe"].transform([[pista_pred]])[0]
            x = np.hstack([f40, [sim["vel_kmh"]], [sim["vel_kmh"] ** 2], oh]).reshape(1, -1)
            z = mo["scaler"].transform(x)
            if mo["tipo"] == "mfcc_sk":
                cont = float(mo["modelo"].predict(z)[0])
            else:
                with torch.no_grad():
                    lg, _ = mo["net"](torch.tensor(z, dtype=torch.float32))
                cont = float(NIVEIS[int(lg.argmax(1))])      # PINN é classificador

        elif mo["tipo"] == "estat":
            ag = jan.mean()
            oh = mo["ohe"].transform([[pista_pred]])[0]
            base = np.array([np.log(ag["rms_acc_assento_win"]), np.log(ag["rms_acc_chassi_win"]),
                             sim["vel_kmh"], sim["vel_kmh"] ** 2,
                             ag["transm_assento"], ag["kurtosis_assento"],
                             ag["crest_assento"], ag["peak_rel_chassi"]])
            x = np.hstack([base, oh, oh * sim["vel_kmh"]]).reshape(1, -1)
            cont = float(mo["modelo"].predict(mo["scaler"].transform(x))[0])

        elif mo["tipo"] == "lstm_paux":
            Xs = mo["scaler"].transform(jan[mo["cols"]].values)
            with torch.no_grad():
                _, yn, _, _ = mo["net"](torch.tensor(_sequencias(Xs)))
            cont = float(mo["scaler_y"].inverse_transform(
                yn.numpy().reshape(-1, 1)).ravel().mean())

        res[f"{nome} (contínuo)"] = cont
        res[f"{nome}"] = int(NIVEIS[np.argmin(np.abs(NIVEIS - cont))])

    # variante só-assento, para comparação lado a lado (ignora a1 de propósito)
    if mods.get("sa") is not None:
        _, cont_sa, _ = predizer_so_assento(sim, mods["sa"])
        res["Só-assento (contínuo)"] = cont_sa
        res["Só-assento"] = int(NIVEIS[np.argmin(np.abs(NIVEIS - cont_sa))])
    return res


# =============================================================================
# SEÇÃO 4 — Relatórios
# =============================================================================
def matriz_confusao(y_true, y_pred, rotulos, titulo, log, unidade=""):
    cm = confusion_matrix(y_true, y_pred, labels=rotulos)
    cab = "          " + "".join(f"{r:>6}" for r in rotulos)
    linhas = [cab] + [f"   {rotulos[i]:>4}   " + "".join(f"{v:6d}" for v in row)
                      for i, row in enumerate(cm)]
    acc = accuracy_score(y_true, y_pred) * 100
    f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    idx = {r: i for i, r in enumerate(rotulos)}
    d = np.abs(np.array([idx[v] for v in y_pred]) - np.array([idx[v] for v in y_true]))
    log.info("\n%s\n  %s\n%s\n"
             "  Acurácia            : %.2f %%\n"
             "  Dentro de ±1 classe : %.2f %%\n"
             "  F1 macro            : %.4f\n"
             "%s\n  Matriz de confusão (linhas=real, colunas=predito%s):\n%s\n\n%s",
             "=" * 74, titulo, "=" * 74, acc, (d <= 1).mean() * 100, f1, "",
             unidade, "\n".join(linhas),
             classification_report(y_true, y_pred, labels=rotulos,
                                   target_names=[str(r) for r in rotulos],
                                   zero_division=0, digits=4))
    return dict(acuracia=acc, f1_macro=f1, tol1=(d <= 1).mean() * 100, cm=cm.tolist())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    ap.add_argument("pasta", help="pasta com os CSV no formato de intercâmbio")
    ap.add_argument("--saida", default=None, help="pasta de saída (default: <pasta>/resultado)")
    args = ap.parse_args()

    pasta = Path(args.pasta)
    saida = Path(args.saida) if args.saida else pasta / "resultado"
    saida.mkdir(parents=True, exist_ok=True)

    log_dir = RAIZ / "logs" / "Teste_Final"; log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"Teste_Final_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",
                        datefmt="%Y-%m-%d %H:%M:%S",
                        handlers=[logging.FileHandler(log_file, encoding="utf-8"),
                                  logging.StreamHandler(sys.stdout)])
    log = logging.getLogger(__name__)
    log.info("%s\n  TESTE FINAL — simulações externas\n%s", "#" * 74, "#" * 74)
    log.info("Entrada: %s", pasta)

    mods = carregar_modelos(log)
    arquivos = ic.listar(pasta)
    if not arquivos:
        log.error("Nenhum CSV encontrado em %s", pasta); return
    log.info("%d arquivos a processar\n", len(arquivos))

    linhas = []
    for k, arq in enumerate(arquivos, 1):
        try:
            linhas.append(predizer(ic.carregar_csv(arq), mods))
        except Exception as e:
            log.warning("  [%d/%d] %s — IGNORADO: %s", k, len(arquivos), arq.name, e)
        if k % 25 == 0 or k == len(arquivos):
            log.info("  processados %d/%d", k, len(arquivos))

    df = pd.DataFrame(linhas)
    df.to_csv(saida / "predicoes.csv", index=False)
    log.info("\nPredições gravadas em %s", saida / "predicoes.csv")

    metricas = {}

    # ---- Estágio 1 ----
    if df["pista_real"].notna().all():
        metricas["Estágio 1 — via"] = matriz_confusao(
            df["pista_real"].astype(int).tolist(), df["pista_pred"].astype(int).tolist(),
            PISTAS, "ESTÁGIO 1 — Classe da via (1=A … 4=D)", log)
        log.info("Confiança média do voto majoritário: %.1f %%",
                 df["pista_confianca"].mean() * 100)

    # ---- Estágio 2 ----
    if df["deg_real"].notna().all():
        nomes = [c for c in df.columns if c in mods["s2"] or c == "Só-assento"]
        for nome in nomes:
            cont = df[f"{nome} (contínuo)"]
#            Extrai dinamicamente todos os níveis presentes tanto no gabarito quanto na predição
            rotulos_dinamicos = sorted(list(set(df["deg_real"].astype(int)).union(set(df[nome].astype(int)))))
            
            m = matriz_confusao(df["deg_real"].astype(int).tolist(),
                                df[nome].astype(int).tolist(), rotulos_dinamicos,
                                f"ESTÁGIO 2 — {nome}", log, ", valores = % de saúde")
            m["erro_continuo_pp"] = float(np.abs(cont - df["deg_real"]).mean())
            log.info("  Erro da estimativa contínua: %.2f p.p.", m["erro_continuo_pp"])
            metricas[f"Estágio 2 — {nome}"] = m

        log.info("\n%s\n  RESUMO — Estágio 2 (pista predita pelo Estágio 1)\n%s",
                 "=" * 74, "=" * 74)
        cab = f"  {'modelo':<22}{'Acurácia':>10}{'±1 classe':>12}{'F1 macro':>10}{'Erro (p.p.)':>13}"
        log.info("%s\n  %s", cab, "-" * (len(cab) - 2))
        for nome in nomes:
            m = metricas[f"Estágio 2 — {nome}"]
            log.info("  %-22s%9.2f %%%11.2f %%%10.4f%13.2f",
                     nome, m["acuracia"], m["tol1"], m["f1_macro"], m["erro_continuo_pp"])
    else:
        log.info("\nTeste CEGO: sem gabarito de degradação — só as predições foram gravadas.")

    with open(saida / "metricas.json", "w") as f:
        json.dump(dict(entrada=str(pasta), n_arquivos=len(df),
                       gerado_em=str(datetime.now()), metricas=metricas), f, indent=2)
    log.info("\nMétricas em %s\nLog em %s", saida / "metricas.json", log_file)


if __name__ == "__main__":
    main()
