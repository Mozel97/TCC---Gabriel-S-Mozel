"""
=============================================================================
VIES DO SISTEMA FINAL POR NIVEL DE SAUDE (CONJUNTO DE TESTE)
=============================================================================
Reaplica o sistema final (so assento, velocidades continuas) ao conjunto de
teste de 864 simulacoes (sementes 3400 a 3900) e grava, por nivel de saude, a
estimativa media, o desvio padrao, o vies e o maior erro absoluto. Sustenta a
frase da Secao 5.5 do texto em LaTeX sobre o extremo superior da faixa
(estimativa media de 96,8 % no nivel de 100 %).

Confere o erro absoluto medio total contra o resultados.json do modelo
(3,19 p.p.): se divergir, o script para.

Entrada:  Python/dados/mfcc_vcont/mfcc_seed3400.csv ... mfcc_seed3900.csv
Modelo:   Python/models/so_assento_mfcc_vcont
Saida:    03_RESULTADOS/metricas/vies_por_nivel_vcont.csv
Uso:      python Vies_por_Nivel.py      (segundos)
=============================================================================
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
FINAL = AQUI.parents[1]
PYDIR = FINAL.parent / "Python"
MOD = PYDIR / "models" / "so_assento_mfcc_vcont"
MET = FINAL / "03_RESULTADOS" / "metricas"

df = pd.concat([pd.read_csv(PYDIR / "dados" / "mfcc_vcont" / f"mfcc_seed{s}.csv")
                for s in range(3400, 4000, 100)], ignore_index=True)
ass = [c for c in df.columns if c.startswith("mfcc_assento")]
x1 = np.hstack([df[ass].values, df[["vel_kmh"]].values, df[["vel_kmh"]].values ** 2])
pista = joblib.load(MOD / "estagio1_pista.pkl").predict(
    joblib.load(MOD / "estagio1_scaler.pkl").transform(x1))
x2 = np.hstack([x1, joblib.load(MOD / "onehot_pista.pkl").transform(pista.reshape(-1, 1))])
df["pred"] = joblib.load(MOD / "estagio2_degradacao.pkl").predict(
    joblib.load(MOD / "estagio2_scaler.pkl").transform(x2))
df["erro"] = (df.pred - df.deg_pct).abs()

ref = json.loads((MET / "so_assento_mfcc_vcont.json").read_text())
mae_ref = ref["estagio2"]["Teste — pista predita (cascata)"]["mae_continuo"]
if abs(df.erro.mean() - mae_ref) > 1e-6:
    sys.exit(f"erro medio {df.erro.mean():.4f} difere do registrado ({mae_ref:.4f})")

t = df.groupby("deg_pct").agg(n=("pred", "size"), estimativa_media=("pred", "mean"),
                              desvio=("pred", "std"), erro_max=("erro", "max"))
t["vies"] = t.estimativa_media - t.index
t.round(3).to_csv(MET / "vies_por_nivel_vcont.csv")
print(f"{len(df)} registros | acerto da via {np.mean(pista == df.pista_cn) * 100:.2f} % | "
      f"erro medio {df.erro.mean():.4f} p.p. | maior erro {df.erro.max():.2f} p.p. | "
      f"ate 10 p.p.: {(df.erro <= 10).mean() * 100:.2f} %")
print(t.round(2).to_string())
