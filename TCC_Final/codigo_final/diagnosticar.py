"""
=============================================================================
DIAGNOSTICO DA SUSPENSAO A PARTIR DE UM UNICO ACELEROMETRO
=============================================================================
Le um CSV de simulacao com a aceleracao vertical do assento e responde a
classe de rugosidade da via e a saude da suspensao dianteira esquerda.

Como usar: edite CAMINHO logo abaixo e execute

    python diagnosticar.py

CAMINHO aceita um arquivo CSV ou uma pasta com vários. O formato esperado esta
descrito em leitura.py e no README.md.
=============================================================================
"""

# =============================================================================
# >>> INFORME AQUI O CAMINHO DO CSV DA SIMULACAO <<<
#
# Pode ser um arquivo ou uma pasta. Aceita caminho relativo a esta pasta ou
# caminho absoluto. Exemplos:
#
#     CAMINHO = "exemplos"
#     CAMINHO = "exemplos/ex3_pistaC_vel080_saude070.csv"
#     CAMINHO = "/home/usuario/minhas_simulacoes/ensaio_01.csv"
# =============================================================================

CAMINHO = "exemplos"

# Grava um CSV com uma linha por arquivo diagnosticado. Deixe None para nao gravar.
SAIDA_CSV = None

# =============================================================================

from pathlib import Path

import numpy as np
import pandas as pd

import leitura
import mfcc
from modelo_final import ModeloFinal

AQUI = Path(__file__).resolve().parent


def num(x, casas=2):
    """Numero no padrao brasileiro, com virgula decimal."""
    return f"{x:.{casas}f}".replace(".", ",")


def arquivos_de(caminho):
    p = Path(caminho)
    if not p.is_absolute():
        p = AQUI / p
    if p.is_file():
        return [p]
    if p.is_dir():
        csvs = sorted(c for c in p.glob("*.csv") if not c.name.startswith("_"))
        if not csvs:
            raise SystemExit(f"nenhum CSV em {p}")
        return csvs
    raise SystemExit(f"caminho nao encontrado: {p}")


def diagnosticar_um(csv, modelo):
    r = leitura.ler_csv(csv)
    sinal, fs = leitura.para_taxa_do_treino(r["sinal"], r["fs"])
    f20 = mfcc.atributos(sinal, fs)
    classe, letra, conf, saude = modelo.prever(f20, r["vel_kmh"])
    r.update(classe=classe, via_predita=letra, confianca=conf, saude_pct=saude,
             degradacao_pct=100.0 - saude, reamostrado=abs(r["fs"] - fs) > 0.5)
    r["erro_pp"] = (abs(saude - r["saude_gabarito"])
                    if r["saude_gabarito"] is not None else None)
    return r


def imprimir(r, modelo):
    print(f"\n{r['arquivo']}")
    print(f"  entrada     : {num(r['fs'], 1)} Hz | {num(r['duracao_s'], 1)} s | "
          f"{num(r['vel_kmh'], 1)} km/h"
          + ("  (reamostrado para 1000 Hz)" if r["reamostrado"] else ""))
    print(f"  via predita : {r['via_predita']}   "
          f"(confianca {num(100 * r['confianca'], 1)} %)"
          + (f"   gabarito {r['pista_gabarito']}"
             + ("  OK" if r["pista_gabarito"] == r["via_predita"] else "  DIVERGE")
             if r["pista_gabarito"] else ""))
    linha = (f"  SAUDE       : {num(r['saude_pct'], 1)} %"
             f"   ->   DEGRADACAO {num(r['degradacao_pct'], 1)} %")
    if r["saude_gabarito"] is not None:
        linha += (f"   gabarito {num(r['saude_gabarito'], 1)} %"
                  f"   (erro {num(r['erro_pp'])} p.p.)")
    else:
        linha += "   (sem gabarito: teste cego)"
    print(linha)
    for a in modelo.avisos(r["vel_kmh"], r["confianca"], r["saude_pct"]):
        print(f"  [atencao] {a}")


def main():
    modelo = ModeloFinal()
    csvs = arquivos_de(CAMINHO)

    print("=" * 72)
    print("  DIAGNOSTICO DA SUSPENSAO — assento, um unico acelerometro")
    print(f"  modelo : {modelo.origem}")
    print(f"  entrada: {CAMINHO}   ({len(csvs)} arquivo"
          f"{'s' if len(csvs) > 1 else ''})")
    print("=" * 72)

    linhas = []
    for c in csvs:
        try:
            r = diagnosticar_um(c, modelo)
        except Exception as e:
            print(f"\n{c.name}\n  [pulado] {e}")
            continue
        imprimir(r, modelo)
        linhas.append({k: r[k] for k in
                       ("arquivo", "fs", "duracao_s", "vel_kmh", "via_predita",
                        "confianca", "saude_pct", "degradacao_pct",
                        "pista_gabarito", "saude_gabarito", "erro_pp")})

    if not linhas:
        raise SystemExit("nenhum arquivo pode ser diagnosticado")

    t = pd.DataFrame(linhas)
    if len(t) > 1:
        com_gab = t.dropna(subset=["erro_pp"])
        print("\n" + "=" * 72)
        print(f"  {len(t)} registros | vias preditas: " + ", ".join(
            f"{k}={v}" for k, v in t.via_predita.value_counts().sort_index().items()))
        if len(com_gab):
            acertos_via = int((com_gab.pista_gabarito == com_gab.via_predita).sum())
            print(f"  classe de via     : {acertos_via} de {len(com_gab)} corretas")
            print(f"  erro medio        : {num(com_gab.erro_pp.mean())} p.p. "
                  f"em {len(com_gab)} registros com gabarito")
            print(f"  erro maximo       : {num(com_gab.erro_pp.max())} p.p.")
            dentro = int((com_gab.erro_pp <= 10).sum())
            print(f"  dentro de 10 p.p. : {dentro} de {len(com_gab)}")
        print("=" * 72)

    if SAIDA_CSV:
        destino = Path(SAIDA_CSV)
        if not destino.is_absolute():
            destino = AQUI / destino
        t.to_csv(destino, index=False)
        print(f"\ndetalhamento gravado em {destino}")


if __name__ == "__main__":
    main()
