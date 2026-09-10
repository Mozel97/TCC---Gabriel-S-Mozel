"""
=============================================================================
RETREINO NA PARAMETRIZACAO DO PROFESSOR E AVALIACAO NOS DADOS DELE
=============================================================================
Mesma arquitetura do sistema final do TCC — Estagio 1 por regressao logistica
multinomial sobre 22 atributos, Estagio 2 por Ridge sobre 26 —, porem treinada
na campanha gerada com o passo de tempo, a duracao e o Kv do professor.

Treino:  Python/herbert/campanha/  (12 sementes, 2016 simulacoes)
Teste:   os 840 arquivos dele, ja convertidos.

O alvo do treino e a grade de 6 niveis do TCC (50 a 100 %); o teste pede 14
valores continuos que nao estao nessa grade. E, portanto, tambem um teste de
interpolacao fora da grade.
=============================================================================
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
import interop_csv as io_csv
import gerar_dataset_mfcc as gm

CAMP = RAIZ / "Python" / "herbert" / "campanha"
CONV = RAIZ / "Python" / "herbert" / "convertido"
SAIDA = RAIZ / "Python" / "herbert" / "modelo_dominio_herbert"

COLS = [f"mfcc_assento_{j}_{s}" for j in range(10) for s in ("mean", "std")]


def mfcc20(a8, fs):
    fp = int(round(gm.FRAME_S * fs)); hp = fp // 2
    fb = gm.build_mel_filterbank(fp, fs)
    mf = gm.mfcc_frames(np.asarray(a8, float), fs, fb, fp, hp)
    return np.array([v for j in range(gm.N_MFCC)
                     for v in (mf[:, j].mean(), mf[:, j].std())])


def main():
    df = pd.concat([pd.read_csv(p) for p in sorted(CAMP.glob("*.csv"))], ignore_index=True)
    sem = sorted(df.semente.unique())
    tr, va = df[df.semente.isin(sem[:9])], df[df.semente.isin(sem[9:])]
    print(f"campanha: {len(df)} sims | treino {len(tr)} ({len(sem[:9])} sementes) "
          f"| validacao {len(va)} ({len(sem[9:])} sementes)\n")

    def X1(d): return np.column_stack([d[COLS].values, d.vel_kmh, d.vel_kmh**2])

    sc1 = StandardScaler().fit(X1(tr))
    clf = LogisticRegression(max_iter=5000, C=1.0).fit(sc1.transform(X1(tr)), tr.pista_cn)
    print(f"Estagio 1 (via): treino {100*clf.score(sc1.transform(X1(tr)), tr.pista_cn):.2f} % "
          f"| validacao {100*clf.score(sc1.transform(X1(va)), va.pista_cn):.2f} %")

    ohe = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]]).fit(tr[["pista_cn"]])
    def X2(d): return np.column_stack([X1(d), ohe.transform(d[["pista_cn"]])])
    sc2 = StandardScaler().fit(X2(tr))
    reg = RidgeCV(alphas=np.logspace(-4, 2, 25)).fit(sc2.transform(X2(tr)), tr.deg_pct)
    err_va = np.abs(reg.predict(sc2.transform(X2(va))) - va.deg_pct).mean()
    print(f"Estagio 2 (saude): alpha={reg.alpha_:.4g} | erro na validacao {err_va:.2f} p.p.")

    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, obj in [("estagio1_pista", clf), ("estagio1_scaler", sc1),
                      ("estagio2_degradacao", reg), ("estagio2_scaler", sc2),
                      ("onehot_pista", ohe)]:
        joblib.dump(obj, SAIDA / f"{nome}.pkl")

    # ---------------- avaliacao nos dados do professor ----------------
    print(f"\n{'='*72}\n  AVALIACAO NOS 840 ARQUIVOS DO PROFESSOR\n{'='*72}")
    linhas = []
    for p in sorted(CONV.glob("herbert_*.csv")):
        sim = io_csv.carregar_csv(p)
        f20 = mfcc20(sim["a8"], sim["fs"])
        x1 = np.hstack([f20, sim["vel_kmh"], sim["vel_kmh"]**2]).reshape(1, -1)
        pista = int(clf.predict(sc1.transform(x1))[0])
        x2 = np.hstack([x1.ravel(), ohe.transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)
        deg = float(reg.predict(sc2.transform(x2))[0])
        linhas.append(dict(vel_kmh=sim["vel_kmh"], pista_real=sim["pista_cn"],
                           pista_pred=pista, deg_real=sim["deg_pct"], deg_pred=deg,
                           erro=abs(deg - sim["deg_pct"])))
    r = pd.DataFrame(linhas)
    r.to_csv(RAIZ / "Python" / "herbert" / "predicoes_dominio_herbert.csv", index=False)

    print(f"  Estagio 1 — acuracia da via : {100*(r.pista_real==r.pista_pred).mean():.2f} %")
    print(f"  Estagio 2 — erro absoluto medio : {r.erro.mean():.2f} p.p.")
    print(f"              mediana             : {r.erro.median():.2f} p.p.")
    print(f"              percentil 90        : {r.erro.quantile(.9):.2f} p.p.")
    print(f"              Spearman            : {r[['deg_real','deg_pred']].corr('spearman').iloc[0,1]:.4f}")
    print(f"              faixa predita       : {r.deg_pred.min():.1f} a {r.deg_pred.max():.1f} %")
    print(f"\n  por faixa de velocidade:")
    r["fv"] = pd.cut(r.vel_kmh, [20, 40, 60, 80, 100, 120])
    for v, g in r.groupby("fv", observed=True):
        print(f"    {str(v):>14}: n={len(g):4d}  erro {g.erro.mean():6.2f} p.p.")
    print(f"\n  por nivel real de saude:")
    for v, g in r.groupby("deg_real"):
        print(f"    {v:6.2f} %: n={len(g):3d}  predito {g.deg_pred.mean():6.2f}  "
              f"erro {g.erro.mean():5.2f} p.p.")
    return r


if __name__ == "__main__":
    main()
