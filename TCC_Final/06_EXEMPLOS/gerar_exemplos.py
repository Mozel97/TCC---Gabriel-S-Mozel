"""
=============================================================================
GERA AS ENTRADAS DOS EXEMPLOS
=============================================================================
Todas as entradas de 06_EXEMPLOS saem do simulador corrigido (DoE_Simulacoes.py,
com Kv e m13 conferidos contra Carro_biod.m) e de sementes de via a partir de
910 001, disjuntas de qualquer campanha de treino. Rodar de novo reproduz os
mesmos arquivos, bit a bit.

O "celular" dos exemplos 3 e 5 e simulado como na campanha generica: ruido
branco de sensor com densidade dada em ug/raiz(Hz), somado ao sinal de 1000 Hz,
depois reamostragem para a taxa do aparelho.

Grava tambem `_manifesto_gerado.csv`, com as condicoes de cada arquivo —
inclusive a resposta do teste cego, entao nao abra antes de tentar o exemplo 5.

Uso:  python gerar_exemplos.py              (~1 min)
=============================================================================
"""
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent / "01_CODIGO"
sys.path.insert(0, str(COD / "simulacao"))
sys.path.insert(0, str(COD / "features"))
import gerar_dataset_mfcc as gm

G = 9.81
FS_SIM = 1000.0
SEMENTE0 = 910_001

# (pasta, formato, fs do aparelho, duracao s, ruido ug/raizHz, saude %, [(via, km/h), ...])
EXEMPLOS = [
    ("ex1_arquivo_unico", "celular", 1000, 30, 0, 85,
     [("B", 70.0)]),
    ("ex2_pasta_veiculo/damage_30pct_factor_0p70", "celular", 1000, 30, 0, 70,
     [("A", 55.0), ("B", 68.0), ("C", 81.0), ("D", 94.0), ("B", 107.0), ("C", 116.0)]),
    ("ex3_celular_ruidoso/damage_15pct_factor_0p85", "celular", 200, 20, 300, 85,
     [("B", 62.0), ("C", 77.0), ("B", 93.0), ("C", 104.0)]),
    ("ex4_formato_tcc", "tcc", 1000, 30, 0, 60,
     [("C", 80.0)]),
    ("ex4_formato_tcc", "tcc_cego", 1000, 30, 0, 90,
     [("B", 100.0)]),
    ("ex5_teste_cego/veiculo_misterioso", "celular", 500, 25, 150, 63,
     [("A", 58.0), ("B", 71.0), ("C", 86.0), ("B", 99.0), ("D", 112.0)]),
]


def como_celular(a8, fs_alvo, ruido_ug, rng):
    x = np.asarray(a8, float).copy()
    if ruido_ug > 0:
        sigma = ruido_ug * 1e-6 * G * np.sqrt(FS_SIM / 2)   # densidade -> desvio na banda
        x = x + rng.normal(0.0, sigma, len(x))
    if fs_alvo == FS_SIM:
        return x, FS_SIM
    fr = Fraction(fs_alvo / FS_SIM).limit_denominator(1000)
    return resample_poly(x, fr.numerator, fr.denominator), FS_SIM * fr.numerator / fr.denominator


def main():
    semente = SEMENTE0
    manifesto = []
    for pasta, formato, fs, dur, ruido, saude, casos in EXEMPLOS:
        destino = AQUI / pasta
        destino.mkdir(parents=True, exist_ok=True)
        for via, vel in casos:
            rng = np.random.default_rng(semente)
            a1, a8 = gm.simular("ABCD".index(via), vel, saude, semente)
            n = int(round(dur * FS_SIM))
            a1, a8 = a1[:n], a8[:n]
            if formato == "celular":
                x, fs_ef = como_celular(a8, fs, ruido, rng)
                nome = f"seat_accel_road_{via}_speed_{vel:.6e}kmh.csv"
                pd.DataFrame({"time_s": np.arange(len(x)) / fs_ef,
                              "seat_vertical_acceleration_m_s2": x}
                             ).to_csv(destino / nome, index=False, float_format="%.6e")
            else:
                cego = formato == "tcc_cego"
                fs_ef = FS_SIM
                nome = (f"sim_{semente - SEMENTE0 + 1:03d}_pista{via}_vel{vel:03.0f}_"
                        + ("degNA" if cego else f"deg{saude:03d}") + ".csv")
                d = pd.DataFrame({"a1": a1, "a8": a8})
                d["vel_kmh"], d["pista"], d["fs"] = vel, via, fs_ef
                d["deg_pct"] = np.nan if cego else float(saude)
                d[["a1", "a8", "vel_kmh", "pista", "deg_pct", "fs"]].to_csv(
                    destino / nome, index=False, float_format="%.6e")
            manifesto.append(dict(arquivo=f"{pasta}/{nome}", formato=formato, via=via,
                                  vel_kmh=vel, saude_pct=saude, semente_via=semente,
                                  fs_hz=fs_ef, duracao_s=dur, ruido_ug_rtHz=ruido))
            print(f"  {pasta}/{nome}")
            semente += 1
    pd.DataFrame(manifesto).to_csv(AQUI / "_manifesto_gerado.csv", index=False)
    print(f"\n{len(manifesto)} arquivos; condicoes em _manifesto_gerado.csv")


if __name__ == "__main__":
    main()
