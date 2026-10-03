"""
=============================================================================
VERIFICACAO DO PACOTE
=============================================================================
Confere tres coisas, sem argumentos de linha de comando:

  1. Que a predicao em numpy puro (modelo/parametros.json) reproduz, dentro da
     precisao de ponto flutuante, a predicao dos objetos scikit-learn
     originais (modelo/pickles_originais/). Se o scikit-learn nao estiver
     instalado, esta conferencia e apenas informada como nao executada; o
     pacote funciona sem ele.
  2. Que os seis exemplos produzem erro compativel com o relatado no
     relatorio para o conjunto de teste.
  3. Que as metricas em modelo/metricas_teste.json sao as que o relatorio cita.

    python verificar.py
=============================================================================
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

import leitura
import mfcc
from modelo_final import ModeloFinal

AQUI = Path(__file__).resolve().parent
EXEMPLOS = AQUI / "exemplos"
PICKLES = AQUI / "modelo" / "pickles_originais"

# valores citados no relatorio para o conjunto de teste (864 registros)
CITADO = {"erro_absoluto_medio_pp": 3.19, "r2": 0.949, "spearman": 0.979,
          "acerto_exato_pct": 82.52, "dentro_de_1_faixa_pct": 100.0,
          "estagio1_acuracia_pct": 100.0}


def cabecalho(t):
    print("\n" + "=" * 72)
    print(f"  {t}")
    print("=" * 72)


def parte1_numpy_contra_sklearn(modelo, casos):
    cabecalho("1. numpy puro contra os objetos scikit-learn originais")
    try:
        import warnings
        warnings.filterwarnings("ignore")
        import joblib
    except ImportError:
        print("  joblib/scikit-learn nao instalados: conferencia nao executada.")
        print("  O pacote nao precisa deles para funcionar.")
        return None

    try:
        clf = joblib.load(PICKLES / "estagio1_pista.pkl")
        sc1 = joblib.load(PICKLES / "estagio1_scaler.pkl")
        reg = joblib.load(PICKLES / "estagio2_degradacao.pkl")
        sc2 = joblib.load(PICKLES / "estagio2_scaler.pkl")
        ohe = joblib.load(PICKLES / "onehot_pista.pkl")
    except Exception as e:
        print(f"  pickles nao carregaram nesta versao do scikit-learn: {e}")
        print("  E exatamente por isso que a predicao do pacote usa numpy puro.")
        return None

    pior_saude = pior_proba = 0.0
    divergencias = 0
    for f20, vel, _ in casos:
        x1 = np.hstack([f20, vel, vel ** 2]).reshape(1, -1)
        proba = clf.predict_proba(sc1.transform(x1))[0]
        classe_sk = int(clf.classes_[proba.argmax()])
        x2 = np.hstack([x1.ravel(),
                        ohe.transform(pd.DataFrame({"pista_cn": [classe_sk]}))[0]]
                       ).reshape(1, -1)
        saude_sk = float(reg.predict(sc2.transform(x2))[0])

        classe_np, _, conf_np, saude_np = modelo.prever(f20, vel)
        if classe_np != classe_sk:
            divergencias += 1
        pior_saude = max(pior_saude, abs(saude_np - saude_sk))
        pior_proba = max(pior_proba, abs(conf_np - proba.max()))

    print(f"  classes divergentes        : {divergencias} de {len(casos)}")
    print(f"  maior diferenca na saude   : {pior_saude:.3e} p.p.")
    print(f"  maior diferenca na confianca: {pior_proba:.3e}")
    ok = divergencias == 0 and pior_saude < 1e-9 and pior_proba < 1e-9
    print(f"  -> {'IDENTICOS' if ok else 'DIVERGEM — investigar'}")
    return ok


def parte2_exemplos(modelo, casos, metadados):
    cabecalho("2. Erro nos exemplos fornecidos")
    linhas = []
    for (f20, vel, nome), md in zip(casos, metadados):
        classe, letra, conf, saude = modelo.prever(f20, vel)
        erro = (abs(saude - md["saude_gabarito"])
                if md["saude_gabarito"] is not None else np.nan)
        linhas.append(dict(arquivo=nome, via_pred=letra, via_gab=md["pista_gabarito"],
                           saude_pred=round(saude, 2),
                           saude_gab=md["saude_gabarito"], erro_pp=erro))
    t = pd.DataFrame(linhas)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(t.to_string(index=False))
    g = t.dropna(subset=["erro_pp"])
    print(f"\n  erro medio nos {len(g)} exemplos com gabarito: "
          f"{g.erro_pp.mean():.2f} p.p.   (maximo {g.erro_pp.max():.2f})")
    print(f"  erro medio no conjunto de teste do relatorio   : "
          f"{CITADO['erro_absoluto_medio_pp']:.2f} p.p. em 864 registros")
    acertos = int((g.via_pred == g.via_gab).sum())
    print(f"  classe de via: {acertos} de {len(g)} corretas")
    coerente = g.erro_pp.mean() <= 2 * CITADO["erro_absoluto_medio_pp"]
    print(f"  -> {'COERENTE com o relatorio' if coerente else 'ACIMA do esperado'}")
    return coerente


def parte3_metricas():
    cabecalho("3. Metricas do modelo contra os valores citados no relatorio")
    m = json.loads((AQUI / "modelo" / "metricas_teste.json").read_text(encoding="utf-8"))
    conf = [("erro absoluto medio (p.p.)", m["estagio2_teste"]["erro_absoluto_medio_pp"],
             CITADO["erro_absoluto_medio_pp"], 0.005),
            ("R2", m["estagio2_teste"]["r2"], CITADO["r2"], 0.0005),
            ("rho de Spearman", m["estagio2_teste"]["spearman"], CITADO["spearman"], 0.0005),
            ("acerto exato (%)", m["estagio2_teste"]["acerto_exato_pct"],
             CITADO["acerto_exato_pct"], 0.005),
            ("dentro de 1 faixa (%)", m["estagio2_teste"]["dentro_de_1_faixa_pct"],
             CITADO["dentro_de_1_faixa_pct"], 1e-9),
            ("acuracia do Estagio 1 (%)", m["estagio1_teste"]["acuracia_pct"],
             CITADO["estagio1_acuracia_pct"], 1e-9)]
    todas = True
    for nome, obtido, citado, tol in conf:
        ok = abs(obtido - citado) <= tol
        todas &= ok
        print(f"  {nome:<28} artefato {obtido:<20.6f} relatorio {citado:<8} "
              f"{'OK' if ok else 'DIVERGE'}")
    print(f"\n  modelo gerado em {m['gerado_em']}")
    print(f"  -> {'TODAS CONFEREM' if todas else 'HA DIVERGENCIA'}")
    return todas


def main():
    modelo = ModeloFinal()
    csvs = sorted(c for c in EXEMPLOS.glob("*.csv") if not c.name.startswith("_"))
    if not csvs:
        raise SystemExit(f"nenhum exemplo em {EXEMPLOS}")

    casos, metadados = [], []
    for c in csvs:
        r = leitura.ler_csv(c)
        sinal, fs = leitura.para_taxa_do_treino(r["sinal"], r["fs"])
        casos.append((mfcc.atributos(sinal, fs), r["vel_kmh"], c.name))
        metadados.append(r)

    r1 = parte1_numpy_contra_sklearn(modelo, casos)
    r2 = parte2_exemplos(modelo, casos, metadados)
    r3 = parte3_metricas()

    cabecalho("RESUMO")
    print(f"  numpy contra scikit-learn : "
          f"{'identicos' if r1 else ('nao executado' if r1 is None else 'DIVERGEM')}")
    print(f"  exemplos                  : {'coerentes' if r2 else 'ACIMA do esperado'}")
    print(f"  metricas contra relatorio : {'conferem' if r3 else 'DIVERGEM'}")
    print()


if __name__ == "__main__":
    main()
