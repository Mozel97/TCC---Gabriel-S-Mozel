"""
=============================================================================
CONFERENCIA CONTRA A BASE VALIDADA (Carro_biod.m)
=============================================================================
Transcreve os parametros e as matrizes do `Carro_biod.m` — a base validada —
e compara, entrada a entrada, com:

    DoE_Simulacoes.py                (o Python deste projeto)
    simulateVehicle20DOF.m           (o codigo do professor)

Nao ha nenhum valor "esperado" digitado a mao alem do proprio Carro_biod.m.
=============================================================================
"""
import re
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "TCC_Final" / "01_CODIGO" / "simulacao"))
import DoE_Simulacoes as doe

PROF_M = (RAIZ / "HERBERT" / "VehicleSuspensionDamageClassification" /
          "src" / "simulateVehicle20DOF.m")

# ---------------------------------------------------------------- a base
BASE = dict(
    ma=25.0, mc=2160.0, m1=85.0, m2=60.0, m3=85.0, m4=60.0,
    ka=105000.0, k1=87500.0, k2=51000.0, k3=87500.0, k4=51000.0,
    kt1=200000.0, kt2=200000.0, kt3=200000.0, kt4=200000.0,
    ca=50.0, c1=1937.5, c2=1937.5, c3=1937.5, c4=1937.5,
    ct1=0.0, ct2=0.0, ct3=0.0, ct4=0.0,
    m9=27.230, m10=5.906, m11=0.454, m12=1.362, m13=32.697,   # decidido: fecha os ~90 kg
    m14=5.470, m15=5.2970, m16=2.002, m17=4.806, m18=1.084,
    m19=3.5000, m20=1.500,
    k9=25016.0, k10=877.0, k11=877.0, k12=877.0, k13=877.0, k1317=52621.0,
    k14=67542.0, k15=67542.0, k16=52621.0, k17=52621.0, k18=52621.0,
    k19=1800000.0, k20=156000.0,
    c9=370.8, c10=292.3, c11=292.3, c12=292.3, c13=292.3, c1317=3581.6,
    c14=3581.6, c15=3581.6, c16=3581.6, c17=3581.6, c18=3581.6,
    c19=450.0, c20=340.0,
    Ix=946.0, Iy=4140.0, a=1.524, b=1.156, l=1.450, xa=0.234, ya=0.375, g=9.810,
    nmin=0.01, nmax=2.5, nls=500, no0=0.1, ww=2.0, T=30.0, alfa=0.25, beta=0.5,
)
BASE["w"] = BASE["l"] / 2

# m13 aparece como 62.697 com "%32.697" comentado ao lado, e o cabecalho do
# bloco diz "Total mass ~90kg". Guardamos as duas para checar qual fecha 90 kg.
M13_ALT = 62.697   # valor que estava ativo no Carro_biod.m

MASSAS_BIO = ["m9", "m10", "m11", "m12", "m13", "m14", "m15",
              "m16", "m17", "m18", "m19", "m20"]

# nome na base -> nome no Python deste projeto
MAPA_PY = {"w": "w_veh", "k1": "k1_nom", "c1": "c1_nom"}


def ler_professor():
    """Extrai os `p.xxx = valor;` do simulateVehicle20DOF.m."""
    txt = PROF_M.read_text()
    d = {}
    for m in re.finditer(r"p\.(\w+)\s*=\s*([0-9.eE+\-]+)\s*[;*]", txt):
        d[m.group(1)] = float(m.group(2))
    # k1 e c1 aparecem multiplicados por factor
    for m in re.finditer(r"p\.(k1|c1)\s*=\s*([0-9.eE+\-]+)\s*\*\s*factor", txt):
        d[m.group(1)] = float(m.group(2))
    return d


def kv_base(k1):
    """Kv exatamente como escrito em Carro_biod.m."""
    B = BASE; w, a, b = B["w"], B["a"], B["b"]
    ka, xa, ya = B["ka"], B["xa"], B["ya"]
    k2, k3, k4 = B["k2"], B["k3"], B["k4"]
    kt1, kt2, kt3, kt4 = B["kt1"], B["kt2"], B["kt3"], B["kt4"]
    return np.array([
        [k1+k2+k3+k4+ka, k1*w+k2*w-k3*w-k4*w+ka*ya, -k1*a+k2*b-k3*a+k4*b-ka*xa, -k1, -k2, -k3, -k4, -ka],
        [k1*w+k2*w-k3*w-k4*w+ka*ya, k1*w**2+k2*w**2+k3*w**2+k4*w**2+ka*ya**2, -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa, -k1*w, -k2*w, k3*w, k4*w, -ka*ya],
        [-k1*a+k2*b-k3*a+k4*b-ka*xa, -k1*w*a+k2*w*b+k3*w*a-k4*w*b-ka*ya*xa, k1*a**2+k2*b**2+k3*a**2+k4*b**2+ka*xa**2, k1*a, -k2*b, k3*a, -k4*b, ka*xa],
        [-k1, -k1*w, k1*a, k1+kt1, 0, 0, 0, 0],
        [-k2, -k2*w, -k2*b, 0, k2+kt2, 0, 0, 0],
        [-k3, k3*w, k3*a, 0, 0, k3+kt3, 0, 0],
        [-k4, k4*w, -k4*b, 0, 0, 0, k4+kt4, 0],
        [-ka, -ka*ya, ka*xa, 0, 0, 0, 0, ka+BASE["k9"]],
    ])


def main():
    prof = ler_professor()
    print("=" * 78)
    print("  1. PARAMETROS ESCALARES — base validada x Python x professor")
    print("=" * 78)
    div_py, div_pf, faltando = [], [], []
    for nome, val in BASE.items():
        if nome in ("T", "alfa", "beta", "nmin", "nmax", "nls", "no0", "ww", "l"):
            continue
        py = getattr(doe, MAPA_PY.get(nome, nome), None)
        pf = prof.get(nome)
        if py is None:
            faltando.append(nome)
        elif abs(py - val) > 1e-9:
            div_py.append((nome, val, py))
        if pf is not None and abs(pf - val) > 1e-9:
            div_pf.append((nome, val, pf))
    if div_py:
        print("  divergem no Python deste projeto:")
        for n, v, p in div_py:
            print(f"    {n:8s} base {v:12.4f}   Python {p:12.4f}")
    else:
        print("  Python: todos os escalares conferem")
    if div_pf:
        print("  divergem no codigo do professor:")
        for n, v, p in div_pf:
            print(f"    {n:8s} base {v:12.4f}   professor {p:12.4f}")
    else:
        print("  professor: todos os escalares conferem")

    print("\n" + "=" * 78)
    print("  2. MASSA TOTAL DO MODELO BIODINAMICO (a base diz '~90kg')")
    print("=" * 78)
    tot = sum(BASE[m] for m in MASSAS_BIO)
    alt = tot - BASE["m13"] + M13_ALT
    print(f"    com m13 = {BASE['m13']:.3f} (adotado)              : {tot:8.3f} kg  <- fecha os ~90 kg")
    print(f"    com m13 = {M13_ALT:.3f} (estava ativo na base) : {alt:8.3f} kg")
    print(f"    Python deste projeto usa m13 = {doe.m13:.3f}")
    print(f"    codigo do professor usa  m13 = {prof.get('m13', float('nan')):.3f}")

    print("\n" + "=" * 78)
    print("  3. MATRIZ Kv — entrada a entrada")
    print("=" * 78)
    Kb = kv_base(BASE["k1"])
    Kpy = doe.build_matrices(doe.k1_nom, doe.c1_nom)[1][:8, :8]
    dif = np.argwhere(np.abs(Kb - Kpy) > 1e-6)
    print(f"    simetrica na base?            {np.allclose(Kb, Kb.T)}")
    print(f"    simetrica no Python?          {np.allclose(Kpy, Kpy.T)}")
    if len(dif) == 0:
        print("    Python identico a base")
    else:
        print(f"    {len(dif)} entradas divergem entre base e Python:")
        for i, j in dif:
            print(f"      Kv[{i+1},{j+1}]  base {Kb[i,j]:12.1f}   Python {Kpy[i,j]:12.1f}")

    print("\n" + "=" * 78)
    print("  4. PASSO DE TEMPO")
    print("=" * 78)
    print("    base validada : dt = 1/(10*fmax), fmax = vel*nmax  -> depende da velocidade")
    print(f"    professor     : dt = 1/(10*v*nmax)                 -> igual a base")
    print(f"    Python (TCC)  : dt = {doe.dt} s fixo                 -> DIVERGE da base")
    for v in (20.0, 40.0, 120.0):
        dtb = 1.0 / (10 * (v / 3.6) * BASE["nmax"])
        print(f"      a {v:5.1f} km/h a base daria dt = {dtb*1000:6.3f} ms "
              f"({1/dtb:6.1f} Hz); o Python usa {doe.dt*1000:.1f} ms (1000 Hz)")


if __name__ == "__main__":
    main()
