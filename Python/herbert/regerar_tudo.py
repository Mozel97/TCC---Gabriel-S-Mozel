"""
=============================================================================
REGERACAO COMPLETA APOS AS CORRECOES EM DoE_Simulacoes.py
=============================================================================
Correcoes aplicadas na fonte, conferidas contra Carro_biod.m:

    linha 141 — Kv passa a usar k3*w/k4*w (era c3*w/c4*w)
    linha 113 — m13 = 32,697 (era 62,697), fechando os ~90 kg do biodinamico

A aceleracao do assento muda ~15 % em RMS, entao todas as campanhas e todos os
modelos precisam ser refeitos.

Ordem: primeiro as campanhas de MFCC, que sustentam o sistema final e os
numeros de destaque do texto; depois as de sinal bruto, que ocupam disco e
alimentam os modelos ja excluidos da validacao externa.

Uso:
    python regerar_tudo.py [etapas]      etapas: C DEF G B A  (default: todas)
=============================================================================
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PY = str(RAIZ / "Python" / ".venv" / "bin" / "python3")
PYDIR = RAIZ / "Python"
DADOS = RAIZ / "TCC_Final" / "02_DADOS"
MFCC = DADOS / "processados" / "features_mfcc"
N_PROC = 4

ENV = {**os.environ, "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}


def msg(t):
    print(f"[{time.strftime('%H:%M:%S')}] {t}", flush=True)


def em_paralelo(args_por_tarefa, script):
    """Roda `script` uma vez por lista de argumentos, N_PROC de cada vez."""
    fila = list(args_por_tarefa)
    ativos, feitos, total = [], 0, len(fila)
    while fila or ativos:
        while fila and len(ativos) < N_PROC:
            a = fila.pop(0)
            p = subprocess.Popen([PY, script, *map(str, a)], cwd=PYDIR, env=ENV,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            ativos.append((p, a))
        time.sleep(2)
        for p, a in list(ativos):
            if p.poll() is not None:
                ativos.remove((p, a))
                feitos += 1
                if p.returncode != 0:
                    err = p.stderr.read().decode()[-400:]
                    msg(f"    FALHOU {a}: {err}")
                else:
                    msg(f"    {feitos}/{total} concluidas  (seed {a[0]})")


def campanha_C():
    msg("--- CAMPANHA C — MFCC, grade de 10 p.p. (30 rodadas x 144 = 4320 sims)")
    for p in (PYDIR / "dados" / "mfcc").glob("*.csv"):
        p.unlink()
    em_paralelo([(1000 + i * 100, i) for i in range(30)], "gerar_dataset_mfcc.py")
    msg(f"    -> {len(list((MFCC/'campanha_C_mfcc').glob('*.csv')))} arquivos")


def campanha_DEF():
    msg("--- CAMPANHAS D/E/F — grade de 5 p.p., quadros de 5/10/15 s (30 x 264 = 7920 sims)")
    msg("    os tres quadros saem da MESMA passada de simulacao")
    for sub in ("mfcc_5pp", "mfcc_5pp_f5", "mfcc_5pp_f10", "mfcc_5pp_f15"):
        d = PYDIR / "dados" / sub
        if d.exists():
            for p in d.glob("*.csv"):
                p.unlink()
    em_paralelo([(5000 + i * 100, 100 + i, 5, "5,10,15") for i in range(30)],
                "gerar_dataset_mfcc.py")
    # a campanha D e o quadro de 5 s; o link `mfcc_5pp` aponta para ela
    orig = PYDIR / "dados" / "mfcc_5pp_f5"
    dest = MFCC / "campanha_D_mfcc_5pp"
    dest.mkdir(parents=True, exist_ok=True)
    for p in sorted(orig.glob("*.csv")):
        shutil.copy2(p, dest / p.name)
    for nome, d in (("D", "campanha_D_mfcc_5pp"), ("E", "campanha_E_mfcc_5pp_quadro10s"),
                    ("F", "campanha_F_mfcc_5pp_quadro15s")):
        msg(f"    campanha {nome} -> {len(list((MFCC/d).glob('*.csv')))} arquivos")


def campanha_G():
    msg("--- CAMPANHA G — graus fora da grade: 55, 63, 73, 81, 88 e 95 % (3 x 144 = 432 sims)")
    d = PYDIR / "dados" / "mfcc_offgrid"
    d.mkdir(parents=True, exist_ok=True)
    for p in d.glob("*.csv"):
        p.unlink()
    driver = PYDIR / "herbert" / "_driver_offgrid.py"
    driver.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n"
        "import DoE_Simulacoes as doe\n"
        "doe.degradacoes = [95, 88, 81, 73, 63, 55]\n"
        "import gerar_dataset_mfcc as gm\n"
        "raiz = Path(gm.__file__).resolve().parent / 'dados'\n"
        "gm.gerar(int(sys.argv[1]), int(sys.argv[2]),\n"
        "         {gm.FRAME_S: raiz / 'mfcc_offgrid'}, [gm.FRAME_S])\n")
    em_paralelo([(8000, 900), (8100, 901), (8200, 902)], str(driver))
    msg(f"    -> {len(list(d.glob('*.csv')))} arquivos")


def campanha_B():
    msg("--- CAMPANHA B — fase fixa por (via, velocidade), seed 700 (144 sims)")
    driver = PYDIR / "herbert" / "_driver_doe.py"
    driver.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n"
        "import DoE_Simulacoes as doe\n"
        "doe.run_doe(sys.argv[1], seed_base=int(sys.argv[2]),\n"
        "            seed_group_size=int(sys.argv[3]))\n")
    alvo = DADOS / "brutos" / "campanha_B_fase_fixa" / "seed_700"
    if alvo.exists():
        shutil.rmtree(alvo)
    em_paralelo([(str(alvo), 700, 6)], str(driver))
    msg(f"    -> {len(list(alvo.glob('*.npz')))} simulacoes")


def campanha_A():
    msg("--- CAMPANHA A — fase variavel, 11 sementes x 144 = 1584 sims (~23 GB)")
    driver = PYDIR / "herbert" / "_driver_doe.py"
    base = DADOS / "brutos" / "campanha_A_fase_variavel"
    seeds = [10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
    # apaga cada semente logo antes de regera-la, para o disco nao dobrar
    tarefas = []
    for s in seeds:
        d = base / f"seed_{s}"
        if d.exists():
            shutil.rmtree(d)
        tarefas.append((str(d), s, 1))
    em_paralelo(tarefas, str(driver))
    for s in seeds:
        n = len(list((base / f"seed_{s}").glob("*.npz")))
        msg(f"    seed_{s} -> {n} simulacoes")


ETAPAS = {"C": campanha_C, "DEF": campanha_DEF, "G": campanha_G,
          "B": campanha_B, "A": campanha_A}

if __name__ == "__main__":
    pedidas = sys.argv[1:] or ["C", "DEF", "G", "B", "A"]
    t0 = time.time()
    msg("=== regeracao apos as correcoes de Kv (linha 141) e m13 (linha 113) ===")
    for e in pedidas:
        if e not in ETAPAS:
            msg(f"etapa desconhecida: {e}")
            continue
        te = time.time()
        ETAPAS[e]()
        msg(f"    etapa {e} em {(time.time()-te)/60:.1f} min "
            f"(total {(time.time()-t0)/60:.1f} min)\n")
    msg(f"=== concluido em {(time.time()-t0)/60:.1f} min ===")
