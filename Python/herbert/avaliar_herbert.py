"""
=============================================================================
AVALIACAO DO SISTEMA SO-ASSENTO SOBRE O DATASET DO PROFESSOR
=============================================================================
Roda a cadeia de sensor unico (Estagio 1: classe da via; Estagio 2: saude da
suspensao) sobre os arquivos ja convertidos, e reporta o ERRO CONTINUO em
pontos percentuais.

O alvo do professor e continuo (14 fatores sorteados em [0,5, 1,0]), e nao os
6 niveis da grade de treino. Por isso NAO se discretiza a saida: a metrica e o
erro absoluto medio da estimativa continua, a mesma reportada no TCC.

Uso:  python avaliar_herbert.py [pasta_convertida]
=============================================================================
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
import interop_csv as io_csv
import gerar_dataset_mfcc as gm

CONV = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "Python" / "herbert" / "convertido"
MODELOS = RAIZ / "TCC_Final" / "03_RESULTADOS" / "modelos_treinados" / "so_assento_mfcc"


def carregar_modelos():
    return dict(clf=joblib.load(MODELOS / "estagio1_pista.pkl"),
                sc1=joblib.load(MODELOS / "estagio1_scaler.pkl"),
                reg=joblib.load(MODELOS / "estagio2_degradacao.pkl"),
                sc2=joblib.load(MODELOS / "estagio2_scaler.pkl"),
                ohe=joblib.load(MODELOS / "onehot_pista.pkl"))


def mfcc20(a8, fs):
    fp = int(round(gm.FRAME_S * fs)); hp = fp // 2
    if len(a8) < fp:
        raise ValueError(f"sinal curto: {len(a8)} < {fp}")
    fb = gm.build_mel_filterbank(fp, fs)
    mf = gm.mfcc_frames(np.asarray(a8, float), fs, fb, fp, hp)
    f20 = []
    for j in range(gm.N_MFCC):
        f20 += [mf[:, j].mean(), mf[:, j].std()]
    return np.array(f20), len(mf)


def avaliar():
    mods = carregar_modelos()
    arquivos = sorted(CONV.glob("herbert_*.csv"))
    if not arquivos:
        raise SystemExit(f"nada em {CONV} — rode converter_herbert.py antes")
    print(f"{len(arquivos)} simulacoes em {CONV}\n")

    linhas = []
    for i, p in enumerate(arquivos, 1):
        sim = io_csv.carregar_csv(p)
        f20, nq = mfcc20(sim["a8"], sim["fs"])
        x1 = np.hstack([f20, [sim["vel_kmh"]], [sim["vel_kmh"] ** 2]]).reshape(1, -1)
        pista_pred = int(mods["clf"].predict(mods["sc1"].transform(x1))[0])
        x2 = np.hstack([x1.ravel(), mods["ohe"].transform([[pista_pred]])[0]]).reshape(1, -1)
        deg_pred = float(mods["reg"].predict(mods["sc2"].transform(x2))[0])
        linhas.append(dict(arquivo=p.name, pista_real=sim["pista_cn"],
                           pista_pred=pista_pred, vel_kmh=sim["vel_kmh"],
                           deg_real=sim["deg_pct"], deg_pred=deg_pred,
                           erro=abs(deg_pred - sim["deg_pct"]), n_quadros=nq,
                           mfcc0=f20[0]))
        if i % 200 == 0:
            print(f"  {i}/{len(arquivos)}")

    df = pd.DataFrame(linhas)
    df.to_csv(CONV.parent / "predicoes_herbert.csv", index=False)

    print("\n" + "=" * 74)
    print("  ESTAGIO 1 — classe da via")
    print("=" * 74)
    acc = (df.pista_real == df.pista_pred).mean() * 100
    print(f"  Acuracia: {acc:.2f} %   ({(df.pista_real==df.pista_pred).sum()}/{len(df)})")
    cm = pd.crosstab(df.pista_real, df.pista_pred, dropna=False)
    cm.index = [f"real {'ABCD'[i-1]}" for i in cm.index]
    cm.columns = [f"pred {'ABCD'[i-1]}" for i in cm.columns]
    print(cm.to_string())

    print("\n" + "=" * 74)
    print("  ESTAGIO 2 — saude da suspensao (estimativa continua)")
    print("=" * 74)
    print(f"  Erro absoluto medio : {df.erro.mean():8.2f} p.p.")
    print(f"  Mediana             : {df.erro.median():8.2f} p.p.")
    print(f"  Percentil 90        : {df.erro.quantile(.9):8.2f} p.p.")
    print(f"  Vies medio          : {(df.deg_pred-df.deg_real).mean():+8.2f} p.p.")
    print(f"  Faixa predita       : {df.deg_pred.min():.1f} a {df.deg_pred.max():.1f} %")
    print(f"  Faixa real          : {df.deg_real.min():.1f} a {df.deg_real.max():.1f} %")
    rho = df[["deg_real", "deg_pred"]].corr(method="spearman").iloc[0, 1]
    r2 = 1 - ((df.deg_pred-df.deg_real)**2).sum() / ((df.deg_real-df.deg_real.mean())**2).sum()
    print(f"  Spearman            : {rho:8.4f}")
    print(f"  R2                  : {r2:8.4f}")

    print("\n  por nivel de saude:")
    print(f"  {'real':>7} {'n':>5} {'pred medio':>11} {'erro':>8} {'desvio':>8}")
    for v, g in df.groupby("deg_real"):
        print(f"  {v:7.2f} {len(g):5d} {g.deg_pred.mean():11.2f} "
              f"{g.erro.mean():8.2f} {g.deg_pred.std():8.2f}")

    print("\n  por pista (real):")
    for v, g in df.groupby("pista_real"):
        print(f"    {'ABCD'[v-1]}: n={len(g):4d}  erro {g.erro.mean():6.2f} p.p.  "
              f"pista acertada {100*(g.pista_real==g.pista_pred).mean():6.2f} %")

    print("\n  por faixa de velocidade:")
    df["faixa_v"] = pd.cut(df.vel_kmh, [20, 40, 60, 80, 100, 120])
    for v, g in df.groupby("faixa_v", observed=True):
        print(f"    {str(v):>14}: n={len(g):4d}  erro {g.erro.mean():6.2f} p.p.")
    return df


if __name__ == "__main__":
    avaliar()
