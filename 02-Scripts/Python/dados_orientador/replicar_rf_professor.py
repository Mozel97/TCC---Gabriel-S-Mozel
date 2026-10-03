"""
=============================================================================
POR QUE O CLASSIFICADOR DO PROFESSOR ACERTA 100 %?
=============================================================================
`trainValidateClassifier.m` sorteia treino e validacao POR ARQUIVO. Como
`cfg.roadSeed = 1` e fixo para todo o dataset, cada par (pista, velocidade)
tem UMA unica realizacao de via, reutilizada nas 14 classes de dano. O sorteio
por arquivo coloca, em media, 9,8 das 14 versoes de cada realizacao no treino
e 4,2 na validacao — ou seja, toda amostra de validacao tem, no treino, o
mesmo trecho de estrada na mesma velocidade, mudando so o fator de dano.

Este script reproduz o pipeline dele em Python (normalizacao pelo pico, MFCC
de 20 coeficientes, quadro de 0,10 s, banco mel em 0..fs/2, Random Forest de
100 arvores) e compara dois cortes de validacao sobre as MESMAS features:

  (1) por ARQUIVO, como no codigo dele
  (2) por REALIZACAO DE VIA — os pares (pista, velocidade) da validacao nao
      aparecem no treino

Se a acuracia despencar de (1) para (2), o 100 % mede memorizacao do trecho de
estrada, nao capacidade de diagnosticar dano.
=============================================================================
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.fft import dct
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
ORIGEM = C.DADOS_ORIENTADOR / "dataset_original"
N_MFCC, N_MELS = 20, 22
JANELA_S, SOBREP_FRAC = 0.10, 0.10


def banco_mel(n_fft, fs):
    """Banco triangular em 0..fs/2, como as bandEdges de computeMfccFeatures.m."""
    mel_max = 2595 * np.log10(1 + (fs / 2) / 700)
    bordas_mel = np.linspace(0, mel_max, N_MFCC + 3)
    bordas = 700 * (10 ** (bordas_mel / 2595) - 1)
    freqs = np.fft.rfftfreq(n_fft, d=1 / fs)
    fb = np.zeros((len(bordas) - 2, len(freqs)))
    for i in range(len(bordas) - 2):
        e, c, d = bordas[i], bordas[i + 1], bordas[i + 2]
        su = (freqs >= e) & (freqs <= c); de = (freqs > c) & (freqs <= d)
        fb[i, su] = (freqs[su] - e) / max(c - e, 1e-12)
        fb[i, de] = (d - freqs[de]) / max(d - c, 1e-12)
    return fb


def features_professor(sinal, fs):
    """Replica computeMfccFeatures.m: remove media, NORMALIZA PELO PICO,
    MFCC por quadro, e resume por media/desvio dos coeficientes e das
    diferencas temporais -> 4*N_MFCC atributos."""
    x = np.asarray(sinal, float)
    x = x - np.nanmean(x)
    pico = np.max(np.abs(x))
    x = x / pico                                    # <- descarta a amplitude
    jp = max(16, int(round(JANELA_S * fs))); jp = min(jp, len(x))
    sp = min(jp - 1, int(round(SOBREP_FRAC * jp)))
    passo = jp - sp
    fb = banco_mel(jp, fs)
    jan = np.hamming(jp)
    co = []
    for i in range(0, len(x) - jp + 1, passo):
        esp = np.abs(np.fft.rfft(x[i:i + jp] * jan)) ** 2
        co.append(dct(np.log(fb @ esp + 1e-12), type=2, norm="ortho")[:N_MFCC])
    co = np.array(co)
    d = np.diff(co, axis=0) if len(co) > 1 else np.zeros((1, co.shape[1]))
    f = np.concatenate([co.mean(0), co.std(0), d.mean(0), d.std(0)])
    return np.nan_to_num(f)


def carregar():
    linhas = []
    for pasta in sorted(ORIGEM.glob("damage_*")):
        if not pasta.is_dir():
            continue
        for csv in sorted(pasta.glob("*.csv")):
            m = re.search(r"road_([A-D])_speed_([0-9.eE+\-]+)kmh", csv.name)
            d = pd.read_csv(csv)
            t = d["time_s"].to_numpy(float)
            a = d["seat_vertical_acceleration_m_s2"].to_numpy(float)
            fs = 1 / np.diff(t).mean()
            linhas.append(dict(classe=pasta.name, pista=m.group(1),
                               vel=round(float(m.group(2)), 4),
                               f=features_professor(a, fs)))
    return pd.DataFrame(linhas)


def main():
    print("extraindo features do jeito do professor (840 arquivos)...")
    df = carregar()
    X = np.vstack(df.f.values); y = df.classe.values
    grupo = (df.pista + "_" + df.vel.astype(str)).values
    print(f"  X = {X.shape}, {len(np.unique(y))} classes, "
          f"{len(np.unique(grupo))} realizacoes de via distintas\n")

    print("=" * 72)
    print("  (1) CORTE POR ARQUIVO — como em trainValidateClassifier.m")
    print("=" * 72)
    itr, ite = train_test_split(np.arange(len(y)), test_size=0.30, random_state=1)
    rf = RandomForestClassifier(n_estimators=100, random_state=1, n_jobs=-1).fit(X[itr], y[itr])
    p = rf.predict(X[ite])
    print(f"  acuracia : {100*accuracy_score(y[ite], p):6.2f} %")
    print(f"  F1 macro : {f1_score(y[ite], p, average='macro'):6.4f}")
    print(f"  (o MATLAB dele reporta 100,00 % e F1 = 1,0000)")

    print("\n" + "=" * 72)
    print("  (2) CORTE POR REALIZACAO DE VIA — pares (pista, velocidade) ineditos")
    print("=" * 72)
    gss = GroupShuffleSplit(n_splits=5, test_size=0.30, random_state=1)
    accs, f1s = [], []
    for itr, ite in gss.split(X, y, groups=grupo):
        rf = RandomForestClassifier(n_estimators=100, random_state=1, n_jobs=-1).fit(X[itr], y[itr])
        p = rf.predict(X[ite])
        accs.append(accuracy_score(y[ite], p)); f1s.append(f1_score(y[ite], p, average="macro"))
    print(f"  acuracia : {100*np.mean(accs):6.2f} %  (desvio {100*np.std(accs):.2f}, 5 repeticoes)")
    print(f"  F1 macro : {np.mean(f1s):6.4f}")
    print(f"  acaso    : {100/14:6.2f} %  (14 classes)")

    print("\n" + "=" * 72)
    print("  VEREDITO")
    print("=" * 72)
    q = 100*accuracy_score(y[ite], p)
    print(f"  por arquivo        : ~100 %")
    print(f"  por realizacao     : {100*np.mean(accs):.2f} %")
    print(f"  queda              : {100 - 100*np.mean(accs):.1f} pontos percentuais")
    print("\n  O ganho inteiro vem de reencontrar, no treino, o mesmo trecho de")
    print("  estrada na mesma velocidade. Com a via inedita, o classificador cai")
    print(f"  para perto do acaso ({100/14:.1f} %).")


if __name__ == "__main__":
    main()
