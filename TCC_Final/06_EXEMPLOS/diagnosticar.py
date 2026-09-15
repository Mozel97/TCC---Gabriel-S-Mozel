"""
=============================================================================
DIAGNOSTICAR — saude da suspensao a partir da aceleracao do assento
=============================================================================
Recebe um arquivo CSV, ou uma pasta de arquivos, com a aceleracao vertical do
assento e responde a classe da via e a saude da suspensao, pela cadeia de dois
estagios do TCC. Nao precisa do chassi, de treino nem de configuracao.

    python diagnosticar.py <arquivo.csv | pasta> [opcoes]

Formatos aceitos, reconhecidos pelas colunas:
  celular  time_s, seat_vertical_acceleration_m_s2
           velocidade no nome (..._speed_<v>kmh.csv) ou em --vel
  TCC      a8, vel_kmh, fs  e, opcionais, a1, pista, deg_pct
           (formato de intercambio, ver 05_INTERCAMBIO/README.md)

Modelos (--modelo):
  generico  padrao. Extrator invariante a taxa de amostragem e treino com
            ruido de sensor, taxa e duracao sorteados. Aceita qualquer taxa
            entre ~150 e 1000 Hz e registros a partir de ~12 s.
  final     o sistema final do relatorio (Tabela 10 e Secao 5.5.1), treinado
            a 1000 Hz com o extrator original. Outras taxas sao reamostradas
            para 1000 Hz antes da extracao.

Outras opcoes:
  --vel KMH        velocidade, quando nao estiver no nome nem nas colunas
  --calibrar a,b   aplica saude = a*predita + b (reta de calibracao)
  --saida ARQ.csv  onde gravar o detalhamento por arquivo; para pastas o
                   padrao e <pasta>_resposta_degradacao.csv, AO LADO da pasta,
                   para nao misturar a resposta com os arquivos de entrada

A classe da via e a saude sao sempre PREDITAS. As colunas `pista` e `deg_pct`,
e os graus indicados no nome do arquivo ou da pasta, servem so para mostrar o
erro — nunca entram no modelo.
=============================================================================
"""
import argparse
import re
import sys
import warnings
from fractions import Fraction
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.signal import resample_poly

AQUI = Path(__file__).resolve().parent
FINAL = AQUI.parent                                   # TCC_Final
COD = FINAL / "01_CODIGO"
sys.path.insert(0, str(COD / "simulacao"))
sys.path.insert(0, str(COD / "features"))
import gerar_dataset_mfcc as gm                        # extrator do sistema final
import mfcc_generico as mg                             # extrator invariante

warnings.filterwarnings("ignore", message=".*InconsistentVersion.*")

TREINADOS = FINAL / "03_RESULTADOS" / "modelos_treinados"
MODELOS = {"generico": TREINADOS / "modelo_generico",
           "final": TREINADOS / "so_assento_mfcc_vcont"}
# faixa de velocidade efetivamente coberta pelo treino de cada modelo; fora
# dela o modelo extrapola (ver o efeito de borda da Secao 5.6.3)
FAIXA_VEL = {"generico": (20.0, 120.0), "final": (20.5, 119.5)}
DURACAO_MIN_S = 7.5                                   # dois quadros de 5 s

_SPEED = re.compile(r"speed_([0-9.eE+\-]+?)kmh", re.I)
_VEL = re.compile(r"_vel(\d+(?:\.\d+)?)", re.I)
_DEG = re.compile(r"_deg(\d+(?:\.\d+)?)", re.I)
_FATOR = re.compile(r"factor_(\d)p(\d+)", re.I)
_DANO = re.compile(r"damage_(\d+(?:\.\d+)?)pct", re.I)
_PISTA = re.compile(r"(?:road_|pista)([A-D])(?:_|\b)", re.I)


def carregar_modelo(qual):
    d = MODELOS[qual]
    if not d.exists():
        raise SystemExit(f"modelo ausente em {d}")
    return dict(clf=joblib.load(d / "estagio1_pista.pkl"),
                sc1=joblib.load(d / "estagio1_scaler.pkl"),
                reg=joblib.load(d / "estagio2_degradacao.pkl"),
                sc2=joblib.load(d / "estagio2_scaler.pkl"),
                ohe=joblib.load(d / "onehot_pista.pkl"))


def gabarito_do_nome(caminho):
    """Saude e classe de via indicadas no nome do arquivo ou da pasta, se houver."""
    saude = pista = None
    nome, pasta = caminho.name, caminho.parent.name
    if (m := _DEG.search(nome)):
        saude = float(m.group(1))
    elif (m := _FATOR.search(pasta)):
        saude = float(f"{m.group(1)}.{m.group(2)}") * 100
    elif (m := _DANO.search(pasta)):
        saude = 100.0 - float(m.group(1))
    if (m := _PISTA.search(nome)):
        pista = m.group(1).upper()
    return saude, pista


def ler(csv, vel_cli):
    d = pd.read_csv(csv)
    cols = {c.lower(): c for c in d.columns}
    saude_gab, pista_gab = gabarito_do_nome(csv)
    vel = fs = None
    if "a8" in cols:                                   # formato de intercambio
        formato = "TCC"
        a = d[cols["a8"]].to_numpy(float)
        if "fs" in cols:
            fs = float(d[cols["fs"]].iloc[0])
        if "vel_kmh" in cols:
            vel = float(d[cols["vel_kmh"]].iloc[0])
        if "deg_pct" in cols:
            v = pd.to_numeric(d[cols["deg_pct"]], errors="coerce").iloc[0]
            if not pd.isna(v):
                saude_gab = float(v)
        if "pista" in cols and isinstance(d[cols["pista"]].iloc[0], str):
            pista_gab = d[cols["pista"]].iloc[0].strip().upper() or pista_gab
    else:                                              # tempo + aceleracao
        formato = "celular"
        ct = cols.get("time_s", d.columns[0])
        ca = cols.get("seat_vertical_acceleration_m_s2", d.columns[1])
        t = d[ct].to_numpy(float)
        a = d[ca].to_numpy(float)
        fs = 1.0 / np.diff(t).mean()
    if vel is None:
        m = _SPEED.search(csv.name) or _VEL.search(csv.name)
        vel = float(m.group(1)) if m else vel_cli
    if vel is None:
        raise ValueError("velocidade ausente — informe no nome (speed_<v>kmh) ou em --vel")
    if fs is None:
        raise ValueError("taxa de amostragem ausente — inclua a coluna fs ou time_s")
    if len(a) / fs < DURACAO_MIN_S:
        raise ValueError(f"registro de {len(a)/fs:.1f} s; o minimo e {DURACAO_MIN_S:g} s")
    return dict(a=a, fs=fs, vel=vel, formato=formato,
                saude_gab=saude_gab, pista_gab=pista_gab)


def atributos(a, fs, qual):
    if qual == "generico":
        f20, _ = mg.atributos20(a, fs)
        return np.asarray(f20, float)
    if abs(fs - 1000.0) > 0.5:                         # o modelo final so conhece 1000 Hz
        fr = Fraction(1000.0 / fs).limit_denominator(5000)
        a = resample_poly(a, fr.numerator, fr.denominator)
    fp, hp = int(round(gm.FRAME_S * 1000)), int(round(gm.HOP_S * 1000))
    fb = gm.build_mel_filterbank(fp, 1000.0)
    mf = gm.mfcc_frames(np.asarray(a, float), 1000.0, fb, fp, hp)
    return np.array([v for j in range(gm.N_MFCC) for v in (mf[:, j].mean(), mf[:, j].std())])


def prever(f20, vel, m):
    x1 = np.hstack([f20, vel, vel ** 2]).reshape(1, -1)
    proba = m["clf"].predict_proba(m["sc1"].transform(x1))[0]
    pista = int(m["clf"].classes_[proba.argmax()])
    x2 = np.hstack([x1.ravel(),
                    m["ohe"].transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)
    return pista, float(proba.max()), float(m["reg"].predict(m["sc2"].transform(x2))[0])


def fmt(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def main():
    ap = argparse.ArgumentParser(description="Diagnostico da suspensao pelo assento")
    ap.add_argument("alvo", help="um arquivo CSV ou uma pasta com varios")
    ap.add_argument("--modelo", choices=sorted(MODELOS), default="generico")
    ap.add_argument("--vel", type=float, default=None, help="velocidade em km/h")
    ap.add_argument("--calibrar", metavar="a,b", help="aplica saude = a*predita + b")
    ap.add_argument("--saida", default=None, help="CSV com o detalhamento por arquivo")
    args = ap.parse_args()

    alvo = Path(args.alvo)
    if alvo.is_file():
        csvs = [alvo]
    else:
        csvs = [c for c in sorted(alvo.glob("*.csv")) if not c.name.endswith("resposta_degradacao.csv")]
    if not csvs:
        raise SystemExit(f"nenhum CSV em {alvo}")
    m = carregar_modelo(args.modelo)
    cal = tuple(float(x) for x in args.calibrar.split(",")) if args.calibrar else None
    vmin, vmax = FAIXA_VEL[args.modelo]

    print(f"modelo: {args.modelo}   ({MODELOS[args.modelo].relative_to(FINAL)})")
    linhas = []
    for c in csvs:
        try:
            r = ler(c, args.vel)
            pista, conf, saude = prever(atributos(r["a"], r["fs"], args.modelo), r["vel"], m)
        except Exception as e:
            print(f"\n  [pulado] {c.name}: {e}")
            continue
        if cal:
            saude = cal[0] * saude + cal[1]
        via = "ABCD"[pista - 1]
        print(f"\n{c.name}")
        print(f"  formato {r['formato']} | fs {fmt(r['fs'], 1)} Hz | "
              f"{fmt(len(r['a']) / r['fs'], 1)} s | {fmt(r['vel'], 1)} km/h")
        print(f"  via predita : {via}   (confianca {fmt(100 * conf, 1)} %)"
              + (f"   gabarito {r['pista_gab']}" if r["pista_gab"] else ""))
        print(f"  SAUDE       : {fmt(saude, 1)} %   ->   DEGRADACAO {fmt(100 - saude, 1)} %"
              + (f"   gabarito {fmt(r['saude_gab'], 1)} %  (erro {fmt(abs(saude - r['saude_gab']))} p.p.)"
                 if r["saude_gab"] is not None else ""))
        avisos = []
        if not vmin <= r["vel"] <= vmax:
            avisos.append(f"velocidade fora da faixa de treino ({vmin:g}-{vmax:g} km/h): o modelo extrapola")
        if conf < 0.9:
            avisos.append("classe da via incerta; cada 1 % de erro na via custa ~1 p.p. na saude")
        if not 45 <= saude <= 105:
            avisos.append("saude fora do intervalo de treino (50-100 %): leia como indicativo")
        for a in avisos:
            print(f"  [atencao] {a}")
        linhas.append(dict(arquivo=c.name, formato=r["formato"], fs_hz=r["fs"],
                           duracao_s=len(r["a"]) / r["fs"], vel_kmh=r["vel"],
                           via_predita=via, confianca_via=conf, saude_pct=saude,
                           degradacao_pct=100 - saude, via_gabarito=r["pista_gab"],
                           saude_gabarito=r["saude_gab"]))
    if not linhas:
        raise SystemExit("nenhum arquivo pode ser diagnosticado")

    t = pd.DataFrame(linhas)
    if len(t) > 1:
        s = t.saude_pct
        ic = 1.96 * s.std() / np.sqrt(len(s))
        print("\n" + "=" * 66)
        print(f"  {len(t)} registros | vias preditas: "
              + ", ".join(f"{k}={v}" for k, v in t.via_predita.value_counts().sort_index().items()))
        print(f"  SAUDE MEDIA : {fmt(s.mean(), 1)} %   (desvio {fmt(s.std())}, "
              f"IC 95 % da media {fmt(s.mean() - ic, 1)} a {fmt(s.mean() + ic, 1)} %)")
        print(f"  DEGRADACAO  : {fmt(100 - s.mean(), 1)} %")
        g = t.dropna(subset=["saude_gabarito"])
        if len(g):
            # so os registros com gabarito entram na comparacao
            print(f"  gabarito    : {fmt(g.saude_gabarito.mean(), 1)} % em {len(g)} de {len(t)} registros   "
                  f"(predito nesses {fmt(g.saude_pct.mean(), 1)} %; erro da media "
                  f"{fmt(abs(g.saude_pct.mean() - g.saude_gabarito.mean()))} p.p.; erro medio por "
                  f"registro {fmt((g.saude_pct - g.saude_gabarito).abs().mean())} p.p.)")
        print("=" * 66)
    saida = Path(args.saida) if args.saida else (
        None if alvo.is_file() else alvo.parent / f"{alvo.name}_resposta_degradacao.csv")
    if saida:
        t.to_csv(saida, index=False)
        print(f"\ndetalhamento por arquivo em {saida}")


if __name__ == "__main__":
    main()
