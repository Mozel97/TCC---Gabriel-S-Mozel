"""
=============================================================================
TREINO GENERICO — SO COM DADOS DESTE TRABALHO
=============================================================================
Treina a cadeia de dois estagios do TCC — regressao logistica multinomial para
a classe da via, Ridge para a saude da suspensao — sobre a campanha gerada em
`gerar_campanha_generica.py`. Nenhuma simulacao do professor entra no ajuste.

Depois avalia em duas frentes:

  1. sementes de teste da propria campanha (perfis de via ineditos);
  2. os 840 arquivos do professor, que sao dados externos em todos os
     sentidos — outro simulador, outro passo de tempo, outra duracao, outras
     velocidades e graus de saude fora da grade de treino.

A segunda e a medida de genericidade que interessa para o objetivo do TCC.

Uso:  python treinar_generico.py
=============================================================================
"""
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.signal import resample_poly
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
import mfcc_generico as mg

CAMP = RAIZ / "Python" / "herbert" / "campanha_generica"
PROF = RAIZ / "HERBERT" / "VehicleSuspensionDamageClassification" / "dataset"
SAIDA = RAIZ / "Python" / "herbert" / "modelo_generico"
VEL_MIN = 45.0
_NOME = re.compile(r"road_([A-D])_speed_([0-9.eE+\-]+)kmh", re.IGNORECASE)

FATOR = {"damage_04pct_factor_0p96": 96.2066, "damage_08pct_factor_0p92": 92.4411,
         "damage_10pct_factor_0p90": 90.2002, "damage_11pct_factor_0p89": 88.8453,
         "damage_16pct_factor_0p84": 84.4177, "damage_17pct_factor_0p83": 82.5849,
         "damage_23pct_factor_0p77": 77.1431, "damage_24pct_factor_0p76": 75.7456,
         "damage_27pct_factor_0p73": 73.0359, "damage_34pct_factor_0p66": 65.7803,
         "damage_35pct_factor_0p65": 65.4913, "damage_39pct_factor_0p61": 61.4396,
         "damage_41pct_factor_0p59": 58.9758, "damage_45pct_factor_0p55": 54.8345}


def X1(d):
    return np.column_stack([d[mg.NOMES20].values, d.vel_kmh, d.vel_kmh ** 2])


def treinar(df, sementes_treino):
    tr = df[df.semente.isin(sementes_treino)]
    sc1 = StandardScaler().fit(X1(tr))
    clf = LogisticRegression(max_iter=8000).fit(sc1.transform(X1(tr)), tr.pista_cn)
    ohe = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]]).fit(tr[["pista_cn"]])
    X2tr = np.column_stack([X1(tr), ohe.transform(tr[["pista_cn"]])])
    sc2 = StandardScaler().fit(X2tr)
    reg = RidgeCV(alphas=np.logspace(-5, 2, 30)).fit(sc2.transform(X2tr), tr.deg_pct)
    return dict(clf=clf, sc1=sc1, reg=reg, sc2=sc2, ohe=ohe)


def prever(f20, vel, m):
    x1 = np.hstack([f20, vel, vel ** 2]).reshape(1, -1)
    pista = int(m["clf"].predict(m["sc1"].transform(x1))[0])
    x2 = np.hstack([x1.ravel(),
                    m["ohe"].transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)
    return pista, float(m["reg"].predict(m["sc2"].transform(x2))[0])


def ler_professor():
    linhas = []
    for pasta in sorted(PROF.glob("damage_*")):
        if not pasta.is_dir() or pasta.name not in FATOR:
            continue
        for csv in sorted(pasta.glob("seat_accel_*.csv")):
            mm = _NOME.search(csv.name)
            d = pd.read_csv(csv)
            t = d["time_s"].to_numpy(float)
            a = d["seat_vertical_acceleration_m_s2"].to_numpy(float)
            linhas.append(dict(pasta=pasta.name, pista_cn="ABCD".index(mm.group(1)) + 1,
                               vel_kmh=float(mm.group(2)), fs=1 / np.diff(t).mean(),
                               a8=a, deg_pct=FATOR[pasta.name]))
    return linhas


def avaliar_professor(m, dados, titulo):
    linhas = []
    for s in dados:
        f20, _ = mg.atributos20(s["a8"], s["fs"])
        pista, deg = prever(f20, s["vel_kmh"], m)
        linhas.append(dict(pasta=s["pasta"], vel_kmh=s["vel_kmh"],
                           pista_real=s["pista_cn"], pista_pred=pista,
                           deg_real=s["deg_pct"], deg_pred=deg,
                           erro=abs(deg - s["deg_pct"])))
    r = pd.DataFrame(linhas)
    c = r[r.vel_kmh >= VEL_MIN]
    print(f"\n  {titulo}")
    print(f"    todas as {len(r)} simulacoes      : erro {r.erro.mean():6.2f} p.p. | "
          f"via {100*(r.pista_real==r.pista_pred).mean():6.2f} %")
    print(f"    as {len(c)} com v >= {VEL_MIN:g} km/h   : erro {c.erro.mean():6.2f} p.p. | "
          f"via {100*(c.pista_real==c.pista_pred).mean():6.2f} % | "
          f"rho {c[['deg_real','deg_pred']].corr('spearman').iloc[0,1]:.4f}")
    print(f"    faixa predita                : {c.deg_pred.min():.1f} a {c.deg_pred.max():.1f} %")
    agg = c.groupby("pasta").agg(real=("deg_real", "first"), pred=("deg_pred", "mean"))
    agg["err"] = (agg.pred - agg.real).abs()
    print(f"    resposta agregada por pasta  : erro {agg.err.mean():6.2f} p.p. "
          f"(pior {agg.err.max():.2f})")
    return r, agg


def main():
    arqs = sorted(CAMP.glob("generica_seed*.csv"))
    if not arqs:
        raise SystemExit(f"campanha ausente — rode gerar_campanha_generica.py")
    df = pd.concat([pd.read_csv(p) for p in arqs], ignore_index=True)
    sem = sorted(df.semente.unique())
    tr_s, te_s = sem[:len(sem) * 3 // 4], sem[len(sem) * 3 // 4:]
    print(f"campanha propria: {len(df)} amostras de {df.groupby(['semente','pista_cn','vel_kmh','deg_pct']).ngroups} simulacoes")
    print(f"  treino {len(tr_s)} sementes | teste interno {len(te_s)} sementes")
    print(f"  fs de {df.fs.min():.0f} a {df.fs.max():.0f} Hz, duracao {df.duracao_s.min():.0f} a {df.duracao_s.max():.0f} s")

    dados_prof = ler_professor()
    print(f"\ndados externos do professor: {len(dados_prof)} simulacoes (nunca usadas no ajuste)")

    resultados = {}
    for rotulo, filtro in [("A — so a leitura limpa de 1000 Hz", df.vista == 0),
                           ("B — com aleatorizacao de dominio", df.vista >= 0)]:
        sub = df[filtro]
        m = treinar(sub, tr_s)
        te = sub[sub.semente.isin(te_s)]
        X2te = np.column_stack([X1(te), m["ohe"].transform(te[["pista_cn"]])])
        err_int = np.abs(m["reg"].predict(m["sc2"].transform(X2te)) - te.deg_pct).mean()
        acc_int = 100 * m["clf"].score(m["sc1"].transform(X1(te)), te.pista_cn)
        print(f"\n{'='*72}\n  TREINO {rotulo}  ({len(sub[sub.semente.isin(tr_s)])} amostras)")
        print(f"{'='*72}")
        print(f"  teste interno (vias ineditas): erro {err_int:.2f} p.p. | via {acc_int:.2f} %")
        r, agg = avaliar_professor(m, dados_prof, "nos dados do professor:")
        resultados[rotulo] = (m, r, agg)

    # o modelo entregue e o com aleatorizacao
    m = resultados["B — com aleatorizacao de dominio"][0]
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, obj in [("estagio1_pista", m["clf"]), ("estagio1_scaler", m["sc1"]),
                      ("estagio2_degradacao", m["reg"]), ("estagio2_scaler", m["sc2"]),
                      ("onehot_pista", m["ohe"])]:
        joblib.dump(obj, SAIDA / f"{nome}.pkl")
    print(f"\nmodelo gravado em {SAIDA}")
    return resultados


if __name__ == "__main__":
    main()
