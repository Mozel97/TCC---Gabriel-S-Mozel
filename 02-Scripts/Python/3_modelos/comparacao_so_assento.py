"""
=============================================================================
COMPARACAO DE MODELOS NA CONFIGURACAO DE SENSOR UNICO
=============================================================================
A comparacao sistematica do trabalho (Comparacao_Modelos.py) roda todas as
familias de modelo sobre os 46 atributos da configuracao de dois sensores.
Como o sistema final dispensa o chassi, faltava a mesma comparacao restrita
aos 26 atributos que o assento fornece:

    20 MFCC do assento + velocidade + velocidade^2 + classe da via (one-hot)

Nao se trata de rodar os modelos ja treinados sem o chassi — um modelo linear
tem um peso por atributo, fixado no ajuste, e 46 pesos nao recebem 26 entradas.
Aqui cada familia e REAJUSTADA sobre as 26 entradas, o que responde a pergunta
correta: qual formulacao e melhor QUANDO SO SE TEM O ASSENTO.

Mesmo particionamento por semente do restante do trabalho: 60 % treino,
20 % validacao, 20 % teste, com perfis de via ineditos no teste.

Uso:  python comparacao_so_assento.py [subdir] [passo_pp]
=============================================================================
"""
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.metrics import f1_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
DADOS = C.DADOS
MET = C.METRICAS

SUBDIR = sys.argv[1] if len(sys.argv) > 1 else "mfcc"
PASSO = int(sys.argv[2]) if len(sys.argv) > 2 else 10
ASSENTO = [f"mfcc_assento_{j}_{s}" for j in range(10) for s in ("mean", "std")]
EPOCAS_PINN = 3200   # épocas de treino da PINN (400 até 11/11/2026)


def carregar():
    csvs = sorted((DADOS / SUBDIR).glob("mfcc_seed*.csv"))
    if not csvs:
        raise SystemExit(f"nenhum CSV em {DADOS/SUBDIR}")
    return pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)


def particionar(df):
    s = sorted(df.seed_base.unique())
    n = len(s)
    return (df[df.seed_base.isin(s[:int(n * .6)])],
            df[df.seed_base.isin(s[int(n * .6):int(n * .8)])],
            df[df.seed_base.isin(s[int(n * .8):])])


def montar(df, ohe, fit=False):
    """Os 26 atributos do sensor unico. A classe da via entra como o Estagio 1
    a entrega; aqui usa-se a real, porque o Estagio 1 acerta 100 % e o objetivo
    e comparar formulacoes do Estagio 2, nao a cascata."""
    oh = ohe.fit_transform(df[["pista_cn"]]) if fit else ohe.transform(df[["pista_cn"]])
    return np.hstack([df[ASSENTO].values, df[["vel_kmh"]].values,
                      df[["vel_kmh"]].values ** 2, oh])


def para_classe(cont, niveis):
    return niveis[np.abs(np.asarray(cont)[:, None] - niveis[None, :]).argmin(1)]


def metricas(pred_cls, y, niveis, cont=None):
    m = dict(exato=100 * (pred_cls == y).mean(),
             tol1=100 * (np.abs(pred_cls - y) <= PASSO).mean(),
             f1=f1_score(y, pred_cls, average="macro", labels=niveis, zero_division=0),
             erro_pp=np.abs(pred_cls - y).mean())
    if cont is not None:
        m["continuo"] = np.abs(cont - y).mean()
        m["rho"] = pd.Series(cont).corr(pd.Series(y), method="spearman")
    return m


def main():
    df = carregar()
    niveis = np.array(sorted(df.deg_pct.unique()))
    tr, va, te = particionar(df)
    ohe = OneHotEncoder(sparse_output=False, categories=[[1, 2, 3, 4]])
    Xtr, Xte = montar(tr, ohe, fit=True), montar(te, ohe)
    ytr, yte = tr.deg_pct.values, te.deg_pct.values
    sc = StandardScaler().fit(Xtr)
    Ztr, Zte = sc.transform(Xtr), sc.transform(Xte)

    print(f"dados {SUBDIR} | grade de {PASSO} p.p. | {len(niveis)} níveis")
    print(f"  {Xtr.shape[1]} atributos (só o assento) | treino {len(tr)} | teste {len(te)}")
    print(f"  perfis de via do teste não aparecem no treinamento\n")

    linhas = []

    # mesma grade de alfa do sistema final (pipeline_final/1_treinar.py): em
    # mfcc_vcont a linha do Ridge reproduz o sistema final (3,186 p.p.). Uma
    # grade que desce a 1e-4 escolhe alfa ~ 9e-4 e muda o erro em 0,001 p.p.
    r = RidgeCV(alphas=np.logspace(-2, 3, 20)).fit(Ztr, ytr)
    c = r.predict(Zte)
    linhas.append(dict(modelo="Ridge (regressão)", formulacao="regressão",
                       **metricas(para_classe(c, niveis), yte, niveis, c),
                       f1_treino=f1_score(ytr, para_classe(r.predict(Ztr), niveis),
                                          average="macro", labels=niveis, zero_division=0)))

    rf = RandomForestRegressor(n_estimators=400, random_state=42, n_jobs=4).fit(Xtr, ytr)
    c = rf.predict(Xte)
    linhas.append(dict(modelo="Random Forest (regressão)", formulacao="regressão",
                       **metricas(para_classe(c, niveis), yte, niveis, c),
                       f1_treino=f1_score(ytr, para_classe(rf.predict(Xtr), niveis),
                                          average="macro", labels=niveis, zero_division=0)))

    rfc = RandomForestClassifier(n_estimators=400, random_state=42, n_jobs=4).fit(Xtr, ytr)
    p = rfc.predict(Xte)
    linhas.append(dict(modelo="Random Forest (classificação)", formulacao="classificação",
                       **metricas(p, yte, niveis),
                       f1_treino=f1_score(ytr, rfc.predict(Xtr), average="macro",
                                          labels=niveis, zero_division=0)))

    lr = LogisticRegression(C=1.0, max_iter=5000).fit(Ztr, ytr)
    p = lr.predict(Zte)
    linhas.append(dict(modelo="Regressão logística", formulacao="classificação",
                       **metricas(p, yte, niveis),
                       f1_treino=f1_score(ytr, lr.predict(Ztr), average="macro",
                                          labels=niveis, zero_division=0)))

    # ---- PINN reajustada sobre os 26 atributos -----------------------------
    print("  treinando a PINN sobre 26 atributos...", flush=True)
    # O modulo da PINN nao tem guarda `if __name__`: importa-lo executaria a
    # pipeline inteira. Extrai-se apenas a definicao da classe, com as
    # constantes de arquitetura de que ela depende.
    import torch.nn as nn
    _src = (C.PY / "3_modelos" / "PINN_Degradacao_Pipeline.py").read_text()
    _ini = _src.index("class PINNDegradacao")
    _fim = _src.index("# ===", _ini)
    _ns = {"nn": nn, "torch": torch, "N_CLASSES": len(niveis)}
    for _c in ("HIDDEN", "EMB_DIM", "DROPOUT"):
        _m = re.search(rf"^{_c}\s*=\s*([0-9.]+)", _src, re.M)
        _ns[_c] = float(_m.group(1)) if "." in _m.group(1) else int(_m.group(1))
    exec(compile(_src[_ini:_fim], "PINN", "exec"), _ns)
    PINNDegradacao = _ns["PINNDegradacao"]
    torch.manual_seed(42)
    idx = {v: i for i, v in enumerate(niveis)}
    ytr_c = torch.tensor([idx[v] for v in ytr])
    s_tr = torch.tensor(np.sqrt(ytr / 100.0), dtype=torch.float32)
    Xt = torch.tensor(Ztr, dtype=torch.float32)
    modelo = PINNDegradacao(n_feats=Ztr.shape[1], n_classes=len(niveis))
    opt = torch.optim.Adam(modelo.parameters(), lr=1e-3, weight_decay=1e-4)
    ce = torch.nn.CrossEntropyLoss()
    t0 = time.time()
    # NOTA: laco fixo de EPOCAS_PINN epocas, sem varredura de hiperparametros
    # nem parada antecipada. Ate 11/11/2026 eram 400 epocas, com as quais a rede
    # ainda nao ajustava nem o treino (F1 0,765) e a cabeca fisica nao tinha
    # aprendido; com 3.200 o F1 de treino chega a 0,981 (estudo em
    # 03-QA/estudo/2026-11-11_estudo_ridge_6-1 e 2026-11-12_pinn_fora_da_grade).
    # Os resultados de 400 epocas ficaram em *_400epocas.csv e pinn_400epocas.pt.
    for ep in range(EPOCAS_PINN):
        modelo.train(); opt.zero_grad()
        out = modelo(Xt)
        logits, s_hat = (out[0], out[1]) if isinstance(out, tuple) else (out, None)
        perda = ce(logits, ytr_c)
        if s_hat is not None:
            perda = perda + 0.1 * ((s_hat.squeeze() - s_tr) ** 2).mean()
        perda.backward(); opt.step()
    modelo.eval()
    with torch.no_grad():
        out = modelo(torch.tensor(Zte, dtype=torch.float32))
        logits = out[0] if isinstance(out, tuple) else out
        p = niveis[logits.argmax(1).numpy()]
        out_tr = modelo(Xt)
        ltr = out_tr[0] if isinstance(out_tr, tuple) else out_tr
        ptr = niveis[ltr.argmax(1).numpy()]
    print(f"  PINN treinada em {time.time()-t0:.0f} s")
    # guarda a PINN para a figura de níveis fora da grade (Teste_ForaDaGrade.py)
    import joblib
    dest = C.MODELOS / f"pinn_so_assento_{SUBDIR}"
    dest.mkdir(parents=True, exist_ok=True)
    torch.save(dict(state=modelo.state_dict(), niveis=niveis.tolist(),
                    config=dict(n_feats=Ztr.shape[1], hidden=_ns["HIDDEN"],
                                emb_dim=_ns["EMB_DIM"], dropout=_ns["DROPOUT"])),
               dest / "pinn.pt")
    joblib.dump(sc, dest / "scaler.pkl"); joblib.dump(ohe, dest / "onehot_pista.pkl")
    linhas.append(dict(modelo="PINN (classificação ordinal)", formulacao="classificação",
                       **metricas(p, yte, niveis),
                       f1_treino=f1_score(ytr, ptr, average="macro",
                                          labels=niveis, zero_division=0)))

    tab = pd.DataFrame(linhas).sort_values("erro_pp")
    print(f"\n{'='*90}")
    print(f"  CONFIGURAÇÃO DE SENSOR ÚNICO — 26 atributos, grade de {PASSO} p.p.")
    print(f"{'='*90}")
    print(f"  {'modelo':<30}{'formulação':<16}{'exato':>8}{'±1':>8}{'F1':>7}"
          f"{'F1 tr':>7}{'contínuo':>10}{'rho':>7}")
    print("  " + "-" * 88)
    for _, r_ in tab.iterrows():
        cont = f"{r_.continuo:.2f}" if pd.notna(r_.get("continuo")) else "—"
        rho = f"{r_.rho:.3f}" if pd.notna(r_.get("rho")) else "—"
        print(f"  {r_.modelo:<30}{r_.formulacao:<16}{r_.exato:7.2f}%{r_.tol1:7.2f}%"
              f"{r_.f1:7.3f}{r_.f1_treino:7.3f}{cont:>10}{rho:>7}")
    MET.mkdir(parents=True, exist_ok=True)
    # a campanha da grade (mfcc) mantém o nome original; as outras ganham sufixo
    sufixo = "" if SUBDIR == "mfcc" else f"_{SUBDIR}"
    saida = MET / f"comparacao_so_assento_{PASSO}pp{sufixo}.csv"
    tab.to_csv(saida, index=False)
    print(f"\n  tabela em {saida}")


if __name__ == "__main__":
    main()
