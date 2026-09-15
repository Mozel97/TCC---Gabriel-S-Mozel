"""
=============================================================================
ERRO POR CONDICAO — todos os metodos, por velocidade, grau e classe de via
=============================================================================
Campanha fatorial nova, com o simulador corrigido e sementes de via a partir
de 940 001, disjuntas de qualquer treino:

    4 vias x 11 velocidades (20 a 120 km/h, passo 10) x 11 graus (50 a 100 %,
    passo 5) = 484 simulacoes

Cinco das velocidades (30, 50, 70, 90, 110 km/h) e cinco dos graus (55, 65, 75,
85, 95 %) nao pertencem a grade de seis niveis do treino. A realizacao da via e
compartilhada entre os onze graus de cada par (via, velocidade) — o mesmo
delineamento emparelhado do trabalho.

Todos os metodos rodam em cascata: a classe da via que entra no Estagio 2 e a
predita, como em uso real.
  * cinco pelo `Python/Teste_Final.py`, sem nenhuma alteracao: Ridge MFCC e
    PINN MFCC (chassi + assento), Ridge estatistico, LSTM PhysicsAux e o
    so-assento treinado na grade (o da Tabela 10);
  * dois pelo `06_EXEMPLOS/diagnosticar.py`: o so-assento treinado com
    velocidade continua e o modelo generico;
  * um aqui mesmo: o Ridge MFCC de dois sensores treinado com velocidade
    continua (`Python/models/regressao_mfcc_vcont`), que o Teste_Final nao
    carrega. Recebe a classe da via predita pelo Estagio 1 do so-assento
    continuo — e a cascata mais proxima da que ele teria em uso.

Saida: 03_RESULTADOS/metricas/erro_por_condicao.csv — uma linha por simulacao
e metodo. As figuras saem de `Figuras_Erro_por_Condicao.py`.

Uso:  OMP_NUM_THREADS=1 python Erro_por_Condicao.py [--processos 4]   (~10 min)
=============================================================================
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
COD = AQUI.parent
FINAL = COD.parent
PYDIR = FINAL.parent / "Python"                        # onde vive o Teste_Final.py
for p in (COD / "simulacao", COD / "features", FINAL / "06_EXEMPLOS"):
    sys.path.insert(0, str(p))
import gerar_dataset_mfcc as gm
import diagnosticar as dg

VIAS = "ABCD"
VELOCIDADES = list(range(20, 121, 10))
SAUDES = list(range(50, 101, 5))
SEMENTE0 = 940_001
SAIDA = FINAL / "03_RESULTADOS" / "metricas" / "erro_por_condicao.csv"

METODOS_TF = {"Ridge MFCC": "Ridge MFCC (chassi + assento)",
              "PINN MFCC": "PINN MFCC (chassi + assento)",
              "Ridge estatístico": "Ridge estatístico",
              "LSTM PhysicsAux": "LSTM PhysicsAux",
              "Só-assento": "Só assento, grade (Tabela 10)"}
METODOS_DG = {"final": "Só assento, velocidade contínua",
              "generico": "Genérico (só assento)"}
RIDGE_VCONT = "Ridge MFCC, velocidade contínua (chassi + assento)"


def plano():
    casos, sid = [], 0
    for iv, via in enumerate(VIAS):
        for jv, vel in enumerate(VELOCIDADES):
            semente = SEMENTE0 + 100 * iv + jv          # uma via por (classe, velocidade)
            for s in SAUDES:
                sid += 1
                casos.append(dict(sid=sid, via=via, vel=float(vel), saude=s, semente=semente))
    return casos


def simular(c):
    a1, a8 = gm.simular(VIAS.index(c["via"]), c["vel"], c["saude"], c["semente"])
    return c["sid"], a1.astype(np.float32), a8.astype(np.float32)


def gravar_intercambio(pasta, c, a1, a8):
    """Grava em MODO CEGO (degNA): o Teste_Final monta a matriz de confusao
    sobre a grade de 10 p.p. e quebra com graus fora dela (55, 65...). O
    gabarito fica aqui, e o erro e calculado depois."""
    nome = f"sim_{c['sid']:03d}_pista{c['via']}_vel{int(c['vel']):03d}_degNA.csv"
    d = pd.DataFrame({"a1": a1, "a8": a8})
    d["vel_kmh"], d["pista"], d["deg_pct"], d["fs"] = c["vel"], c["via"], np.nan, 1000.0
    d.to_csv(pasta / nome, index=False, float_format="%.6e")
    return nome


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--processos", type=int, default=4)
    args = ap.parse_args()
    t0 = time.time()
    casos = plano()
    print(f"{len(casos)} simulacoes, {args.processos} processos", flush=True)
    cache = Path(tempfile.gettempdir()) / "erro_por_condicao_sinais.npz"
    if cache.exists():
        z = np.load(cache)
        sinais = {int(s): (a1, a8) for s, a1, a8 in zip(z["sid"], z["a1"], z["a8"])}
        print(f"sinais lidos do cache {cache}", flush=True)
    else:
        with Pool(args.processos) as pool:
            sinais = {sid: (a1, a8) for sid, a1, a8 in pool.imap_unordered(simular, casos, chunksize=4)}
        ids = sorted(sinais)
        np.savez(cache, sid=np.array(ids), a1=np.stack([sinais[i][0] for i in ids]),
                 a8=np.stack([sinais[i][1] for i in ids]))
        print(f"simulacoes prontas em {(time.time() - t0) / 60:.1f} min (cache em {cache})", flush=True)

    linhas = []
    base = lambda c: dict(via=c["via"], vel_kmh=c["vel"], saude_pct=c["saude"], sid=c["sid"])

    modelos = {k: dg.carregar_modelo(k) for k in METODOS_DG}
    for c in casos:
        a8 = sinais[c["sid"]][1].astype(float)
        for k, m in modelos.items():
            pista, conf, s = dg.prever(dg.atributos(a8, 1000.0, k), c["vel"], m)
            linhas.append(dict(base(c), metodo=METODOS_DG[k], predito=s,
                               via_predita=VIAS[pista - 1], confianca_via=conf))
    print(f"diagnosticar: {len(linhas)} predicoes", flush=True)

    # Ridge MFCC de dois sensores, velocidade continua: 40 MFCC na ordem do CSV
    # de treino (assento_j_mean, assento_j_std, chassi_j_mean, chassi_j_std),
    # velocidade, velocidade^2 e a via em one-hot, tudo padronizado
    d2 = PYDIR / "models" / "regressao_mfcc_vcont"
    reg, sc, ohe = (joblib.load(d2 / f) for f in ("ridge_mfcc.pkl", "scaler.pkl", "onehot_pista.pkl"))
    fp, hp = int(round(gm.FRAME_S * 1000)), int(round(gm.HOP_S * 1000))
    fb = gm.build_mel_filterbank(fp, 1000.0)
    for c in casos:
        a1, a8 = (np.asarray(x, float) for x in sinais[c["sid"]])
        ma = gm.mfcc_frames(a8, 1000.0, fb, fp, hp)
        mc = gm.mfcc_frames(a1, 1000.0, fb, fp, hp)
        x40 = [v for j in range(gm.N_MFCC)
               for v in (ma[:, j].mean(), ma[:, j].std(), mc[:, j].mean(), mc[:, j].std())]
        pista, conf, _ = dg.prever(dg.atributos(a8, 1000.0, "final"), c["vel"], modelos["final"])
        oh = ohe.transform(pd.DataFrame({"pista_cn": [pista]}))[0]
        X = np.hstack([x40, c["vel"], c["vel"] ** 2, oh]).reshape(1, -1)
        linhas.append(dict(base(c), metodo=RIDGE_VCONT, predito=float(reg.predict(sc.transform(X))[0]),
                           via_predita=VIAS[pista - 1], confianca_via=conf))
    print(f"Ridge MFCC continuo: {len(casos)} predicoes", flush=True)

    tmp = Path(tempfile.mkdtemp(prefix="erro_cond_"))
    try:
        for via in VIAS:
            pasta = tmp / via
            pasta.mkdir()
            por_nome = {}
            for c in (c for c in casos if c["via"] == via):
                por_nome[gravar_intercambio(pasta, c, *sinais[c["sid"]])] = c
            saida_tf = tmp / f"saida_{via}"
            r = subprocess.run([sys.executable, "Teste_Final.py", str(pasta), "--saida", str(saida_tf)],
                               cwd=PYDIR, capture_output=True, text=True)
            if not (saida_tf / "predicoes.csv").exists():
                print(r.stdout[-3000:], r.stderr[-3000:])
                raise SystemExit(f"Teste_Final falhou na via {via}")
            if r.returncode != 0:
                print(f"  [aviso] Teste_Final saiu com codigo {r.returncode} depois de gravar as predicoes",
                      flush=True)
            p = pd.read_csv(saida_tf / "predicoes.csv")
            for _, row in p.iterrows():
                c = por_nome[row["arquivo"]]
                for col, rot in METODOS_TF.items():
                    linhas.append(dict(base(c), metodo=rot, predito=float(row[f"{col} (contínuo)"]),
                                       via_predita=VIAS[int(row["pista_pred"]) - 1],
                                       confianca_via=float(row["pista_confianca"])))
            shutil.rmtree(pasta)
            print(f"Teste_Final via {via}: {len(p)} arquivos ({(time.time() - t0) / 60:.1f} min)", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    t = pd.DataFrame(linhas)
    t["erro_pp"] = (t.predito - t.saude_pct).abs()
    t["erro_sinal_pp"] = t.predito - t.saude_pct
    t["vel_na_grade"] = t.vel_kmh.isin([20, 40, 60, 80, 100, 120])
    t["saude_na_grade"] = t.saude_pct % 10 == 0
    t.to_csv(SAIDA, index=False, float_format="%.4f")
    print("\nerro medio [p.p.] por metodo")
    print(t.groupby("metodo").erro_pp.mean().sort_values().round(2).to_string())
    print(f"\n-> {SAIDA}   ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()
