"""
=============================================================================
TESTE DE UMA SIMULACAO EM TODOS OS MODELOS APLICAVEIS
=============================================================================
Roda cada modelo treinado sobre os arquivos indicados e reune as respostas,
junto com o desempenho de referencia de cada um no seu proprio conjunto de
teste. Modelos que exigem o acelerometro do chassi sao listados como nao
aplicaveis quando o arquivo traz apenas o assento.

Uso:  python testar_todos_modelos.py <arquivo.csv> [outro.csv ...]
=============================================================================
"""
import json
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python" / "herbert"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "features"))
import gerar_dataset_mfcc as gm
import mfcc_generico as mg

MODELOS = RAIZ / "Python" / "models"
HERB = RAIZ / "Python" / "herbert"

# nome, pasta, extrator, quadro [s], grade [p.p.], observacao
APLICAVEIS = [
    ("Genérico (PSD + aleatorização)", HERB / "modelo_generico", "psd", 5.0, 10,
     "treinado só com dados do TCC; atributos invariantes à taxa de amostragem"),
    ("Só-assento — sistema final do TCC", MODELOS / "so_assento_mfcc", "orig", 5.0, 10,
     "grade de 10 p.p.; exige fs de 1000 Hz"),
    ("Só-assento — grade de 5 p.p.", MODELOS / "so_assento_mfcc_5pp_f10", "orig", 10.0, 5,
     "quadro de 10 s; grade de 11 níveis"),
    ("Só-assento — ajustado ao domínio antigo", HERB / "modelo_dominio_herbert", "orig", 5.0, 10,
     "treinado na parametrização antiga do professor; DESATUALIZADO"),
]

NAO_APLICAVEIS = [
    ("Ridge MFCC — configuração de referência", "regressao_mfcc",
     "exige os 20 MFCC do chassi (a1): 46 atributos"),
    ("Ridge MFCC — referência, grade de 5 p.p.", "regressao_mfcc_5pp_f10",
     "idem, 46 atributos"),
    ("PINN MFCC — classificação ordinal", "pinn_degradacao_mfcc",
     "idem, 46 atributos"),
    ("Ridge estatístico", "degradacao",
     "descritores de janela que incluem transmissibilidade assento/chassi"),
    ("LSTM PhysicsAux", "physics_aux",
     "usa rms_acc_cerebro_win — aceleração da cabeça, não mensurável em campo"),
]


def carregar(pasta):
    return dict(clf=joblib.load(pasta / "estagio1_pista.pkl"),
                sc1=joblib.load(pasta / "estagio1_scaler.pkl"),
                reg=joblib.load(pasta / "estagio2_degradacao.pkl"),
                sc2=joblib.load(pasta / "estagio2_scaler.pkl"),
                ohe=joblib.load(pasta / "onehot_pista.pkl"))


def atributos(a8, fs, extrator, quadro_s):
    if extrator == "psd":
        return mg.atributos20(a8, fs)
    fp = int(round(quadro_s * fs)); hp = fp // 2
    if len(a8) < fp:
        raise ValueError(f"sinal com menos de {quadro_s:g} s")
    fb = gm.build_mel_filterbank(fp, fs)
    mf = gm.mfcc_frames(np.asarray(a8, float), fs, fb, fp, hp)
    return np.array([v for j in range(gm.N_MFCC)
                     for v in (mf[:, j].mean(), mf[:, j].std())]), len(mf)


def referencia(pasta):
    """Erro do modelo no seu proprio conjunto de teste."""
    j = pasta / "resultados.json"
    if not j.exists():
        return None
    d = json.loads(j.read_text())
    if "estagio2" in d:
        for k in d["estagio2"]:
            if "Teste" in k and "predita" in k:
                t = d["estagio2"][k]
                return dict(erro=t["mae_continuo"], r2=t["r2"], rho=t["spearman"],
                            via=d["estagio1"]["Teste"]["acuracia"])
    if "metricas" in d and "Teste" in d["metricas"]:
        t = d["metricas"]["Teste"]
        return dict(erro=t["mae_continuo"], r2=t["r2"], rho=t["spearman"], via=None)
    return None


def ler(caminho):
    d = pd.read_csv(caminho)
    t = d.iloc[:, 0].to_numpy(float)
    a = d.iloc[:, 1].to_numpy(float)
    fs = 1.0 / np.diff(t).mean()
    m = re.search(r"speed_([0-9.eE+\-]+)kmh", Path(caminho).name)
    vel = float(m.group(1)) if m else float("nan")
    mv = re.search(r"road_([A-D])", Path(caminho).name)
    return dict(nome=Path(caminho).name, a8=a, fs=fs, vel=vel, dur=t[-1],
                via_nome=mv.group(1) if mv else None, n=len(a))


def main():
    arquivos = [ler(p) for p in sys.argv[1:]]
    if not arquivos:
        raise SystemExit("informe ao menos um CSV")

    linhas = []
    for s in arquivos:
        print(f"\n{'='*78}")
        print(f"  {s['nome']}")
        print(f"  {s['dur']:.1f} s | fs {s['fs']:.1f} Hz | {s['n']} amostras | "
              f"{s['vel']:.2f} km/h | RMS {s['a8'].std():.4f} m/s²")
        print(f"{'='*78}")
        print(f"  {'modelo':<42}{'via':>5}{'conf':>8}{'degrad.':>10}{'ref.':>9}")
        print("  " + "-" * 74)
        for nome, pasta, ext, quadro, passo, obs in APLICAVEIS:
            if not pasta.exists():
                continue
            try:
                f20, nq = atributos(s["a8"], s["fs"], ext, quadro)
                m = carregar(pasta)
                x1 = np.hstack([f20, s["vel"], s["vel"] ** 2]).reshape(1, -1)
                Z = m["sc1"].transform(x1)
                pista = int(m["clf"].predict(Z)[0])
                conf = float(m["clf"].predict_proba(Z)[0].max())
                x2 = np.hstack([x1.ravel(),
                                m["ohe"].transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)
                saude = float(m["reg"].predict(m["sc2"].transform(x2))[0])
                ref = referencia(pasta)
                r = f"{ref['erro']:.2f}" if ref else "—"
                print(f"  {nome:<42}{'ABCD'[pista-1]:>5}{100*conf:7.1f}%"
                      f"{100-saude:9.2f}%{r:>9}")
                linhas.append(dict(arquivo=s["nome"], modelo=nome, via="ABCD"[pista-1],
                                   confianca=100*conf, degradacao=100-saude,
                                   saude=saude, quadros=nq,
                                   erro_ref=ref["erro"] if ref else None))
            except Exception as e:
                print(f"  {nome:<42}{'ERRO':>5}  {e}")
        print(f"\n  não aplicáveis a este arquivo (só tem o assento):")
        for nome, _, motivo in NAO_APLICAVEIS:
            print(f"    {nome:<44} {motivo}")

    if linhas:
        df = pd.DataFrame(linhas)
        df.to_csv(HERB / "relatorio_todos_modelos.csv", index=False)
        print(f"\n{'='*78}\n  CONSENSO\n{'='*78}")
        for arq, g in df.groupby("arquivo", sort=False):
            val = g[~g.modelo.str.contains("DESATUALIZADO|domínio antigo")]
            print(f"\n  {arq}")
            print(f"    via   : {g.via.mode().iloc[0]}  "
                  f"({(g.via == g.via.mode().iloc[0]).sum()}/{len(g)} modelos concordam)")
            print(f"    degrad: {val.degradacao.mean():.2f} % "
                  f"(mediana {val.degradacao.median():.2f}, "
                  f"amplitude {val.degradacao.min():.2f} a {val.degradacao.max():.2f})")
        print(f"\n  tabela em {HERB/'relatorio_todos_modelos.csv'}")


if __name__ == "__main__":
    main()
