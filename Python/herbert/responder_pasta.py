"""
=============================================================================
RESPONDER A DEGRADACAO DE UMA PASTA DE SIMULACOES DO PROFESSOR
=============================================================================
Recebe uma pasta no formato dele — CSVs com `time_s` e
`seat_vertical_acceleration_m_s2`, velocidade no nome do arquivo — e responde
o grau de degradacao da suspensao.

    python responder_pasta.py <pasta> [--todas] [--calibrar a,b]

Por padrao usa apenas os arquivos com velocidade >= 45 km/h. Abaixo disso o
passo de tempo do gerador dele (dt = 1/(10*v*nmax)) da menos de 2,8 pontos por
periodo do modo de 114 Hz do modelo biodinamico, e a aceleracao do assento sai
numericamente distorcida. Use --todas para incluir esses arquivos assim mesmo.

O modelo e o do TCC, retreinado na parametrizacao dele
(Python/herbert/modelo_dominio_herbert/). Resta um vies sistematico de cerca de
3 p.p., que some com uma reta de calibracao ajustada em 2 ou 3 pastas de
referencia com gabarito conhecido — ver --calibrar.
=============================================================================
"""
import argparse
import re
import sys
from fractions import Fraction
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
import mfcc_generico as mg

# Modelo generico: treinado SO com simulacoes deste trabalho, com atributos
# invariantes a taxa de amostragem e aleatorizacao de dominio na aquisicao.
# Use --modelo dominio para o ajustado na parametrizacao do professor.
MODELOS = {
    "generico": RAIZ / "Python" / "herbert" / "modelo_generico",
    "dominio":  RAIZ / "Python" / "herbert" / "modelo_dominio_herbert",
}
VEL_MIN_CONFIAVEL = 45.0
_NOME = re.compile(r"speed_([0-9.eE+\-]+)kmh", re.IGNORECASE)


def carregar_modelo(qual="generico"):
    d = MODELOS[qual]
    if not d.exists():
        raise SystemExit(f"modelo ausente em {d}\n"
                         f"rode antes: python treinar_generico.py")
    return dict(clf=joblib.load(d / "estagio1_pista.pkl"),
                sc1=joblib.load(d / "estagio1_scaler.pkl"),
                reg=joblib.load(d / "estagio2_degradacao.pkl"),
                sc2=joblib.load(d / "estagio2_scaler.pkl"),
                ohe=joblib.load(d / "onehot_pista.pkl"))


def prever(csv: Path, m: dict):
    d = pd.read_csv(csv)
    col_t = "time_s" if "time_s" in d else d.columns[0]
    col_a = ("seat_vertical_acceleration_m_s2"
             if "seat_vertical_acceleration_m_s2" in d else d.columns[1])
    t = d[col_t].to_numpy(float)
    a = d[col_a].to_numpy(float)
    fs = 1.0 / np.diff(t).mean()

    mm = _NOME.search(csv.name)
    if not mm:
        raise ValueError(f"{csv.name}: velocidade nao encontrada no nome")
    vel = float(mm.group(1))

    # o extrator e invariante a taxa de amostragem: nao precisa reamostrar
    f20, _ = mg.atributos20(a, fs)

    x1 = np.hstack([f20, vel, vel ** 2]).reshape(1, -1)
    pista = int(m["clf"].predict(m["sc1"].transform(x1))[0])
    x2 = np.hstack([x1.ravel(),
                    m["ohe"].transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)
    saude = float(m["reg"].predict(m["sc2"].transform(x2))[0])
    return vel, pista, saude, fs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("alvo", help="um arquivo CSV ou uma pasta com varios")
    ap.add_argument("--todas", action="store_true",
                    help="inclui arquivos abaixo de 45 km/h (menos confiaveis)")
    ap.add_argument("--calibrar", metavar="a,b",
                    help="aplica saude = a*predito + b")
    ap.add_argument("--modelo", choices=sorted(MODELOS), default="generico",
                    help="generico (padrao) ou dominio")
    args = ap.parse_args()

    alvo = Path(args.alvo)
    if alvo.is_file():
        csvs, pasta, arquivo_unico = [alvo], alvo.parent, True
    else:
        csvs, pasta, arquivo_unico = sorted(alvo.glob("*.csv")), alvo, False
        csvs = [c for c in csvs if c.name != "resposta_degradacao.csv"]
    if not csvs:
        raise SystemExit(f"nenhum CSV em {alvo}")
    m = carregar_modelo(args.modelo)

    linhas = []
    for c in csvs:
        try:
            vel, pista, saude, fs = prever(c, m)
        except Exception as e:
            print(f"  [pulado] {c.name}: {e}")
            continue
        linhas.append(dict(arquivo=c.name, vel_kmh=vel, pista="ABCD"[pista - 1],
                           fs_orig=fs, saude=saude))
    r = pd.DataFrame(linhas)

    if args.calibrar:
        a, b = (float(x) for x in args.calibrar.split(","))
        r["saude"] = a * r.saude + b

    # com um arquivo so nao ha o que descartar: responde e avisa
    usados = r if (args.todas or arquivo_unico) else r[r.vel_kmh >= VEL_MIN_CONFIAVEL]
    desc = len(r) - len(usados)

    if arquivo_unico:
        print(f"\narquivo: {r.arquivo.iloc[0]}")
        print(f"  velocidade {r.vel_kmh.iloc[0]:.2f} km/h | "
              f"fs original {r.fs_orig.iloc[0]:.1f} Hz | "
              f"via predita {r.pista.iloc[0]}")
    else:
        print(f"\npasta: {pasta.name}")
        print(f"  {len(r)} simulacoes lidas"
              + (f", {desc} descartadas por velocidade < {VEL_MIN_CONFIAVEL:g} km/h"
                 if desc else ""))
    if usados.empty:
        raise SystemExit("  nenhuma simulacao utilizavel — use --todas por sua conta e risco")

    if (usados.vel_kmh < VEL_MIN_CONFIAVEL).any():
        n_lentas = int((usados.vel_kmh < VEL_MIN_CONFIAVEL).sum())
        print(f"\n  [ATENCAO] {n_lentas} simulacao(oes) abaixo de {VEL_MIN_CONFIAVEL:g} km/h.")
        print(f"  Nessa faixa o passo de tempo do gerador (dt = 1/(10*v*nmax)) da menos de")
        print(f"  2,8 pontos por periodo do modo de 114 Hz do modelo biodinamico, e a")
        print(f"  aceleracao do assento sai numericamente distorcida. O erro tipico sobe de")
        print(f"  ~3,6 p.p. para ~8,5 p.p. Trate o resultado como indicativo.")
    print(f"  velocidade: {usados.vel_kmh.min():.1f} a {usados.vel_kmh.max():.1f} km/h")
    print(f"  classes de via preditas: "
          + ", ".join(f"{k}={v}" for k, v in usados.pista.value_counts().sort_index().items()))

    s = usados.saude
    if len(s) == 1:
        print(f"\n  SAUDE DA SUSPENSAO : {s.iloc[0]:6.2f} %")
        print(f"  DEGRADACAO         : {100-s.iloc[0]:6.2f} %")
        print(f"  incerteza tipica de uma simulacao isolada: +/- 3,6 p.p. acima de "
              f"{VEL_MIN_CONFIAVEL:g} km/h")
    else:
        print(f"\n  SAUDE DA SUSPENSAO : {s.mean():6.2f} %   "
              f"(desvio {s.std():.2f}, mediana {s.median():.2f})")
        print(f"  DEGRADACAO         : {100-s.mean():6.2f} %")
        print(f"  intervalo de 95 %  : {100-s.mean()-1.96*s.std()/np.sqrt(len(s)):.2f} "
              f"a {100-s.mean()+1.96*s.std()/np.sqrt(len(s)):.2f} %")

    esperado = re.search(r"damage_(\d+)pct", pasta.name)
    if esperado:
        alvo = float(esperado.group(1))
        print(f"\n  (nome da pasta indica {alvo:.0f} % — "
              f"diferenca {abs(100-s.mean()-alvo):.2f} p.p.)")

    if arquivo_unico:
        return
    saida = pasta / "resposta_degradacao.csv"
    try:
        r.to_csv(saida, index=False)
        print(f"\n  detalhamento por arquivo em {saida}")
    except OSError:
        pass


if __name__ == "__main__":
    main()
