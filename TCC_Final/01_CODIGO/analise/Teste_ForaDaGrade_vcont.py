"""
=============================================================================
FORA DA GRADE, COM OS MODELOS DEFINITIVOS (VELOCIDADE CONTINUA)
=============================================================================
Mede o sistema final (so assento) e a configuracao de referencia (chassi +
assento), ambos treinados na campanha de velocidades continuas, sobre 432
simulacoes com graus de saude ausentes do treino (55, 63, 73, 81, 88 e 95 %)
e velocidades tambem sorteadas continuamente — fora da grade nos dois eixos.

Os dois usam a mesma cascata: a classe da via e predita pelo Estagio 1 do
sistema final e so essa predicao alimenta o Estagio 2, como em
Erro_por_Condicao.py.

Entrada:  Python/dados/mfcc_offgrid_vcont/*.csv  (sementes 8000 a 8200,
          geradas por Python/herbert/gerar_campanha_vcont.py)
Modelos:  03_RESULTADOS/modelos_treinados/so_assento_mfcc_vcont  (final)
          03_RESULTADOS/modelos_treinados/regressao_mfcc_vcont    (referencia)
Saida:    03_RESULTADOS/metricas/teste_fora_da_grade_vcont.csv
Uso:      python Teste_ForaDaGrade_vcont.py      (segundos)
=============================================================================
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent
FINAL = COD.parent
PYDIR = FINAL.parent / "Python"
for p in (COD / "simulacao", COD / "features", FINAL / "06_EXEMPLOS"):
    sys.path.insert(0, str(p))
import diagnosticar as dg

MT = FINAL / "03_RESULTADOS" / "modelos_treinados"
N_MFCC = 10


def main():
    df = pd.concat([pd.read_csv(p) for p in sorted((PYDIR / "dados" / "mfcc_offgrid_vcont").glob("*.csv"))],
                   ignore_index=True)
    final = dg.carregar_modelo("final")
    d2 = MT / "regressao_mfcc_vcont"
    reg, sc, ohe = (joblib.load(d2 / f) for f in ("ridge_mfcc.pkl", "scaler.pkl", "onehot_pista.pkl"))
    cols20 = [f"mfcc_assento_{j}_{s}" for j in range(N_MFCC) for s in ("mean", "std")]
    cols40 = [f"mfcc_{sen}_{j}_{s}" for j in range(N_MFCC)
              for sen in ("assento", "chassi") for s in ("mean", "std")]

    pred_f, pred_r, pista_ok = [], [], []
    for _, r in df.iterrows():
        v = float(r.vel_kmh)
        pista, _, s = dg.prever(r[cols20].to_numpy(float), v, final)
        oh = ohe.transform(pd.DataFrame({"pista_cn": [pista]}))[0]
        X = np.hstack([r[cols40].to_numpy(float), v, v ** 2, oh]).reshape(1, -1)
        pred_f.append(s)
        pred_r.append(float(reg.predict(sc.transform(X))[0]))
        pista_ok.append(pista == int(r.pista_cn))
    df["final"], df["referencia"], df["pista_ok"] = pred_f, pred_r, pista_ok
    df["erro_final"] = (df.final - df.deg_pct).abs()
    df["erro_referencia"] = (df.referencia - df.deg_pct).abs()

    t = df.groupby("deg_pct").agg(final=("final", "mean"), erro_final=("erro_final", "mean"),
                                  referencia=("referencia", "mean"),
                                  erro_referencia=("erro_referencia", "mean")).reset_index()
    tot = dict(deg_pct="TOTAL", final=np.nan, erro_final=df.erro_final.mean(), referencia=np.nan,
               erro_referencia=df.erro_referencia.mean())
    t = pd.concat([t, pd.DataFrame([tot])], ignore_index=True)
    saida = FINAL / "03_RESULTADOS" / "metricas" / "teste_fora_da_grade_vcont.csv"
    t.to_csv(saida, index=False, float_format="%.4f")
    print(t.round(2).to_string(index=False))
    print(f"\n{len(df)} simulacoes; acerto da via {100 * np.mean(pista_ok):.2f} %; "
          f"valores distintos: final {df.final.round(6).nunique()}, referencia {df.referencia.round(6).nunique()}")
    print(f"-> {saida}")


if __name__ == "__main__":
    main()
