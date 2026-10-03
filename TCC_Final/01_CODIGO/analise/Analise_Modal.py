"""
=============================================================================
ANALISE MODAL DO MODELO DE 20 GL — fonte da Tabela 2 e das Secoes 3.3 e 3.4
=============================================================================
Usa o proprio simulador (build_matrices), sem altera-lo: as massas e os
parametros sao variados pelas globais do modulo e restaurados em seguida.

  1. modos nao amortecidos: [K]{phi} = w^2 [M]{phi}
  2. rastreio dos modos entre niveis de saude por MAC contra a saude de 100 %
  3. razao de amortecimento modal pelos autovalores do problema de estado,
     pois o amortecimento nao e proporcional e os modos sao complexos
  4. efeito da massa do ocupante (massas do modelo biodinamico escaladas,
     rigidezes e amortecimentos mantidos)

Saida: 03_RESULTADOS/metricas/analise_modal.csv
Uso:   python Analise_Modal.py      (segundos)
=============================================================================
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import eigh, eig

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "01_CODIGO" / "simulacao"))
import DoE_Simulacoes as doe

OCUP = ["m9", "m10", "m11", "m12", "m13", "m14", "m15", "m16", "m17", "m18", "m19", "m20"]
M_OCUP = sum(getattr(doe, n) for n in OCUP)
ALVO = {2: "rolagem e arfagem", 4: "vertical, acoplado ao ocupante", 8: "salto da roda degradada"}


def matrizes(s=100.0, massa_ocupante=None):
    salvo = {n: getattr(doe, n) for n in OCUP}
    if massa_ocupante is not None:
        for n in OCUP:
            setattr(doe, n, salvo[n] * massa_ocupante / M_OCUP)
    try:
        return doe.build_matrices(doe.k1_nom * s / 100.0, doe.c1_nom * s / 100.0)
    finally:
        for n in OCUP:
            setattr(doe, n, salvo[n])


def modos(M, K):
    w2, phi = eigh(K, M)
    return np.sqrt(np.clip(w2, 0, None)) / (2 * np.pi), phi


def mac(a, b, M):
    return float((a @ M @ b) ** 2 / ((a @ M @ a) * (b @ M @ b)))


def zeta(M, K, C, phis):
    """Razao de amortecimento do modo complexo mais parecido em forma com cada modo
    nao amortecido. Devolve (zeta, MAC complexo). Abaixo de MAC 0,85 o modo e
    fortemente complexo e zeta nao e definido de forma univoca: devolve NaN."""
    n = M.shape[0]
    A = np.block([[np.zeros((n, n)), np.eye(n)], [-np.linalg.solve(M, K), -np.linalg.solve(M, C)]])
    lam, V = eig(A)
    sel = np.imag(lam) > 1e-9
    lam, V = lam[sel], V[:n, sel]
    out = []
    for a in phis:
        macs = [abs(np.conj(V[:, k]) @ M @ a) ** 2
                / (np.real(np.conj(V[:, k]) @ M @ V[:, k]) * (a @ M @ a)) for k in range(V.shape[1])]
        k = int(np.argmax(macs))
        z = -np.real(lam[k]) / abs(lam[k])
        out.append((float(z) if macs[k] >= 0.85 else float('nan'), float(macs[k])))
    return out


def main():
    M0, K0, C0 = matrizes(100)
    f0, phi0 = modos(M0, K0)
    linhas = []
    for caso, s, mo in ([("saude", s, None) for s in (100, 90, 80, 70, 60, 50)]
                        + [("ocupante", 100, m) for m in (60.0, 75.0, M_OCUP, 110.0)]):
        M, K, C = matrizes(s, mo)
        f, phi = modos(M, K)
        idx = {m: int(np.argmax([mac(phi0[:, m - 1], phi[:, j], M0) for j in range(20)])) for m in ALVO}
        zs = zeta(M, K, C, [phi[:, idx[m]] for m in ALVO])
        for (m, j), (z, mc) in zip(idx.items(), zs):
            linhas.append(dict(caso=caso, saude_pct=s, massa_ocupante_kg=round(mo or M_OCUP, 3),
                               modo=m, natureza=ALVO[m], f_hz=round(f[j], 4),
                               zeta=round(z, 4), mac_complexo=round(mc, 3)))
    d = pd.DataFrame(linhas)
    d.to_csv(RAIZ / "03_RESULTADOS" / "metricas" / "analise_modal.csv", index=False)
    print(d.to_string(index=False))
    W = 2 * np.pi * f0[-1] * doe.dt
    print("\nmodo mais alto: %.1f Hz; a dt = %.3f s recebe %.1f pontos por periodo e aparece "
          "com periodo %.1f %% mais longo" % (f0[-1], doe.dt, 1 / (f0[-1] * doe.dt),
                                              100 * (W / (2 * np.arctan(W / 2)) - 1)))


if __name__ == "__main__":
    main()
