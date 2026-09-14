"""
=============================================================================
LINHAS DE BASE, TESTE DE PERMUTACAO E VALIDACAO CRUZADA
=============================================================================
Tres perguntas que o trabalho nao respondia:

  1. O erro de 3,19 p.p. e bom em relacao a que? Um numero sem referencia nao
     tem escala. Comparam-se aqui quatro previsores triviais que nao usam o
     sinal, ou o usam parcialmente.

  2. Ha vazamento? Se o modelo aprende algo real, embaralhar os rotulos deve
     degrada-lo ate a linha de base da media. Se nao degradar, ha atalho.

  3. Qual a incerteza de cada numero? Toda a avaliacao do trabalho repousa
     numa unica particao. A validacao cruzada por semente da media e desvio,
     e permite dizer se uma diferenca de 0,1 p.p. entre configuracoes
     significa alguma coisa.

Opera sobre a campanha de velocidades continuas (`dados/mfcc_vcont`) e sobre a
configuracao final do trabalho: so o assento, cadeia de dois estagios.

Saidas:  linhas_de_base.json   e   fig24_linhas_de_base.png

Uso:  python linhas_de_base.py
=============================================================================
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[3]   # raiz do repositorio
DADOS = RAIZ / "Python" / "dados" / "mfcc_vcont"
SAIDA = RAIZ / "TCC_Final" / "03_RESULTADOS" / "metricas"
FIGS = RAIZ / "TCC_Final" / "03_FIGURAS"
FRAC_TR, FRAC_VA = 0.60, 0.20
SEED = 42
ALPHAS = np.logspace(-5, 2, 30)


def carregar():
    csvs = sorted(DADOS.glob("mfcc_seed*.csv"))
    df = pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)
    cols = [c for c in df.columns if c.startswith("mfcc_") and "assento" in c]
    return df, cols


def X1(d, cols):
    return np.column_stack([d[cols].values, d.vel_kmh, d.vel_kmh ** 2])


def ajustar(tr, cols, y=None):
    """Cadeia de dois estagios. `y` permite substituir o alvo (permutacao)."""
    alvo = tr.deg_pct.values if y is None else y
    sc1 = StandardScaler().fit(X1(tr, cols))
    clf = LogisticRegression(max_iter=8000).fit(sc1.transform(X1(tr, cols)), tr.pista_cn)
    ohe = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]]).fit(tr[["pista_cn"]])
    X2 = np.column_stack([X1(tr, cols), ohe.transform(tr[["pista_cn"]])])
    sc2 = StandardScaler().fit(X2)
    reg = RidgeCV(alphas=ALPHAS).fit(sc2.transform(X2), alvo)
    return clf, sc1, reg, sc2, ohe


def avaliar(m, te, cols):
    clf, sc1, reg, sc2, ohe = m
    pista_pred = clf.predict(sc1.transform(X1(te, cols)))
    acc = float((pista_pred == te.pista_cn.values).mean())
    saida = {}
    for nome, pista in (("real", te[["pista_cn"]]),
                        ("predita", pd.DataFrame({"pista_cn": pista_pred}))):
        X2 = np.column_stack([X1(te, cols), ohe.transform(pista)])
        p = reg.predict(sc2.transform(X2))
        saida[nome] = float(np.abs(p - te.deg_pct.values).mean())
    return acc, saida["real"], saida["predita"]


def particao(seeds):
    n = len(seeds)
    a, b = int(round(FRAC_TR * n)), int(round(FRAC_VA * n))
    return seeds[:a], seeds[a:a + b], seeds[a + b:]


def main():
    df, cols = carregar()
    seeds = sorted(df.seed_base.unique())
    s_tr, s_va, s_te = particao(seeds)
    tr = df[df.seed_base.isin(s_tr)]
    te = df[df.seed_base.isin(s_te)]
    print(f"{len(df)} simulacoes, {len(seeds)} sementes "
          f"({len(s_tr)}/{len(s_va)}/{len(s_te)})\n")

    res = {"n_sim": len(df), "n_seeds": len(seeds)}

    # ------------------------------------------------------------------ 1
    print("=" * 66)
    print("1. LINHAS DE BASE  (erro absoluto medio no conjunto de teste)")
    print("=" * 66)
    rng = np.random.default_rng(SEED)
    y_te = te.deg_pct.values
    base = {}

    base["sorteio uniforme em [50, 100]"] = float(
        np.abs(rng.uniform(50, 100, len(y_te)) - y_te).mean())
    base["media do conjunto de treino"] = float(
        np.abs(tr.deg_pct.mean() - y_te).mean())

    # so velocidade: Ridge sobre [v, v^2] apenas
    Xv_tr = np.column_stack([tr.vel_kmh, tr.vel_kmh ** 2])
    Xv_te = np.column_stack([te.vel_kmh, te.vel_kmh ** 2])
    scv = StandardScaler().fit(Xv_tr)
    rv = RidgeCV(alphas=ALPHAS).fit(scv.transform(Xv_tr), tr.deg_pct)
    base["so velocidade e velocidade^2"] = float(
        np.abs(rv.predict(scv.transform(Xv_te)) - y_te).mean())

    # so a classe da via, sem MFCC
    ohe0 = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]]).fit(tr[["pista_cn"]])
    Xp_tr, Xp_te = ohe0.transform(tr[["pista_cn"]]), ohe0.transform(te[["pista_cn"]])
    rp = RidgeCV(alphas=ALPHAS).fit(Xp_tr, tr.deg_pct)
    base["so a classe da via"] = float(np.abs(rp.predict(Xp_te) - y_te).mean())

    m = ajustar(tr, cols)
    acc, mae_real, mae_pred = avaliar(m, te, cols)
    base["cadeia completa (26 atributos)"] = mae_real

    for k, v in sorted(base.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<40s} {v:7.2f} p.p.")
    print(f"\n  ganho sobre prever a media: "
          f"{base['media do conjunto de treino'] / mae_real:.1f}x")
    print(f"  acerto do Estagio 1: {100*acc:.2f} %")
    print(f"  cascata real (pista predita): {mae_pred:.2f} p.p.")
    res["linhas_de_base"] = base
    res["acc_estagio1"] = acc
    res["mae_cascata"] = mae_pred

    # ------------------------------------------------------------------ 2
    print("\n" + "=" * 66)
    print("2. TESTE DE PERMUTACAO  (5 repeticoes)")
    print("=" * 66)
    perm = []
    for i in range(5):
        r = np.random.default_rng(1000 + i)
        y_emb = r.permutation(tr.deg_pct.values)
        mp = ajustar(tr, cols, y=y_emb)
        perm.append(avaliar(mp, te, cols)[1])
    perm = np.array(perm)
    print(f"  rotulos reais        : {mae_real:6.2f} p.p.")
    print(f"  rotulos embaralhados : {perm.mean():6.2f} p.p. "
          f"(desvio {perm.std():.2f})")
    print(f"  razao                : {perm.mean()/mae_real:6.1f}x")
    res["permutacao"] = {"real": mae_real, "media": float(perm.mean()),
                         "desvio": float(perm.std()),
                         "razao": float(perm.mean() / mae_real)}

    # ------------------------------------------------------------------ 3
    print("\n" + "=" * 66)
    print("3. VALIDACAO CRUZADA POR SEMENTE  (k = 5, grupos disjuntos)")
    print("=" * 66)
    k = 5
    blocos = [seeds[i::k] for i in range(k)]
    acc_k, real_k, pred_k = [], [], []
    for i in range(k):
        s_te_k = blocos[i]
        s_tr_k = [s for j, b in enumerate(blocos) if j != i for s in b]
        tr_k = df[df.seed_base.isin(s_tr_k)]
        te_k = df[df.seed_base.isin(s_te_k)]
        a, r, p = avaliar(ajustar(tr_k, cols), te_k, cols)
        acc_k.append(a); real_k.append(r); pred_k.append(p)
        print(f"  dobra {i+1}: acerto {100*a:6.2f} %   "
              f"pista real {r:5.2f} p.p.   pista predita {p:5.2f} p.p.")
    for nome, v in (("acerto do Estagio 1 (%)", 100 * np.array(acc_k)),
                    ("erro com pista real (p.p.)", np.array(real_k)),
                    ("erro com pista predita (p.p.)", np.array(pred_k))):
        ic = 1.96 * v.std(ddof=1) / np.sqrt(k)
        print(f"\n  {nome:<32s} {v.mean():6.2f} +/- {v.std(ddof=1):.2f} "
              f"(IC95 {v.mean()-ic:.2f} a {v.mean()+ic:.2f})")
        res.setdefault("kfold", {})[nome] = {
            "media": float(v.mean()), "desvio": float(v.std(ddof=1)),
            "ic95": [float(v.mean() - ic), float(v.mean() + ic)],
            "dobras": [float(x) for x in v]}

    (SAIDA / "linhas_de_base.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n-> {SAIDA/'linhas_de_base.json'}")
    figura(res, FIGS / "fig24_linhas_de_base.png")


def figura(res, destino):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    destino.parent.mkdir(parents=True, exist_ok=True)
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.4),
                                        gridspec_kw={"width_ratios": [1.35, .85, 1]})

    b = res["linhas_de_base"]
    rot = {"sorteio uniforme em [50, 100]": "sorteio\nuniforme",
           "media do conjunto de treino": "média do\ntreino",
           "so velocidade e velocidade^2": "só $v$, $v^2$",
           "so a classe da via": "só a classe\nda via",
           "cadeia completa (26 atributos)": "cadeia\ncompleta"}
    ordem = sorted(b, key=lambda k: -b[k])
    cor = ["#b0b0b0"] * (len(ordem) - 1) + ["#1f4e79"]
    y = [b[k] for k in ordem]
    barras = ax1.bar(range(len(ordem)), y, color=cor, edgecolor="black", linewidth=.6)
    for r, v in zip(barras, y):
        ax1.text(r.get_x() + r.get_width() / 2, v + .35, f"{v:.2f}",
                 ha="center", fontsize=9)
    ax1.set_xticks(range(len(ordem)))
    ax1.set_xticklabels([rot[k] for k in ordem], fontsize=8.5)
    ax1.set_ylabel("erro absoluto médio [p.p.]")
    ax1.set_title("(a) o modelo contra previsores triviais", fontsize=10)
    ax1.set_ylim(0, max(y) * 1.18)
    ax1.grid(axis="y", alpha=.3)

    p = res["permutacao"]
    ax2.bar([0, 1], [p["real"], p["media"]],
            yerr=[0, 1.96 * p["desvio"]], capsize=6,
            color=["#1f4e79", "#c0504d"], edgecolor="black", linewidth=.6)
    for x, v in ((0, p["real"]), (1, p["media"])):
        ax2.text(x, v + .5, f"{v:.2f}", ha="center", fontsize=9)
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["rótulos\nreais", "rótulos\nembaralhados"], fontsize=9)
    ax2.set_ylabel("erro absoluto médio [p.p.]")
    ax2.set_title(f"(b) permutação — razão {p['razao']:.1f}×", fontsize=10)
    med = res["linhas_de_base"]["media do conjunto de treino"]
    ax2.axhline(med, ls="--", c="gray", lw=1)
    ax2.text(-0.45, med + .45, "linha da média", fontsize=8, c="gray", ha="left")
    ax2.set_ylim(0, p["media"] * 1.4)
    ax2.grid(axis="y", alpha=.3)

    kf = res["kfold"]["erro com pista predita (p.p.)"]
    kr = res["kfold"]["erro com pista real (p.p.)"]
    x = range(1, len(kr["dobras"]) + 1)
    ax3.plot(x, kr["dobras"], "o-", c="#1f4e79", label="pista real", ms=6)
    ax3.plot(x, kf["dobras"], "s--", c="#c0504d", label="pista predita", ms=6)
    for d, c in ((kr, "#1f4e79"), (kf, "#c0504d")):
        ax3.axhspan(d["ic95"][0], d["ic95"][1], color=c, alpha=.12)
        ax3.axhline(d["media"], c=c, lw=.8, alpha=.6)
    ax3.set_xticks(list(x))
    ax3.set_xlabel("dobra")
    ax3.set_ylabel("erro absoluto médio [p.p.]")
    ax3.set_title("(c) validação cruzada por semente ($k$ = 5)", fontsize=10)
    ax3.legend(fontsize=8, loc="upper left")
    ax3.grid(alpha=.3)
    lo = min(kr["dobras"] + kf["dobras"]); hi = max(kr["dobras"] + kf["dobras"])
    ax3.set_ylim(lo - .30 * (hi - lo), hi + .08 * (hi - lo))
    ax3.text(.98, .04,
             f"pista real   {kr['media']:.2f} $\\pm$ {kr['desvio']:.2f}\n"
             f"predita      {kf['media']:.2f} $\\pm$ {kf['desvio']:.2f}",
             transform=ax3.transAxes, ha="right", va="bottom", fontsize=8,
             bbox=dict(fc="white", ec="0.7", alpha=.9))

    fig.tight_layout()
    fig.savefig(destino, dpi=160)
    print(f"-> {destino}")


if __name__ == "__main__":
    main()
