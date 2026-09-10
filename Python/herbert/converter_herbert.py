"""
=============================================================================
CONVERSAO DO DATASET DO PROFESSOR -> FORMATO DE INTERCAMBIO
=============================================================================
O dataset de `HERBERT/VehicleSuspensionDamageClassification/dataset/` foi
gerado com uma parametrizacao diferente da usada no treino deste trabalho.
As tres diferencas que impedem o uso direto:

  1. TAXA DE AMOSTRAGEM VARIAVEL. Ele usa dt = 1/(10*v*nmax), logo
     fs = 25*v[m/s] ~ 139 a 833 Hz, dependente da velocidade. O treino usa
     1000 Hz fixo. Como `mfcc_frames` aplica FFT NAO normalizada, o quadro
     de 5 s tem N amostras diferente e a energia por banda escala com N^2:
     o coeficiente c0 desloca ~-13 unidades, e o coeficiente da Ridge sobre
     c0 vale ~ +373. Sozinho, isso produz erro da ordem de 10^3 p.p.
     -> corrigido por REAMOSTRAGEM POLIFASICA para 1000 Hz.

  2. METADADOS NO NOME. `generateDataset.m` formata a velocidade com '%03d'
     sobre um valor nao inteiro, e o MATLAB cai em notacao cientifica
     ("speed_1.053108e+02kmh"). A velocidade e recuperada dai e conferida
     contra o manifest.

  3. ALVO CONTINUO. Os fatores de saude sao 15 sorteios em [0,5, 1,0], nao
     os 6 niveis da grade de treino. deg_pct = factor*100, continuo.

Colisao de nomes no dataset de origem: os fatores 0,586063 e 0,589758 geram
a mesma pasta `damage_41pct_factor_0p59`. Os 60 CSVs do primeiro foram
sobrescritos pelos do segundo. Esta pasta recebe o rotulo do fator que
sobreviveu (0,589758), determinado pela ordem de gravacao no manifest.

Uso:  python converter_herbert.py [pasta_saida]
=============================================================================
"""
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "Python"))
import interop_csv as io_csv

ORIGEM = RAIZ / "HERBERT" / "VehicleSuspensionDamageClassification" / "dataset"
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "Python" / "herbert" / "convertido"
FS_ALVO = 1000.0

_NOME = re.compile(r"seat_accel_road_([A-D])_speed_([0-9.eE+\-]+)kmh\.csv$")


def mapa_fator_por_pasta(manifest: Path) -> dict:
    """pasta -> fator que efetivamente sobreviveu em disco.

    O manifest esta em ordem de geracao. Quando dois fatores colidem no mesmo
    nome de pasta, os arquivos do ultimo sobrescrevem os do primeiro, porque o
    nome do CSV depende so de (pista, velocidade). Por isso vale a ULTIMA
    ocorrencia."""
    df = pd.read_csv(manifest)
    mapa, colisoes = {}, {}
    for cond, fator in zip(df["condition"], df["factor"]):
        if cond in mapa and abs(mapa[cond] - fator) > 1e-9:
            colisoes.setdefault(cond, {mapa[cond]}).add(fator)
        mapa[cond] = float(fator)          # a ultima ocorrencia vence
    for cond, fs in colisoes.items():
        print(f"  [COLISAO] {cond}: fatores {sorted(fs)} -> mantido {mapa[cond]:.6f} "
              f"(os 60 CSVs do outro foram sobrescritos e nao existem mais)")
    return mapa


def reamostrar(sinal: np.ndarray, fs_orig: float) -> np.ndarray:
    """Reamostragem polifasica para FS_ALVO. Como fs_orig < 1000 Hz sempre,
    trata-se de interpolacao: nao ha perda de banda. A banda util do MFCC
    (0,5-50 Hz) esta abaixo do Nyquist original em todas as velocidades."""
    fr = Fraction(FS_ALVO / fs_orig).limit_denominator(5000)
    return resample_poly(sinal, fr.numerator, fr.denominator)


def converter():
    manifest = ORIGEM / "manifest.csv"
    if not manifest.exists():
        raise SystemExit(f"manifest nao encontrado: {manifest}")

    print(f"origem : {ORIGEM}")
    print(f"destino: {SAIDA}\n")
    fator_de = mapa_fator_por_pasta(manifest)

    # velocidade do manifest, para conferencia cruzada contra o nome
    dfm = pd.read_csv(manifest)
    vel_manifest = {}
    for cond, arq, vel in zip(dfm["condition"], dfm["file"], dfm["speedKmh"]):
        vel_manifest[(cond, Path(str(arq).replace("\\", "/")).name)] = float(vel)

    SAIDA.mkdir(parents=True, exist_ok=True)
    linhas, n_id, avisos = [], 0, []

    for pasta in sorted(ORIGEM.glob("damage_*")):
        if not pasta.is_dir():
            continue
        fator = fator_de.get(pasta.name)
        if fator is None:
            avisos.append(f"{pasta.name}: ausente do manifest, pulado")
            continue
        for csv in sorted(pasta.glob("*.csv")):
            m = _NOME.search(csv.name)
            if not m:
                avisos.append(f"{csv.name}: nome fora do padrao, pulado")
                continue
            pista, vel_nome = m.group(1), float(m.group(2))

            vel_ref = vel_manifest.get((pasta.name, csv.name))
            if vel_ref is not None and abs(vel_ref - vel_nome) > 1e-3:
                avisos.append(f"{csv.name}: velocidade nome={vel_nome:.4f} "
                              f"manifest={vel_ref:.4f}")

            d = pd.read_csv(csv)
            t = d["time_s"].to_numpy(float)
            a8 = d["seat_vertical_acceleration_m_s2"].to_numpy(float)
            dt = np.diff(t)
            if dt.std() / dt.mean() > 1e-6:
                avisos.append(f"{csv.name}: passo de tempo nao uniforme")
            fs_orig = 1.0 / dt.mean()

            a8_rs = reamostrar(a8, fs_orig)

            n_id += 1
            nome = (f"herbert_{n_id:04d}_pista{pista}"
                    f"_v{vel_nome:07.3f}_d{fator*100:06.3f}.csv")
            io_csv.salvar_csv(SAIDA / nome, a1=None, a8=a8_rs, vel_kmh=vel_nome,
                              pista=pista, deg_pct=fator * 100.0, fs=FS_ALVO)

            linhas.append(dict(arquivo=nome, origem=str(csv.relative_to(ORIGEM)),
                               pasta=pasta.name, pista=pista, vel_kmh=vel_nome,
                               deg_pct=fator * 100.0, fator=fator,
                               fs_original=fs_orig, n_original=len(a8),
                               fs_convertido=FS_ALVO, n_convertido=len(a8_rs),
                               duracao_s=t[-1]))
            if n_id % 120 == 0:
                print(f"  {n_id} arquivos convertidos...")

    idx = pd.DataFrame(linhas)
    idx.to_csv(SAIDA / "indice_conversao.csv", index=False)

    print(f"\n{len(idx)} simulacoes convertidas -> {SAIDA}")
    print(f"  fs original : {idx.fs_original.min():.1f} a {idx.fs_original.max():.1f} Hz")
    print(f"  duracao     : {idx.duracao_s.min():.1f} a {idx.duracao_s.max():.1f} s")
    print(f"  velocidade  : {idx.vel_kmh.min():.1f} a {idx.vel_kmh.max():.1f} km/h")
    print(f"  saude       : {idx.deg_pct.min():.2f} a {idx.deg_pct.max():.2f} %")
    print(f"  niveis de saude distintos: {idx.deg_pct.nunique()}")
    print(f"  pistas: {sorted(idx.pista.unique())}")
    if avisos:
        print(f"\n{len(avisos)} avisos:")
        for a in avisos[:15]:
            print("  -", a)
    return idx


if __name__ == "__main__":
    converter()
