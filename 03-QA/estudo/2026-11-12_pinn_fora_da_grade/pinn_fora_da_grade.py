"""
PINN fora da grade: a Figura 6 separa formulação de modelo? — TCC Gabriel S. Mozel
==================================================================================
A Figura 6 compara o Ridge (regressão, saída contínua) com a PINN (classificação,
6 rótulos). Nos níveis fora da grade (55, 63, 73, 81, 88, 95 %), um classificador
perfeito ainda erra 3,17 p.p., porque só pode responder 50, 60, ..., 100. Este
script separa os dois efeitos usando a cabeça física da própria PINN, que estima
s = √(integridade/100) de forma contínua:

  variantes   PINN classes (argmax)   e   PINN contínua (100·ŝ²)
  épocas      400 (Tabela 4 e Figura 6)   e   3.200
  sementes    42 (a do TCC) a 46

Avalia em dois conjuntos, como o TCC:
  - C_GV  (Figura 6): 432 simulações fora da grade, classe de via PREDITA pelo Estágio 1
  - C_CV teste (Tabela 4): 864 simulações, classe de via REAL

Uso:  python pinn_fora_da_grade.py      (~2 min; grava só nesta pasta)
"""
import copy
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import torch

warnings.filterwarnings("ignore")
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
PY = RAIZ / "02-Scripts" / "Python"
sys.path.insert(0, str(PY)); sys.path.insert(0, str(PY / "4_avaliacao"))
import caminhos as C                       # noqa: E402
import Teste_ForaDaGrade as tf             # noqa: E402  Ridge da cascata, PINN e estilo das figuras
import matplotlib.pyplot as plt            # noqa: E402  (já configurado por tf)
from sklearn.metrics import f1_score       # noqa: E402
from sklearn.preprocessing import OneHotEncoder, StandardScaler  # noqa: E402

ASS = [f"mfcc_assento_{j}_{s}" for j in range(10) for s in ("mean", "std")]
SEMENTES, EPOCAS = [42, 43, 44, 45, 46], [400, 3200]

# ------------------------------------------------------------------ dados
cv = pd.concat([pd.read_csv(p) for p in sorted((C.DADOS / "mfcc_vcont").glob("mfcc_seed*.csv"))], ignore_index=True)
s = sorted(cv.seed_base.unique()); n = len(s)
tr = cv[cv.seed_base.isin(s[:int(n * .6)])]; te = cv[cv.seed_base.isin(s[int(n * .8):])]
NIV = np.array(sorted(cv.deg_pct.unique()))
ohe = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]])


def montar(d, pista, fit=False):
    oh = ohe.fit_transform(pd.DataFrame({"pista_cn": pista})) if fit else ohe.transform(pd.DataFrame({"pista_cn": pista}))
    return np.hstack([d[ASS].values, d[["vel_kmh"]].values, d[["vel_kmh"]].values ** 2, oh])


Xtr = montar(tr, tr.pista_cn.values, fit=True); sc = StandardScaler().fit(Xtr)
Ztr, ytr = sc.transform(Xtr), tr.deg_pct.values
Zte, yte = sc.transform(montar(te, te.pista_cn.values)), te.deg_pct.values          # classe real (Tabela 4)

gv = pd.concat([pd.read_csv(p) for p in sorted((C.DADOS / "mfcc_offgrid_vcont").glob("mfcc_seed*.csv"))], ignore_index=True)
gv = tf.predizer_vcont(gv)                     # Ridge do sistema final e PINN salva do TCC, classe predita
Zgv, ygv = sc.transform(montar(gv, gv.pista_pred.values)), gv.deg_pct.values
PISO = float(np.mean(np.abs(ygv[:, None] - NIV[None, :]).min(1)))   # classificador perfeito na C_GV


def f1(y, p):
    return float(f1_score(y, p, average="macro", labels=NIV, zero_division=0))


def para_classe(c):
    return NIV[np.abs(np.asarray(c)[:, None] - NIV[None, :]).argmin(1)]


# ------------------------------------------------------------------ treino (como comparacao_so_assento.py)
def treinar(semente):
    torch.manual_seed(semente)
    idx = {v: i for i, v in enumerate(NIV)}
    yc = torch.tensor([idx[v] for v in ytr])
    s_tr = torch.tensor(np.sqrt(ytr / 100.0), dtype=torch.float32)
    Xt = torch.tensor(Ztr, dtype=torch.float32)
    m = tf.PINNDegradacao(Ztr.shape[1], 64, 32, 0.3, len(NIV))
    opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-4)
    ce = torch.nn.CrossEntropyLoss()
    estados = {}
    for ep in range(1, max(EPOCAS) + 1):
        m.train(); opt.zero_grad()
        lg, sh = m(Xt)
        perda = ce(lg, yc) + 0.1 * ((sh.squeeze() - s_tr) ** 2).mean()
        perda.backward(); opt.step()
        if ep in EPOCAS:
            estados[ep] = copy.deepcopy(m.state_dict())
    return m, estados


def prever(m, Z):
    m.eval()
    with torch.no_grad():
        lg, sh = m(torch.tensor(Z, dtype=torch.float32))
    return NIV[lg.argmax(1).numpy()], 100.0 * sh.numpy() ** 2      # classes, contínua


# ------------------------------------------------------------------ rodadas
linhas, guard = [], {}
t0 = time.time()
for sem in SEMENTES:
    m, est = treinar(sem)
    for ep in EPOCAS:
        m.load_state_dict(est[ep])
        cls_gv, cont_gv = prever(m, Zgv); cls_te, cont_te = prever(m, Zte); cls_tr, cont_tr = prever(m, Ztr)
        for saida, p_gv, p_te, p_tr in (("classes", cls_gv, cls_te, cls_tr),
                                        ("contínua", cont_gv, para_classe(cont_te), para_classe(cont_tr))):
            linha = dict(semente=sem, epocas=ep, saida=saida,
                         gv_erro=float(np.abs(p_gv - ygv).mean()), gv_valores=int(len(np.unique(np.round(p_gv, 6)))),
                         te_erro_disc=float(np.abs(p_te - yte).mean()), te_f1=f1(yte, p_te), tr_f1=f1(ytr, p_tr))
            if saida == "contínua":
                linha["te_mae_cont"] = float(np.abs(cont_te - yte).mean())
            linhas.append(linha)
        if sem == 42:
            guard[ep] = dict(classes=cls_gv, continua=cont_gv)
    print(f"semente {sem}: {time.time() - t0:.0f} s", flush=True)

d = pd.DataFrame(linhas)
# confere a reprodução: semente 42, 400 épocas, classes = PINN salva da Figura 6
repro = bool(np.array_equal(guard[400]["classes"], gv.pinn.values))
ridge = dict(gv_erro=float(np.abs(gv.ridge - gv.deg_pct).mean()), gv_valores=int(gv.ridge.nunique()))
pinn_salva = float(np.abs(gv.pinn - gv.deg_pct).mean())
agg = (d.groupby(["saida", "epocas"])
         .agg(gv_erro=("gv_erro", "mean"), gv_dp=("gv_erro", "std"), te_erro_disc=("te_erro_disc", "mean"),
              te_dp=("te_erro_disc", "std"), te_f1=("te_f1", "mean"), tr_f1=("tr_f1", "mean"),
              te_mae_cont=("te_mae_cont", "mean"))
         .reset_index())
por_nivel = {}
for nome, v in (("ridge", gv.ridge.values), ("classes_3200", guard[3200]["classes"]),
                ("continua_3200", guard[3200]["continua"]), ("classes_400", guard[400]["classes"]),
                ("continua_400", guard[400]["continua"])):
    por_nivel[nome] = {int(k): float(np.abs(v[ygv == k] - k).mean()) for k in np.unique(ygv)}
json.dump(dict(piso_classificador=PISO, ridge=ridge, pinn_salva_fig6=pinn_salva, reproduz_fig6=repro,
               resumo=agg.to_dict(orient="records"), rodadas=linhas, erro_por_nivel=por_nivel),
          open(AQUI / "resultados.json", "w"), ensure_ascii=False, indent=1)
agg.to_csv(AQUI / "resumo.csv", index=False, float_format="%.4f")
print(f"piso de um classificador perfeito na C_GV: {PISO:.3f} p.p.")
print(f"Ridge (sistema final): {ridge['gv_erro']:.3f} p.p. | PINN salva (Figura 6): {pinn_salva:.3f} | reproduz: {repro}")
print(agg.round(3).to_string(index=False))

pd.DataFrame(dict(deg_pct=ygv, pista_cn=gv.pista_cn.values, pista_pred=gv.pista_pred.values, ridge=gv.ridge.values,
                  pinn_classes_400=guard[400]["classes"], pinn_continua_400=guard[400]["continua"],
                  pinn_classes_3200=guard[3200]["classes"], pinn_continua_3200=guard[3200]["continua"])
             ).to_csv(AQUI / "predicoes_cgv_semente42.csv", index=False, float_format="%.4f")

# ------------------------------------------------------------------ figura (semente 42), estilo da Figura 6
jit = (np.random.default_rng(0).random(len(gv)) - .5) * 2.4
paineis = [("(a) Ridge: saída contínua", gv.ridge.values, tf.AZUL),
           ("(b) PINN, 400 épocas: classes", guard[400]["classes"], tf.LARANJA),
           ("(c) PINN, 3.200 épocas: classes", guard[3200]["classes"], tf.LARANJA),
           ("(d) PINN, 3.200 épocas: saída contínua", guard[3200]["continua"], "#8A5CC2")]
fig, axs = plt.subplots(2, 2, figsize=(7.6, 6.4), sharex=True, sharey=True)
for ax, (tit, v, cor) in zip(axs.ravel(), paineis):
    for g in tf.GRADE:
        ax.axhline(g, color=tf.GRID, lw=.8, zorder=0); ax.axvline(g, color=tf.GRID, lw=.8, zorder=0)
    ax.scatter(gv.deg_pct + jit, v, s=6, alpha=.20, color=cor, edgecolors="none", zorder=3)
    med = pd.Series(v).groupby(gv.deg_pct.values).mean()
    ax.plot(med.index, med.values, "-o", color=cor, lw=2, ms=5, zorder=5, label="média por nível")
    ax.plot([50, 100], [50, 100], "--", color=tf.CINZA, lw=1.2, zorder=4, label="ideal")
    e = np.abs(v - ygv).mean()
    ax.text(0.97, 0.05, "erro " + f"{e:.2f}".replace(".", ",") + " p.p.", transform=ax.transAxes, ha="right", fontsize=9)
    ax.set_title(tit, loc="left", fontsize=10)
    ax.set_xticks(np.unique(ygv)); ax.set_xlim(50, 100); ax.set_ylim(40, 106)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
for ax in axs[1]:
    ax.set_xlabel("Integridade real [%]")
for ax in axs[:, 0]:
    ax.set_ylabel("Integridade estimada [%]")
fig.tight_layout()
fig.savefig(AQUI / "comparacao_4_paineis.png", dpi=200); plt.close(fig)
print("ok", AQUI)
