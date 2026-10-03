"""
=============================================================================
FIGURA DO MODELO FINAL — configuracao de sensor unico (assento)
=============================================================================
Matrizes de confusao dos dois estagios do sistema final, no conjunto de teste
(864 simulacoes, 6 campanhas cujos perfis de via nenhum modelo viu).

Fonte dos dados, sem qualquer valor digitado a mao:
    TCC_Final/03_RESULTADOS/metricas/so_assento_mfcc_vcont.json (execucao definitiva, 10/09 13:05)

    fig20_modelo_final_assento.png

Uso:  python Figura_ModeloFinal_SoAssento.py
=============================================================================
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent
BASE = RAIZ.parent / "TCC_Final" / "03_RESULTADOS"
FIG = BASE / "figuras"
FIG.mkdir(parents=True, exist_ok=True)

CINZA, GRID, TINTA = "#52514e", "#dcdbd6", "#0b0b0b"

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": CINZA, "text.color": TINTA,
    "xtick.color": CINZA, "ytick.color": CINZA,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

d = json.loads((BASE / "metricas" / "so_assento_mfcc_vcont.json").read_text())
e1 = d["estagio1"]["Teste"]
e2 = d["estagio2"]["Teste — pista predita (cascata)"]
niveis = d["niveis"]


def matriz(ax, cm, rotulos, titulo, cmap):
    cm = np.asarray(cm, dtype=float)
    pct = cm / cm.sum(axis=1, keepdims=True) * 100
    ax.imshow(pct, cmap=cmap, vmin=0, vmax=100)
    n = len(rotulos)
    for i in range(n):
        for j in range(n):
            if cm[i, j] == 0:
                continue
            ax.text(j, i, f"{int(cm[i, j])}", ha="center", va="center",
                    fontsize=8.5, color="white" if pct[i, j] > 55 else TINTA,
                    fontweight="bold" if i == j else "normal")
    ax.set_xticks(range(n)); ax.set_xticklabels(rotulos)
    ax.set_yticks(range(n)); ax.set_yticklabels(rotulos)
    ax.set_xlabel("predito"); ax.set_ylabel("real")
    ax.set_title(titulo, pad=9)
    ax.set_xticks(np.arange(-.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.4)
    ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.1),
                               gridspec_kw={"width_ratios": [1, 1.42]})

matriz(ax1, e1["cm"], ["A", "B", "C", "D"],
       f"(a) Estágio 1 — classe da via\nacurácia {e1['acuracia']:.2f} %"
       f" · F1 macro {e1['f1_macro']:.4f}", "Blues")

matriz(ax2, e2["cm"], [f"{v}" for v in niveis],
       f"(b) Estágio 2 — saúde da suspensão [%]\nerro {e2['mae_continuo']:.2f} p.p."
       f" · {e2['dentro_1_classe']:.2f} % dentro de ±1 faixa", "Oranges")

fig.tight_layout()
saida = FIG / "fig20_modelo_final_assento.png"
fig.savefig(saida, dpi=200, bbox_inches="tight")
print(f"gravado: {saida}")
print(f"  Estágio 1: acurácia {e1['acuracia']:.2f} % | F1 {e1['f1_macro']:.4f}")
print(f"  Estágio 2: erro {e2['mae_continuo']:.4f} p.p. | R² {e2['r2']:.4f} | "
      f"rho {e2['spearman']:.4f} | exato {e2['acuracia']:.2f} % | "
      f"±1 {e2['dentro_1_classe']:.2f} %")
