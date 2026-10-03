"""
=============================================================================
EXPORTADOR DE CSV DE INTERCÂMBIO — TCC Gabriel S. Mozel
=============================================================================
Converte simulações `.npz` do projeto para o formato CSV de intercâmbio
(ver interop_csv.py), usado nas duas direções na troca com o professor.

Serve para dois propósitos:
  1. Gerar arquivos de EXEMPLO, para o professor ver exatamente o formato
     esperado e produzir os dele no mesmo padrão;
  2. Enviar simulações suas para ele testar no MATLAB dele.

Uso:
    python exportar_csv_intercambio.py <pasta_npz> <pasta_saida> [--n N] [--cego]

    --n N     exporta apenas N simulações (amostradas em toda a grade do DoE)
    --cego    omite o gabarito de degradação (deg = NA no nome, NaN na coluna)

Exemplos:
    # 12 simulações com gabarito, cobrindo as 4 pistas
    python exportar_csv_intercambio.py dados/resultados_fixedphase /tmp/exemplo --n 12

    # teste cego para o professor resolver
    python exportar_csv_intercambio.py dados/resultados_10 /tmp/cego --n 20 --cego
=============================================================================
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # 02-Scripts/Python
import caminhos as C
import interop_csv as ic


def exportar(pasta_npz, pasta_saida, n=None, cego=False):
    arquivos = sorted(Path(pasta_npz).glob("sim_*.npz"))
    if not arquivos:
        raise FileNotFoundError(f"nenhum .npz em {pasta_npz}")

    if n is not None and n < len(arquivos):
        # amostragem uniforme: cobre toda a grade pista × velocidade × degradação
        idx = np.linspace(0, len(arquivos) - 1, n).round().astype(int)
        arquivos = [arquivos[i] for i in dict.fromkeys(idx)]

    saida = Path(pasta_saida)
    saida.mkdir(parents=True, exist_ok=True)
    print(f"Exportando {len(arquivos)} simulações -> {saida}"
          f"{'  (TESTE CEGO)' if cego else ''}")

    escritos = []
    for p in arquivos:
        d = np.load(p)
        a1, a8 = d["at"][0, :], d["at"][7, :]          # chassi (DOF 1), assento (DOF 8)
        pista = str(d["pista"])
        deg = None if cego else int(d["deg_pct"])
        nome = ic.montar_nome(int(d["sim_id"]), pista, int(d["vel_kmh"]), deg)
        ic.salvar_csv(saida / nome, a1, a8, float(d["vel_kmh"]), pista,
                      deg_pct=deg, fs=float(d["fs"]))
        escritos.append(nome)

    tam = sum((saida / n_).stat().st_size for n_ in escritos) / 1e6
    print(f"OK — {len(escritos)} arquivos, {tam:.1f} MB no total "
          f"({tam/len(escritos)*1000:.0f} kB cada)")
    print(f"exemplo: {escritos[0]}")
    return escritos


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    ap.add_argument("pasta_npz")
    ap.add_argument("pasta_saida")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--cego", action="store_true")
    a = ap.parse_args()
    exportar(a.pasta_npz, a.pasta_saida, a.n, a.cego)
