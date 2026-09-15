"""
=============================================================================
ROBUSTEZ A TAXA DE AMOSTRAGEM E AO RUIDO DE SENSOR
=============================================================================
O mesmo sinal simulado e "lido" por aparelhos diferentes — taxas de 1000, 500
e 200 Hz, ruido branco de 0, 100 e 300 ug/raiz(Hz) — e diagnosticado pelos dois
modelos: o sistema final (extrator original, treinado a 1000 Hz sem ruido) e
o generico (extrator invariante, treinado com taxa, duracao e ruido sorteados).

Condicao: via B, 80 km/h, saude 85 e 65 %, tres realizacoes de via cada
(sementes 930 001 a 930 003, disjuntas de todo treino). O ruido de cada leitura
usa a semente da via, entao a tabela e reproduzivel.

Saida: 03_RESULTADOS/metricas/robustez_aquisicao.csv
Uso:   python Robustez_Aquisicao.py        (~1 min)
=============================================================================
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent
FINAL = COD.parent
for p in (COD / "simulacao", COD / "features", FINAL / "06_EXEMPLOS"):
    sys.path.insert(0, str(p))
import gerar_dataset_mfcc as gm
import diagnosticar as dg
import gerar_exemplos as ge

VIA, VEL = "B", 80.0
SAUDES = (85, 65)
SEMENTES = (930_001, 930_002, 930_003)
TAXAS = (1000, 500, 200)
RUIDOS = (0, 100, 300)


def main():
    modelos = {k: dg.carregar_modelo(k) for k in ("generico", "final")}
    sinais = {(s, sd): gm.simular("ABCD".index(VIA), VEL, s, sd)[1]
              for s in SAUDES for sd in SEMENTES}
    linhas = []
    for fs in TAXAS:
        for ruido in RUIDOS:
            for nome, m in modelos.items():
                erros, acertos = [], 0
                for (saude, sd), a8 in sinais.items():
                    x, fse = ge.como_celular(a8, fs, ruido, np.random.default_rng(sd))
                    pista, _, s = dg.prever(dg.atributos(x, fse, nome), VEL, m)
                    erros.append(abs(s - saude))
                    acertos += pista == "ABCD".index(VIA) + 1
                linhas.append(dict(modelo=nome, fs_hz=fs, ruido_ug_rtHz=ruido,
                                   erro_medio_pp=np.mean(erros), erro_max_pp=np.max(erros),
                                   acerto_via=acertos, n=len(erros)))
    t = pd.DataFrame(linhas)
    saida = FINAL / "03_RESULTADOS" / "metricas" / "robustez_aquisicao.csv"
    t.to_csv(saida, index=False, float_format="%.3f")
    print(t.pivot_table(index=["fs_hz", "ruido_ug_rtHz"], columns="modelo",
                        values=["erro_medio_pp", "erro_max_pp"]).round(2).to_string())
    print(f"\n-> {saida}")


if __name__ == "__main__":
    main()
