"""
=============================================================================
VALIDACAO 2 REEXECUTADA — CADEIA COMPLETA A PARTIR DO SINAL BRUTO
=============================================================================
Refaz a validacao da Secao 5.8.1 com os modelos definitivos, sobre as mesmas 48
condicoes da execucao original de 03/09 (sim_001, 004, 007, ... da campanha B,
fase fixa, semente 700), agora regeradas pelo simulador corrigido em 10/09.

A execucao original nao incluiu o sistema de sensor unico e seus arquivos de
entrada se perderam (estavam em /tmp). Aqui a entrada e reconstruida de forma
deterministica: os 48 arquivos do formato de intercambio sao exportados de
02_DADOS/brutos/campanha_B_fase_fixa/seed_700 (copia identica de
Python/dados/resultados_fixedphase) com `exportar_csv_intercambio.py --n 48`,
a mesma chamada da execucao original, e os nomes sao conferidos contra
metricas/teste_final_predicoes.csv.

Cada arquivo entra so com a1, a8, a velocidade e a taxa de amostragem; a via e
o grau de saude servem apenas para as metricas. Tres modelos:
    final       so assento, velocidades continuas — o sistema do trabalho
    referencia  chassi + assento, velocidades continuas; via predita pelo
                Estagio 1 do sistema final, como em Erro_por_Condicao.py
    generico    so assento, extrator invariante e treino com ruido (5.8.3)

As vias de teste (sementes 701 a 724) sao disjuntas das de treino dos modelos
definitivos (1001 a 3924).

Saidas: 03_RESULTADOS/metricas/validacao2_reexecucao_metricas.json
        03_RESULTADOS/metricas/validacao2_reexecucao_predicoes.csv
Uso:    python Validacao2_Reexecucao.py [pasta_com_os_48_csv]   (segundos)
=============================================================================
"""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, r2_score

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent
FINAL = COD.parent
PYDIR = FINAL.parent / "Python"
for p in (COD / "simulacao", COD / "features", FINAL / "06_EXEMPLOS", PYDIR):
    sys.path.insert(0, str(p))
import diagnosticar as dg
import gerar_dataset_mfcc as gm

MET = FINAL / "03_RESULTADOS" / "metricas"
MT = FINAL / "03_RESULTADOS" / "modelos_treinados"
NIVEIS = np.arange(50, 101, 10)
VIAS = "ABCD"


def entrada():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    import exportar_csv_intercambio as ex
    origem = FINAL / "02_DADOS" / "brutos" / "campanha_B_fase_fixa" / "seed_700"
    if not origem.exists():
        origem = PYDIR / "dados" / "resultados_fixedphase"
    pasta = Path(tempfile.mkdtemp(prefix="validacao2_"))
    ex.exportar(origem, pasta, n=48)
    return pasta


def ler_intercambio(caminho):
    """Formato compacto de intercambio: metadados na 2a linha de comentario."""
    with open(caminho) as f:
        f.readline()
        meta = dict(kv.split("=") for kv in f.readline().lstrip("# ").strip().split(","))
    return meta, pd.read_csv(caminho, comment="#")


def para_faixa(cont):
    return NIVEIS[np.argmin(np.abs(NIVEIS[:, None] - np.asarray(cont)[None, :]), axis=0)]


def metricas(y, cont, via_ok):
    y, cont = np.asarray(y, float), np.asarray(cont, float)
    faixa = para_faixa(cont)
    return dict(n=int(len(y)), acerto_via=float(np.mean(via_ok) * 100),
                erro_pp=float(np.abs(cont - y).mean()), r2=float(r2_score(y, cont)),
                spearman=float(spearmanr(y, cont).statistic),
                exato=float(accuracy_score(y.astype(int), faixa) * 100),
                dentro_1_faixa=float((np.abs(faixa - y) <= 10).mean() * 100),
                f1_macro=float(f1_score(y.astype(int), faixa, average="macro", zero_division=0)),
                valores_distintos=int(np.unique(np.round(cont, 6)).size),
                cm=confusion_matrix(y.astype(int), faixa, labels=NIVEIS).tolist())


def main():
    pasta = entrada()
    csvs = sorted(pasta.glob("sim_*.csv"))
    ref_nomes = sorted(pd.read_csv(MET / "teste_final_predicoes.csv")["arquivo"])
    if [c.name for c in csvs] != ref_nomes:
        sys.exit("os arquivos de entrada nao sao as 48 condicoes da execucao original")

    mods = {k: dg.carregar_modelo(k) for k in ("final", "generico")}
    d2 = MT / "regressao_mfcc_vcont"
    reg, sc, ohe = (joblib.load(d2 / f) for f in ("ridge_mfcc.pkl", "scaler.pkl", "onehot_pista.pkl"))

    linhas = []
    for c in csvs:
        meta, d = ler_intercambio(c)
        a1, a8 = d["a1"].to_numpy(float), d["a8"].to_numpy(float)
        vel, fs = float(meta["vel_kmh"]), float(meta["fs"])
        via, saude = VIAS.index(meta["pista"]) + 1, float(meta["deg_pct"])
        lin = dict(arquivo=c.name, vel_kmh=vel, via_real=via, saude_real=saude)
        for k, m in mods.items():
            p, conf, s = dg.prever(dg.atributos(a8, fs, k), vel, m)
            lin.update({f"via_{k}": p, f"conf_via_{k}": conf, k: s})
        fp, hp = int(round(gm.FRAME_S * fs)), int(round(gm.HOP_S * fs))
        fb = gm.build_mel_filterbank(fp, fs)
        ma, mc = gm.mfcc_frames(a8, fs, fb, fp, hp), gm.mfcc_frames(a1, fs, fb, fp, hp)
        x40 = [v for j in range(gm.N_MFCC)
               for v in (ma[:, j].mean(), ma[:, j].std(), mc[:, j].mean(), mc[:, j].std())]
        oh = ohe.transform(pd.DataFrame({"pista_cn": [lin["via_final"]]}))[0]
        X = np.hstack([x40, vel, vel ** 2, oh]).reshape(1, -1)
        lin["referencia"] = float(reg.predict(sc.transform(X))[0])
        linhas.append(lin)

    t = pd.DataFrame(linhas)
    via_final_ok = t.via_final == t.via_real
    res = dict(gerado_em=str(datetime.now()), entrada=str(pasta), n_arquivos=len(t),
               origem="campanha B, fase fixa, semente 700, regerada em 10/09 (02_DADOS/brutos/campanha_B_fase_fixa/seed_700)",
               modelos={"final": metricas(t.saude_real, t.final, via_final_ok),
                        "referencia": metricas(t.saude_real, t.referencia, via_final_ok),
                        "generico": metricas(t.saude_real, t.generico, t.via_generico == t.via_real)},
               estagio1_final_cm=confusion_matrix(t.via_real, t.via_final, labels=[1, 2, 3, 4]).tolist(),
               confianca_media_via_final=float(t.conf_via_final.mean() * 100))
    t.to_csv(MET / "validacao2_reexecucao_predicoes.csv", index=False, float_format="%.4f")
    (MET / "validacao2_reexecucao_metricas.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))

    print(f"{len(t)} arquivos de {pasta}")
    print(f"Estagio 1 do final: {via_final_ok.mean() * 100:.2f} % "
          f"(confianca media {res['confianca_media_via_final']:.1f} %)")
    for k, m in res["modelos"].items():
        print(f"  {k:10s} erro {m['erro_pp']:5.2f} p.p. | exato {m['exato']:6.2f} % | "
              f"+-1 {m['dentro_1_faixa']:6.2f} % | F1 {m['f1_macro']:.3f} | R2 {m['r2']:.3f} | "
              f"rho {m['spearman']:.3f} | via {m['acerto_via']:.1f} % | distintos {m['valores_distintos']}")


if __name__ == "__main__":
    main()
