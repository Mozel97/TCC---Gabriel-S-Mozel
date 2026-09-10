"""
=============================================================================
DA PARA RECONSTRUIR O MFCC DO CHASSI A PARTIR DO ASSENTO?
=============================================================================
O modelo de referencia usa 46 atributos: 20 coeficientes MFCC do assento,
20 do chassi, a velocidade, seu quadrado e a classe da via. Os arquivos
enviados trazem apenas o assento. A pergunta e se os 20 do chassi podem ser
estimados a partir dos 20 do assento.

Ha um limite teorico antes de qualquer experimento. Uma estimativa
\\hat{a}_1 = f(a_8) e funcao apenas de a_8, entao nao carrega nenhuma
informacao que a_8 ja nao contenha. Alimentar o modelo de referencia com
atributos reconstruidos nao pode, por principio, superar um modelo treinado
diretamente sobre o assento — no maximo iguala, e na pratica perde, porque o
modelo de referencia foi ajustado sobre o chassi verdadeiro e passa a operar
fora da distribuicao em que foi treinado.

Este script mede as duas coisas:
  1. quao bem o MFCC do chassi e reconstruivel a partir do assento;
  2. quanto erro a cadeia completa acumula ao usar a reconstrucao.

Ha ainda a razao fisica de a reconstrucao ser imperfeita. Pela linha 8 da
matriz de rigidez, o assento (GL 8) se acopla ao chassi por `ka` mas tambem a
pelve do ocupante (GL 9) por `k9`. A equacao de movimento do assento tem,
portanto, duas incognitas — o chassi e a pelve — e uma equacao. O sistema tem
ainda quatro entradas independentes, uma por roda, de modo que a razao entre
dois sinais de saida nao e uma funcao de transferencia fixa.

Uso:  python reconstruir_chassi.py
=============================================================================
"""
import glob
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import StandardScaler

RAIZ = Path(__file__).resolve().parents[2]
CAMP = RAIZ / "TCC_Final" / "02_DADOS" / "processados" / "features_mfcc" / "campanha_C_mfcc"
MOD_REF = RAIZ / "Python" / "models" / "regressao_mfcc"
MOD_ASSENTO = RAIZ / "Python" / "models" / "so_assento_mfcc"

ASSENTO = [f"mfcc_assento_{j}_{s}" for j in range(10) for s in ("mean", "std")]
CHASSI = [f"mfcc_chassi_{j}_{s}" for j in range(10) for s in ("mean", "std")]


def carregar():
    df = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(str(CAMP / "*.csv")))],
                   ignore_index=True)
    sem = sorted(df.seed_base.unique())
    n = len(sem)
    return (df[df.seed_base.isin(sem[:int(n*.6)])],
            df[df.seed_base.isin(sem[int(n*.8):])])


def main():
    tr, te = carregar()
    print(f"campanha C: treino {len(tr)} sims | teste {len(te)} sims "
          f"(perfis de via ineditos)\n")

    # ---------------- 1. reconstruir o chassi a partir do assento -----------
    Xtr = np.column_stack([tr[ASSENTO].values, tr.vel_kmh, tr.vel_kmh**2])
    Xte = np.column_stack([te[ASSENTO].values, te.vel_kmh, te.vel_kmh**2])
    sc = StandardScaler().fit(Xtr)
    rec = RidgeCV(alphas=np.logspace(-4, 3, 30)).fit(sc.transform(Xtr), tr[CHASSI].values)
    pred = rec.predict(sc.transform(Xte))
    real = te[CHASSI].values

    print("=" * 74)
    print("  1. QUAO BEM O CHASSI E RECONSTRUIVEL A PARTIR DO ASSENTO")
    print("=" * 74)
    print(f"  {'coeficiente':<26}{'R2':>9}{'desvio real':>14}{'erro RMS':>12}")
    r2s = []
    for i, c in enumerate(CHASSI):
        ss_res = ((real[:, i]-pred[:, i])**2).sum()
        ss_tot = ((real[:, i]-real[:, i].mean())**2).sum()
        r2 = 1 - ss_res/ss_tot
        r2s.append(r2)
        if c.endswith("_mean") and int(c.split("_")[2]) < 5:
            print(f"  {c:<26}{r2:9.4f}{real[:,i].std():14.4f}"
                  f"{np.sqrt(((real[:,i]-pred[:,i])**2).mean()):12.4f}")
    print(f"  {'...':<26}")
    print(f"  {'R2 medio dos 20':<26}{np.mean(r2s):9.4f}")
    print(f"  {'pior coeficiente':<26}{min(r2s):9.4f}  ({CHASSI[int(np.argmin(r2s))]})")

    # ---------------- 2. a cadeia completa com o chassi reconstruido --------
    print("\n" + "=" * 74)
    print("  2. ERRO NA DEGRADACAO — modelo de referencia com chassi reconstruido")
    print("=" * 74)
    ref = dict(reg=joblib.load(MOD_REF / "ridge_mfcc.pkl"),
               sc=joblib.load(MOD_REF / "scaler.pkl"))

    # reaproveita a montagem do proprio pipeline, para nao errar a ordem
    sys.path.insert(0, str(RAIZ / "Python"))
    from sklearn.preprocessing import OneHotEncoder
    cols_mfcc = [c for c in te.columns if c.startswith("mfcc_")]
    ohe = joblib.load(MOD_REF / "onehot_pista.pkl")

    def monta(df):
        oh = ohe.transform(df[["pista_cn"]])
        return np.hstack([df[cols_mfcc].values, df[["vel_kmh"]].values,
                          df[["vel_kmh"]].values ** 2, oh])

    vel = te.vel_kmh.values
    y = te.deg_pct.values
    te_rec = te.copy()
    te_rec[CHASSI] = pred                     # so o chassi vira reconstrucao
    X_real, X_rec = monta(te), monta(te_rec)

    e_real = np.abs(ref["reg"].predict(ref["sc"].transform(X_real)) - y).mean()
    e_rec = np.abs(ref["reg"].predict(ref["sc"].transform(X_rec)) - y).mean()

    sa = dict(clf=joblib.load(MOD_ASSENTO / "estagio1_pista.pkl"),
              sc1=joblib.load(MOD_ASSENTO / "estagio1_scaler.pkl"),
              reg=joblib.load(MOD_ASSENTO / "estagio2_degradacao.pkl"),
              sc2=joblib.load(MOD_ASSENTO / "estagio2_scaler.pkl"),
              ohe=joblib.load(MOD_ASSENTO / "onehot_pista.pkl"))
    X1 = np.column_stack([te[ASSENTO].values, vel, vel**2])
    pista = sa["clf"].predict(sa["sc1"].transform(X1))
    X2 = np.column_stack([X1, sa["ohe"].transform(pd.DataFrame({"pista_cn": pista}))])
    e_sa = np.abs(sa["reg"].predict(sa["sc2"].transform(X2)) - y).mean()

    print(f"  {'referencia, chassi VERDADEIRO':<46}{e_real:8.2f} p.p.")
    print(f"  {'so-assento (nao usa chassi nenhum)':<46}{e_sa:8.2f} p.p.")
    print(f"  {'referencia, chassi RECONSTRUIDO do assento':<46}{e_rec:8.2f} p.p.")
    print(f"\n  a reconstrucao {'PIORA' if e_rec > e_sa else 'melhora'} em relacao a"
          f" simplesmente usar o modelo so-assento: {e_rec-e_sa:+.2f} p.p.")


if __name__ == "__main__":
    main()
