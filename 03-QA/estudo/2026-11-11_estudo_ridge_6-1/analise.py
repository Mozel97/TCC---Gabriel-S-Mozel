"""
Estudo da Seção 6.1 (Desempenho da regressão de Ridge) — TCC Gabriel S. Mozel
==============================================================================
Testa, com os dados da campanha C_CV (mfcc_vcont), cada afirmação do texto:

  R0  reprodução da Tabela 4 (mesma partição, atributos e discretização)
  A1  a degradação desloca os coeficientes de forma monotônica e gradual
  A2  uma combinação linear basta (linear contra polinomial, kernel RBF, MLP, RF)
  A3  a excitação é estacionária: média e desvio do registro resumem o sinal
  A4  quanto cada resumo carrega: médias, desvios ou ambos
  B1  modelos flexíveis ajustam o treino e caem no teste (treino × teste)
  B2  com poucos dados, o flexível sofre mais (curva de aprendizado)
  B3  o que o flexível decora é o perfil de via (partição aleatória × por realização)
  B4  a PINN não alcança, nem no treino, o F1 do Ridge (varredura de épocas)
  C1  a vantagem vem da forma linear, não da penalização (varredura de alfa)

Uso:  python analise.py            (gera resultados.json nesta pasta; ~5 min)
Nada no TCC é alterado: lê os CSVs e o simulador e grava só nesta pasta.
"""
import json
import re
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
PY = RAIZ / "02-Scripts" / "Python"
DADOS = PY / "dados" / "mfcc_vcont"
sys.path.insert(0, str(PY / "pipeline_final"))

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, RidgeCV
from sklearn.metrics import f1_score
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler

ASSENTO = [f"mfcc_assento_{j}_{s}" for j in range(10) for s in ("mean", "std")]
NOMES = [f"c{j} {'média' if s == 'mean' else 'desvio'}" for j in range(10) for s in ("mean", "std")]
GRADE = np.logspace(-2, 3, 20)               # grade de alfa do sistema final
RES = {}


# --------------------------------------------------------------------- dados
def carregar():
    return pd.concat([pd.read_csv(p) for p in sorted(DADOS.glob("mfcc_seed*.csv"))], ignore_index=True)


df = carregar()
NIV = np.array(sorted(df.deg_pct.unique()))
SEEDS = sorted(df.seed_base.unique())
OHE = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]]).fit(df[["pista_cn"]])


def montar(d):
    """Os 26 atributos da Tabela 4: 20 MFCC do assento, v, v² e a classe real em one-hot."""
    return np.hstack([d[ASSENTO].values, d[["vel_kmh"]].values, d[["vel_kmh"]].values ** 2,
                      OHE.transform(d[["pista_cn"]])])


def para_classe(c):
    return NIV[np.abs(np.asarray(c)[:, None] - NIV[None, :]).argmin(1)]


def f1(y, p):
    return float(f1_score(y, p, average="macro", labels=NIV, zero_division=0))


def metr(y, cls, cont=None):
    m = dict(erro_pp=float(np.abs(cls - y).mean()), f1=f1(y, cls), exato=float(100 * (cls == y).mean()))
    if cont is not None:
        m["mae_cont"] = float(np.abs(cont - y).mean())
        m["rmse_cont"] = float(np.sqrt(((cont - y) ** 2).mean()))
    return m


def particao(seeds_tr, seeds_te):
    tr, te = df[df.seed_base.isin(seeds_tr)], df[df.seed_base.isin(seeds_te)]
    Xtr, Xte = montar(tr), montar(te)
    sc = StandardScaler().fit(Xtr)
    return sc.transform(Xtr), sc.transform(Xte), tr.deg_pct.values, te.deg_pct.values, Xtr, Xte


S_TR, S_VA, S_TE = SEEDS[:18], SEEDS[18:24], SEEDS[24:]
Ztr, Zte, ytr, yte, Xtr, Xte = particao(S_TR, S_TE)
_, Zva, _, yva, _, Xva = particao(S_TR, S_VA)


# --------------------------------------------------------------------- modelos
def ajustar(nome, Ztr_, ytr_, Xtr_, n_arv=400):
    if nome == "Ridge":
        return RidgeCV(alphas=GRADE).fit(Ztr_, ytr_)
    if nome == "RF regressão":
        return RandomForestRegressor(n_estimators=n_arv, random_state=42, n_jobs=4).fit(Xtr_, ytr_)
    if nome == "RF classificação":
        return RandomForestClassifier(n_estimators=n_arv, random_state=42, n_jobs=4).fit(Xtr_, ytr_)
    if nome == "Logística":
        return LogisticRegression(C=1.0, max_iter=5000).fit(Ztr_, ytr_)
    raise ValueError(nome)


def prever(nome, m, Z, X):
    """Devolve (classe discretizada, valor contínuo ou None)."""
    if nome in ("Ridge",):
        c = m.predict(Z); return para_classe(c), c
    if nome == "RF regressão":
        c = m.predict(X); return para_classe(c), c
    if nome == "RF classificação":
        return m.predict(X), None
    return m.predict(Z), None


MODELOS = ["Ridge", "RF regressão", "RF classificação", "Logística"]


# --------------------------------------------------------------------- PINN (mesma do TCC)
def classe_pinn():
    import torch, torch.nn as nn
    src = (PY / "3_modelos" / "PINN_Degradacao_Pipeline.py").read_text()
    ini = src.index("class PINNDegradacao"); fim = src.index("# ===", ini)
    ns = {"nn": nn, "torch": torch, "N_CLASSES": len(NIV)}
    for c in ("HIDDEN", "EMB_DIM", "DROPOUT"):
        v = re.search(rf"^{c}\s*=\s*([0-9.]+)", src, re.M).group(1)
        ns[c] = float(v) if "." in v else int(v)
    exec(compile(src[ini:fim], "PINN", "exec"), ns)
    return ns["PINNDegradacao"]


def treinar_pinn(epocas_aval, semente=42):
    """Treina como em comparacao_so_assento.py (Adam 1e-3, wd 1e-4, lote inteiro) e
    avalia F1 de treino e de teste nas épocas pedidas."""
    import torch
    P = classe_pinn()
    torch.manual_seed(semente)
    idx = {v: i for i, v in enumerate(NIV)}
    yc = torch.tensor([idx[v] for v in ytr])
    s_tr = torch.tensor(np.sqrt(ytr / 100.0), dtype=torch.float32)
    Xt, Xe = torch.tensor(Ztr, dtype=torch.float32), torch.tensor(Zte, dtype=torch.float32)
    m = P(n_feats=Ztr.shape[1], n_classes=len(NIV))
    opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-4)
    ce = torch.nn.CrossEntropyLoss()
    out_l = []
    for ep in range(1, max(epocas_aval) + 1):
        m.train(); opt.zero_grad()
        o = m(Xt)
        lg, sh = (o[0], o[1]) if isinstance(o, tuple) else (o, None)
        perda = ce(lg, yc)
        if sh is not None:
            perda = perda + 0.1 * ((sh.squeeze() - s_tr) ** 2).mean()
        perda.backward(); opt.step()
        if ep in epocas_aval:
            m.eval()
            with torch.no_grad():
                lt = m(Xt); lt = lt[0] if isinstance(lt, tuple) else lt
                le = m(Xe); le = le[0] if isinstance(le, tuple) else le
            pt, pe = NIV[lt.argmax(1).numpy()], NIV[le.argmax(1).numpy()]
            out_l.append(dict(epocas=ep, f1_treino=f1(ytr, pt), f1_teste=f1(yte, pe),
                              erro_teste=float(np.abs(pe - yte).mean())))
    return out_l


# ===================================================================== R0 + B1
def r0_b1():
    linhas = []
    for nome in MODELOS:
        m = ajustar(nome, Ztr, ytr, Xtr)
        pc, cc = prever(nome, m, Zte, Xte)
        pt, _ = prever(nome, m, Ztr, Xtr)
        linhas.append(dict(modelo=nome, **metr(yte, pc, cc), f1_treino=f1(ytr, pt)))
    p = treinar_pinn([400])[0]
    linhas.append(dict(modelo="PINN", erro_pp=p["erro_teste"], f1=p["f1_teste"], f1_treino=p["f1_treino"]))
    tcc = pd.read_csv(RAIZ / "03-QA" / "metricas" / "comparacao_so_assento_10pp_mfcc_vcont.csv")
    RES["R0"] = dict(reproducao=linhas, tcc=tcc.to_dict(orient="records"))


# ===================================================================== A1
def a1():
    """Monotonicidade dentro de cada perfil: os seis níveis de um mesmo (semente, classe,
    velocidade) compartilham o perfil de via, então a variação é só da degradação."""
    g = df.groupby(["seed_base", "pista_cn", "vel_kmh"])
    tab = []
    for col, nome in zip(ASSENTO, NOMES):
        rhos = []
        for _, d in g:
            d = d.sort_values("deg_pct")
            rhos.append(spearmanr(d.deg_pct, d[col]).statistic)
        rhos = np.array(rhos)
        # mudança pareada 100 % -> 50 %, em desvios-padrão do perfil (dispersão entre perfis a 100 %)
        dif = g.apply(lambda d: d.loc[d.deg_pct == 50, col].values[0] - d.loc[d.deg_pct == 100, col].values[0])
        ruido = df[df.deg_pct == 100].groupby(["pista_cn"])[col].std().mean()
        tab.append(dict(atributo=nome, rho_mediana=float(np.median(rhos)),
                        frac_monotonico=float(np.mean(np.abs(rhos) > 0.999)),
                        frac_rho09=float(np.mean(np.abs(rhos) >= 0.9)),
                        efeito_sobre_ruido=float(abs(dif.mean()) / ruido)))
    tab.sort(key=lambda r: -abs(r["rho_mediana"]))
    # curvas médias da mudança pareada (em relação a 100 %), nos 4 atributos mais monotônicos
    curvas = {}
    for r in tab[:4]:
        col = ASSENTO[NOMES.index(r["atributo"])]
        base = df[df.deg_pct == 100].set_index(["seed_base", "pista_cn", "vel_kmh"])[col]
        z = df.set_index(["seed_base", "pista_cn", "vel_kmh"])
        delta = (z[col] - base.reindex(z.index).values) / df[col].std()
        med = delta.groupby(z.deg_pct.values).mean()
        x = med.index.values.astype(float); yv = med.values
        a, b = np.polyfit(x, yv, 1); r2 = 1 - ((yv - (a * x + b)) ** 2).sum() / ((yv - yv.mean()) ** 2).sum()
        curvas[r["atributo"]] = dict(niveis=x.tolist(), delta=yv.tolist(), r2_linear=float(r2))
    RES["A1"] = dict(tabela=tab, curvas=curvas, n_grupos=int(g.ngroups))


# ===================================================================== A2
def a2():
    """Mesmos 26 atributos, formas cada vez mais flexíveis; hiperparâmetros na validação."""
    out = []
    # linear
    m = RidgeCV(alphas=GRADE).fit(Ztr, ytr); c = m.predict(Zte)
    out.append(dict(modelo="Ridge linear", **metr(yte, para_classe(c), c),
                    f1_treino=f1(ytr, para_classe(m.predict(Ztr))), n_param=27))
    # polinomial de grau 2 (todos os produtos entre pares)
    pf = PolynomialFeatures(2, include_bias=False).fit(Ztr)
    Ptr, Pva, Pte = pf.transform(Ztr), pf.transform(Zva), pf.transform(Zte)
    sp = StandardScaler().fit(Ptr); Ptr, Pva, Pte = sp.transform(Ptr), sp.transform(Pva), sp.transform(Pte)
    best = min(np.logspace(-2, 5, 22), key=lambda a: np.abs(Ridge(alpha=a).fit(Ptr, ytr).predict(Pva) - yva).mean())
    m = Ridge(alpha=best).fit(Ptr, ytr); c = m.predict(Pte)
    out.append(dict(modelo="Ridge polinomial (grau 2)", **metr(yte, para_classe(c), c),
                    f1_treino=f1(ytr, para_classe(m.predict(Ptr))), n_param=Ptr.shape[1] + 1, alfa=float(best)))
    # kernel RBF
    cand = [(a, gm) for a in (0.01, 0.1, 1.0, 10.0) for gm in (0.001, 0.003, 0.01, 0.03, 0.1)]
    best = min(cand, key=lambda p: np.abs(KernelRidge(alpha=p[0], kernel="rbf", gamma=p[1])
                                         .fit(Ztr, ytr).predict(Zva) - yva).mean())
    m = KernelRidge(alpha=best[0], kernel="rbf", gamma=best[1]).fit(Ztr, ytr); c = m.predict(Zte)
    out.append(dict(modelo="Kernel RBF", **metr(yte, para_classe(c), c),
                    f1_treino=f1(ytr, para_classe(m.predict(Ztr))), alfa=best[0], gamma=best[1]))
    # MLP (rede neural de regressão)
    cand = [(h, a) for h in ((32,), (64, 64)) for a in (1e-4, 1e-2, 1.0)]
    def mlp(p):
        return MLPRegressor(hidden_layer_sizes=p[0], alpha=p[1], max_iter=3000, early_stopping=True,
                            random_state=0).fit(Ztr, ytr)
    best = min(cand, key=lambda p: np.abs(mlp(p).predict(Zva) - yva).mean())
    m = mlp(best); c = m.predict(Zte)
    out.append(dict(modelo="Rede neural (MLP)", **metr(yte, para_classe(c), c),
                    f1_treino=f1(ytr, para_classe(m.predict(Ztr))), camadas=str(best[0]), alfa=best[1]))
    # Random Forest de regressão
    m = RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=4).fit(Xtr, ytr); c = m.predict(Xte)
    out.append(dict(modelo="Random Forest (regressão)", **metr(yte, para_classe(c), c),
                    f1_treino=f1(ytr, para_classe(m.predict(Xtr)))))
    # calibração do Ridge linear: média e desvio da estimativa por nível
    m = RidgeCV(alphas=GRADE).fit(Ztr, ytr); c = m.predict(Zte)
    cal = [dict(nivel=int(n), media=float(c[yte == n].mean()), dp=float(c[yte == n].std())) for n in NIV]
    RES["A2"] = dict(modelos=out, calibracao_ridge=cal)


# ===================================================================== A3 (simulação)
def _sim(args):
    import simulador as sim, mfcc
    pista, seed, deg = args
    _, a8 = sim.simular(pista, 60.0, deg, seed)
    fb = mfcc.build_mel_filterbank(5000, 1000.0)
    return pista, seed, deg, mfcc.mfcc_frames(a8, 1000.0, fb, 5000, 2500)


def a3():
    tarefas = [(p, s, d) for p in range(4) for s in (9101, 9102, 9103, 9104) for d in (100, 90, 80, 70, 60, 50)]
    with Pool(4) as pool:
        res = pool.map(_sim, tarefas)
    F = {(p, s, d): fr for p, s, d, fr in res}
    tab = []
    for j in range(10):
        deriva, passo, dentro = [], [], []
        for p in range(4):
            for s in (9101, 9102, 9103, 9104):
                medias = []
                for d in (100, 90, 80, 70, 60, 50):
                    fr = F[(p, s, d)][:, j]
                    deriva.append(abs(fr[:5].mean() - fr[6:].mean()))
                    dentro.append(fr.std())
                    medias.append(fr.mean())
                passo += list(np.abs(np.diff(medias)))
        tab.append(dict(coef=f"c{j}", deriva_mediana=float(np.median(deriva)),
                        passo_nivel_mediano=float(np.median(passo)),
                        razao=float(np.median(deriva) / np.median(passo))))
    # trajetória de c0 por quadro, classe B, primeira semente, 100/70/50 %
    t = (np.arange(F[(1, 9101, 100)].shape[0]) * 2.5 + 2.5).tolist()
    traj = {str(d): F[(1, 9101, d)][:, 0].tolist() for d in (100, 70, 50)}
    RES["A3"] = dict(tabela=tab, trajetoria_c0=dict(t=t, series=traj), n_registros=len(tarefas),
                     n_quadros=int(F[(1, 9101, 100)].shape[0]))


# ===================================================================== A4
def a4():
    """Médias e desvios contra só médias e só desvios, com v, v² e a classe, no Ridge."""
    out = []
    for nome, cols in (("médias e desvios (20)", ASSENTO),
                       ("só médias (10)", [c for c in ASSENTO if c.endswith("mean")]),
                       ("só desvios (10)", [c for c in ASSENTO if c.endswith("std")])):
        def M(d):
            return np.hstack([d[cols].values, d[["vel_kmh"]].values, d[["vel_kmh"]].values ** 2,
                              OHE.transform(d[["pista_cn"]])])
        tr, te = df[df.seed_base.isin(S_TR)], df[df.seed_base.isin(S_TE)]
        sc = StandardScaler().fit(M(tr))
        m = RidgeCV(alphas=GRADE).fit(sc.transform(M(tr)), tr.deg_pct.values)
        c = m.predict(sc.transform(M(te)))
        out.append(dict(atributos=nome, **metr(te.deg_pct.values, para_classe(c), c)))
    RES["A4"] = out


# ===================================================================== B2
def b2():
    rng = np.random.default_rng(0)
    out = []
    for k in (3, 6, 9, 12, 15, 18):
        reps = 1 if k == 18 else 5
        for r in range(reps):
            st = S_TR if k == 18 else list(rng.choice(S_TR, k, replace=False))
            Zt, Ze, yt, ye, Xt, Xe = particao(st, S_TE)
            for nome in MODELOS:
                m = ajustar(nome, Zt, yt, Xt, n_arv=200)
                pc, _ = prever(nome, m, Ze, Xe); pt, _ = prever(nome, m, Zt, Xt)
                out.append(dict(k=k, rep=r, modelo=nome, erro_teste=float(np.abs(pc - ye).mean()),
                                erro_treino=float(np.abs(pt - yt).mean()), f1_teste=f1(ye, pc)))
    d = pd.DataFrame(out)
    agg = d.groupby(["modelo", "k"]).agg(erro_teste=("erro_teste", "mean"), dp=("erro_teste", "std"),
                                          erro_treino=("erro_treino", "mean")).reset_index()
    RES["B2"] = agg.fillna(0).to_dict(orient="records")


# ===================================================================== B3
def b3():
    rng = np.random.default_rng(1)
    out = []
    for r in range(5):
        # por realização: 18 sementes de treino e 6 de teste, sorteadas
        perm = list(rng.permutation(SEEDS)); st, se = perm[:18], perm[24:]
        Zt, Ze, yt, ye, Xt, Xe = particao(st, se)
        # aleatória: as mesmas quantidades, mas sorteando simulações (perfis nos dois lados)
        idx = rng.permutation(len(df)); ntr, nte = 2592, 864
        dtr, dte = df.iloc[idx[:ntr]], df.iloc[idx[-nte:]]
        Xa, Xb = montar(dtr), montar(dte); sc = StandardScaler().fit(Xa)
        Za, Zb, ya, yb = sc.transform(Xa), sc.transform(Xb), dtr.deg_pct.values, dte.deg_pct.values
        for nome in MODELOS:
            m = ajustar(nome, Zt, yt, Xt, n_arv=200); pc, _ = prever(nome, m, Ze, Xe)
            out.append(dict(rep=r, modelo=nome, particao="por realização", erro=float(np.abs(pc - ye).mean()), f1=f1(ye, pc)))
            m = ajustar(nome, Za, ya, Xa, n_arv=200); pc, _ = prever(nome, m, Zb, Xb)
            out.append(dict(rep=r, modelo=nome, particao="aleatória", erro=float(np.abs(pc - yb).mean()), f1=f1(yb, pc)))
    d = pd.DataFrame(out)
    RES["B3"] = d.groupby(["modelo", "particao"]).agg(erro=("erro", "mean"), dp=("erro", "std"),
                                                      f1=("f1", "mean")).reset_index().to_dict(orient="records")


# ===================================================================== B4
def b4():
    RES["B4"] = treinar_pinn([50, 100, 200, 400, 800, 1600, 3200])


# ===================================================================== C1
def c1():
    alfas = np.logspace(-6, 4, 41)
    rcv = RidgeCV(alphas=alfas, store_cv_results=True).fit(Ztr, ytr)
    loo_rmse = np.sqrt(rcv.cv_results_.mean(axis=0))
    out = []
    for a, lr in zip(alfas, loo_rmse):
        c = Ridge(alpha=a).fit(Ztr, ytr).predict(Zte)
        out.append(dict(alfa=float(a), loo_rmse=float(lr), **metr(yte, para_classe(c), c)))
    c = LinearRegression().fit(Ztr, ytr).predict(Zte)
    ols = metr(yte, para_classe(c), c)
    escolhido = float(RidgeCV(alphas=GRADE).fit(Ztr, ytr).alpha_)
    RES["C1"] = dict(varredura=out, ols=ols, alfa_escolhido=escolhido, grade=[float(GRADE[0]), float(GRADE[-1])])


if __name__ == "__main__":
    t0 = time.time()
    etapas = (("R0/B1", r0_b1), ("A1", a1), ("A2", a2), ("A3", a3), ("A4", a4), ("B2", b2), ("B3", b3),
              ("B4", b4), ("C1", c1))
    if len(sys.argv) > 1:                      # refaz só as etapas pedidas, mantendo as demais
        RES.update(json.load(open(AQUI / "resultados.json")))
        etapas = [e for e in etapas if e[0] in sys.argv[1:]]
    for nome, f in etapas:
        t = time.time(); f(); print(f"{nome}: {time.time() - t:.0f} s", flush=True)
    RES["meta"] = dict(campanha="C_CV (mfcc_vcont)", treino=len(ytr), validacao=len(yva), teste=len(yte),
                       sementes_teste=[int(s) for s in S_TE], tempo_s=round(time.time() - t0))
    json.dump(RES, open(AQUI / "resultados.json", "w"), ensure_ascii=False, indent=1)
    print("ok", AQUI / "resultados.json")
