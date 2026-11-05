"""
=============================================================================
PASSO 1 — TREINO E AVALIACAO DO SISTEMA FINAL — TCC Gabriel S. Mozel
=============================================================================
Treina a cascata de dois estagios do sistema final, que usa apenas o
acelerometro do assento (a8) e a velocidade, e a avalia no conjunto de teste.
Grava o modelo em pipeline_final/modelo/, de onde o 2_classificar.py o le.

Copia de 3_modelos/Pipeline_SoAssento.py rodado com o argumento mfcc_vcont
(execucao definitiva de 10/09/2026, 13:05). A campanha e a grade de saude
ficam fixas aqui; o resto da logica e o mesmo, e as metricas saem identicas
as de 03-QA/metricas/so_assento_mfcc_vcont.json.

-----------------------------------------------------------------------------
DADOS
-----------------------------------------------------------------------------
dados/mfcc_vcont/mfcc_seed*.csv desta pasta, gravados pelo 0_gerar_campanha.py
(ou a pasta indicada em TCC_DADOS) — campanha C com velocidades continuas:
30 rodadas x 4 classes de via x 6 velocidades sorteadas entre 20 e 120 km/h
x 6 niveis de saude (100, 90, ..., 50 %) = 4.320 simulacoes. Particao por
rodada (semente de via): 18 de treino, 6 de validacao e 6 de teste, de modo
que vias e velocidades do teste nao aparecem no treino.

-----------------------------------------------------------------------------
ENTRADAS — especificação exata
-----------------------------------------------------------------------------
ESTÁGIO 1 — classe da via                                    22 features
    [0:20]   MFCC do assento: mfcc_assento_{j}_mean e _std, j = 0…9
    [20]     vel_kmh
    [21]     vel_kmh²
    → alvo: pista_cn ∈ {1,2,3,4}

ESTÁGIO 2 — degradação                                       26 features
    [0:20]   MFCC do assento (os mesmos 20)
    [20]     vel_kmh
    [21]     vel_kmh²
    [22:26]  pista_cn em one-hot  ← SAÍDA DO ESTÁGIO 1
    → alvo: deg_pct contínuo (50–100 %); a classe sai por arredondamento

NÃO entram, em nenhum estágio:
    a1 (chassi)            — o sensor que o sistema dispensa
    rms_acc_cerebro_win    — acelerômetro na cabeça, não existe em campo
    k1_Nm, c1_Nsm          — função determinística do alvo (vazamento)
    deg_pct                — alvo do Estágio 2
    pista_cn no Estágio 1  — alvo do Estágio 1

Teacher forcing: o Estágio 2 é TREINADO com a pista real, evitando que erro
do Estágio 1 contamine o gradiente. Na AVALIAÇÃO reportam-se os dois modos —
pista real (referência) e pista predita (cascata real).

Uso:  python 1_treinar.py
=============================================================================
"""

import json                                           # grava as métricas em resultados.json
import logging                                        # escreve o relatório na tela e no treino.log
import os                                             # lê a variável de ambiente TCC_DADOS
import sys                                            # saída padrão, usada pelo log
import warnings                                       # controle dos avisos das bibliotecas
from datetime import datetime                         # data e hora do treino
from pathlib import Path                              # caminhos de arquivos

import joblib                                         # grava os modelos treinados (.pkl)
import numpy as np                                    # vetores e matrizes
import pandas as pd                                   # lê e filtra os CSVs
from sklearn.linear_model import LogisticRegression, RidgeCV    # os dois modelos do sistema
from sklearn.preprocessing import StandardScaler, OneHotEncoder # padronização das entradas e codificação da classe da via
from sklearn.metrics import (accuracy_score, f1_score, confusion_matrix,  # métricas de classificação
                             classification_report, r2_score)            #   e o R² da regressão
from scipy.stats import spearmanr                     # correlação de postos de Spearman

warnings.filterwarnings("ignore")                     # esconde avisos (versão, nomes de colunas) para o log ficar limpo

FRAC_TRAIN, FRAC_VAL = 0.60, 0.20                     # 60 % das rodadas para treino e 20 % para validação; os 20 % restantes são o teste

CAMPANHA = "mfcc_vcont"                               # campanha final: velocidades contínuas
PASSO_PP = 10                                         # largura das faixas de saúde [p.p.]
DEG_LEVELS = np.arange(50, 101, PASSO_PP)             # níveis de saúde: 50, 60, ..., 100 %
PISTAS = [1, 2, 3, 4]                                 # classes de via: 1=A, 2=B, 3=C, 4=D

AQUI = Path(__file__).resolve().parent                # pasta deste script (pipeline_final)
DADOS = Path(os.environ.get("TCC_DADOS", AQUI / "dados"))  # pipeline_final/dados, ou a pasta indicada em TCC_DADOS
DATA_DIR   = DADOS / CAMPANHA                         # pasta com os 30 CSVs do passo 0
MODELS_DIR = AQUI / "modelo"                          # onde o modelo treinado é gravado
MODELS_DIR.mkdir(parents=True, exist_ok=True)         # cria a pasta se ainda não existir

_LOG_FILE = MODELS_DIR / "treino.log"                 # arquivo de log, reescrito a cada treino
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s",  # nível e formato de cada linha do log
                    datefmt="%Y-%m-%d %H:%M:%S",                                          # formato da data e hora
                    handlers=[logging.FileHandler(_LOG_FILE, mode="w", encoding="utf-8"),  # grava no treino.log
                              logging.StreamHandler(sys.stdout)])                         #   e mostra na tela
log = logging.getLogger(__name__)                     # objeto usado para escrever no log


# =============================================================================
# SEÇÃO 0 — Modelo
# =============================================================================
# Os dois estimadores do sistema final, declarados aqui e descritos no log a
# partir dos próprios objetos: o log mostra exatamente o que foi treinado.
MODELO_E1 = LogisticRegression(C=1.0, max_iter=5000)  # estágio 1: regressão logística; C = 1 é o inverso da força da regularização L2
MODELO_E2 = RidgeCV(alphas=np.logspace(-2, 3, 20))    # estágio 2: Ridge; escolhe α entre 20 valores de 0,01 a 1000


def descrever_e1(m):                                  # texto com o tipo e os hiperparâmetros do estágio 1
    p = m.get_params()                                # hiperparâmetros do objeto, num dicionário
    return (f"regressão logística multinomial — {type(m).__name__}"            # nome do modelo
            f"(C={p['C']:g}, solver={p['solver']}, max_iter={p['max_iter']})")  # C, otimizador e limite de iterações


def descrever_e2(m):                                  # texto com o tipo e a grade de α do estágio 2
    a = np.asarray(m.alphas)                          # a grade de α testada
    return (f"regressão de Ridge — {type(m).__name__}, α por validação cruzada "               # nome do modelo
            f"leave-one-out no treino, entre {len(a)} valores de {a.min():g} a {a.max():g}")  # tamanho e limites da grade


def nota_alpha(m):                                    # aviso quando o α escolhido fica na borda da grade
    """Avisa quando o α escolhido cai na borda da grade de busca."""
    a = np.asarray(m.alphas)                          # a grade de α testada
    if np.isclose(m.alpha_, a.min()):                 # escolheu o menor valor
        return " — o menor valor da grade"            # aviso para o log
    if np.isclose(m.alpha_, a.max()):                 # escolheu o maior valor
        return " — o maior valor da grade"            # aviso para o log
    return ""                                         # α dentro da grade: nada a acrescentar


# =============================================================================
# SEÇÃO 1 — Dados e montagem das entradas
# =============================================================================
def carregar():                                       # lê os CSVs e divide as rodadas em treino, validação e teste
    csvs = sorted(DATA_DIR.glob("mfcc_seed*.csv"))    # os 30 arquivos, em ordem de semente
    if not csvs:                                      # pasta vazia ou inexistente
        raise FileNotFoundError(f"nenhum CSV em {DATA_DIR}")  # interrompe com mensagem clara
    df = pd.concat([pd.read_csv(p) for p in csvs], ignore_index=True)  # junta tudo numa tabela, uma linha por simulação
    seeds = sorted(df.seed_base.unique()); n = len(seeds)              # sementes de via (as rodadas) e quantas são
    n_tr, n_va = int(round(FRAC_TRAIN * n)), int(round(FRAC_VAL * n))  # 18 rodadas de treino e 6 de validação
    return df, seeds[:n_tr], seeds[n_tr:n_tr + n_va], seeds[n_tr + n_va:]  # a tabela e as sementes de cada partição; as 6 últimas são o teste


def colunas_assento(df):                              # escolhe as colunas usadas pelo sistema final
    """As 20 colunas de MFCC do assento, na ordem original do CSV."""
    return [c for c in df.columns if c.startswith("mfcc_") and "assento" in c]  # mfcc_assento_j_mean e _std; descarta as do chassi


def X_estagio1(df, cols):                             # entradas do estágio 1
    """22 features: MFCC do assento + velocidade (linear e quadrática)."""
    return np.hstack([df[cols].values,                # 20 atributos do assento
                      df[["vel_kmh"]].values,         # velocidade
                      df[["vel_kmh"]].values ** 2])   # velocidade ao quadrado


def X_estagio2(df, cols, pista, ohe):                 # entradas do estágio 2
    """26 features: as 22 do Estágio 1 + pista_cn em one-hot."""
    return np.hstack([X_estagio1(df, cols),           # as 22 do estágio 1
                      ohe.transform(np.asarray(pista).reshape(-1, 1))])  # a classe da via em 4 colunas de 0 e 1 (um-de-quatro)


def para_classe(cont):                                # arredonda a saúde contínua para a faixa mais próxima
    return DEG_LEVELS[np.argmin(np.abs(DEG_LEVELS[:, None] - cont[None, :]), axis=0)]  # para cada estimativa, o nível de 50 a 100 % mais perto


# =============================================================================
# SEÇÃO 2 — Avaliação
# =============================================================================
def relatar_classificacao(y, p, rotulos, titulo):     # métricas e matriz de confusão do estágio 1
    cm = confusion_matrix(y, p, labels=rotulos)       # contagens de classe real x classe predita
    linhas = ["        " + "".join(f"{r:>6}" for r in rotulos)]  # cabeçalho da matriz: as classes preditas
    linhas += [f"  {rotulos[i]:>4}  " + "".join(f"{v:6d}" for v in row)  # uma linha de texto por classe real,
               for i, row in enumerate(cm)]           #   percorrendo as linhas da matriz
    acc = accuracy_score(y, p) * 100                  # acurácia [%]
    f1 = f1_score(y, p, average="macro", zero_division=0)  # F1 médio entre as classes
    log.info("\n%s\n  %s\n%s\n  Acurácia : %.2f %%\n  F1 macro : %.4f\n"          # bloco do log: título, acurácia e F1,
             "\n  Matriz de confusão (linhas=real, colunas=predito):\n%s\n\n%s",  #   matriz de confusão e relatório por classe
             "=" * 70, titulo, "=" * 70, acc, f1, "\n".join(linhas),          # valores que preenchem os marcadores %
             classification_report(y, p, labels=rotulos,                      # precisão, revocação e F1 de cada classe,
                                   target_names=[str(r) for r in rotulos],     #   com o nome de cada classe
                                   zero_division=0, digits=4))                 #   e 4 casas decimais
    return dict(acuracia=acc, f1_macro=f1, cm=cm.tolist())  # métricas para o resultados.json


def relatar_regressao(cont, y, titulo):               # métricas do estágio 2
    pred = para_classe(cont)                          # saúde arredondada para a faixa
    err = np.abs(pred - y)                            # erro de faixa de cada registro [p.p.]
    m = dict(mae_continuo=float(np.abs(cont - y).mean()),           # erro absoluto médio da saúde contínua (o 3,186 do TCC)
             r2=float(r2_score(y, cont)),                           # coeficiente de determinação
             spearman=float(spearmanr(y, cont).statistic),          # correlação de postos de Spearman
             acuracia=float(accuracy_score(y, pred) * 100),         # acerto exato da faixa [%]
             f1_macro=float(f1_score(y, pred, average="macro", zero_division=0)),  # F1 médio entre as 6 faixas
             erro_pp=float(err.mean()),                             # erro médio depois de arredondar [p.p.]
             dentro_1_classe=float((err <= PASSO_PP).mean() * 100)) # % dos registros a no máximo uma faixa da real
    cm = confusion_matrix(y, pred, labels=DEG_LEVELS) # matriz de confusão das faixas
    linhas = ["          " + "".join(f"{d:>6d}" for d in DEG_LEVELS)]  # cabeçalho: as faixas preditas
    linhas += [f"   {DEG_LEVELS[i]:>4d}   " + "".join(f"{v:6d}" for v in row)  # uma linha de texto por faixa real,
               for i, row in enumerate(cm)]           #   percorrendo as linhas da matriz
    log.info("\n%s\n  %s\n%s\n"                       # título do bloco
             "  ---- estimativa CONTÍNUA ----\n"      # primeiro as métricas da saúde contínua:
             "  Erro absoluto médio : %.2f p.p.\n  R²                  : %.4f\n"  #   erro absoluto médio e R²,
             "  Spearman            : %.4f\n"         #   Spearman;
             "  ---- após arredondar ----\n"          # depois as métricas por faixa:
             "  Acurácia            : %.2f %%\n  Dentro de ±1 classe : %.2f %%\n"  #   acerto exato e dentro de ±1 faixa,
             "  Erro médio          : %.2f p.p.\n  F1 macro            : %.4f\n"   #   erro médio e F1,
             "\n  Matriz de confusão:\n%s",           #   e a matriz
             "=" * 70, titulo, "=" * 70, m["mae_continuo"], m["r2"], m["spearman"],  # valores, na ordem dos marcadores %
             m["acuracia"], m["dentro_1_classe"], m["erro_pp"], m["f1_macro"],         #   do texto acima,
             "\n".join(linhas))                       #   e a matriz montada antes
    m["cm"] = cm.tolist()                             # inclui a matriz nas métricas
    return m                                          # métricas para o resultados.json


# =============================================================================
# SEÇÃO 3 — Execução
# =============================================================================
log.info("%s\n  SISTEMA FINAL — treino e avaliação, só com o assento\n%s", "#" * 70, "#" * 70)  # cabeçalho do log
df, s_tr, s_va, s_te = carregar()                     # tabela completa e as sementes de cada partição
cols = colunas_assento(df)                            # as 20 colunas do assento
d_tr, d_va, d_te = (df[df.seed_base.isin(s)] for s in (s_tr, s_va, s_te))  # linhas de treino, validação e teste, separadas pela semente
log.info("Dados  : %s — %d simulações, %d rodadas", DATA_DIR, len(df), df.seed_base.nunique())  # de onde vieram os dados e quantos são
log.info("Split  : treino %d | val %d | teste %d (por rodada)", len(d_tr), len(d_va), len(d_te)) # tamanho de cada partição
log.info("Grade  : %d classes de %d p.p. — %s", len(DEG_LEVELS), PASSO_PP, DEG_LEVELS.tolist())  # as faixas de saúde
log.info("Entradas — Estágio 1: %d features (%d MFCC assento + vel + vel²)", len(cols) + 2, len(cols))  # 22 entradas
log.info("Entradas — Estágio 2: %d features (as 22 + pista one-hot)", len(cols) + 6)                   # 26 entradas
log.info("Modelo   — Estágio 1: %s", descrever_e1(MODELO_E1))   # qual modelo é o estágio 1
log.info("Modelo   — Estágio 2: %s", descrever_e2(MODELO_E2))   # qual modelo é o estágio 2
log.info("Padronização: um StandardScaler por estágio, ajustado no treino\n")  # como as entradas são escaladas

# ---------------- ESTÁGIO 1 ----------------
log.info("%s\n  ESTÁGIO 1 — classe da via, só com o assento\n%s", "=" * 70, "=" * 70)  # título do estágio 1
X1_tr = X_estagio1(d_tr, cols)                        # entradas de treino do estágio 1 (2592 x 22)
sc1 = StandardScaler().fit(X1_tr)                     # média e desvio de cada entrada, calculados só no treino
clf = MODELO_E1.fit(sc1.transform(X1_tr), d_tr.pista_cn)  # treina a regressão logística nas entradas padronizadas
log.info("Treinado: %s — %d entradas → classes %s, convergiu em %d iterações\n",  # confirma o que foi treinado:
         type(clf).__name__, clf.n_features_in_, clf.classes_.tolist(), int(clf.n_iter_.max()))  # nome, entradas, classes e iterações

pista_pred = {}                                       # classe de via predita em cada partição
met1 = {}                                             # métricas do estágio 1 em cada partição
for nome, d in [("Treino", d_tr), ("Val", d_va), ("Teste", d_te)]:  # avalia nas três partições
    p = clf.predict(sc1.transform(X_estagio1(d, cols)))  # classe predita de cada simulação
    pista_pred[nome] = p                              # guarda para alimentar o estágio 2 (cascata)
    met1[nome] = relatar_classificacao(d.pista_cn.values, p, PISTAS,  # compara com a classe real e escreve no log,
                                       f"ESTÁGIO 1 — {nome}")         #   com o nome da partição no título

# ---------------- ESTÁGIO 2 ----------------
log.info("%s\n  ESTÁGIO 2 — degradação, só com o assento + pista\n%s", "=" * 70, "=" * 70)  # título do estágio 2
ohe = OneHotEncoder(sparse_output=False).fit(d_tr[["pista_cn"]])  # aprende o código um-de-quatro das classes 1 a 4
X2_tr = X_estagio2(d_tr, cols, d_tr.pista_cn.values, ohe)  # entradas de treino com a classe REAL (teacher forcing)
sc2 = StandardScaler().fit(X2_tr)                     # padronização do estágio 2, ajustada no treino
reg = MODELO_E2.fit(sc2.transform(X2_tr), d_tr.deg_pct)  # treina o Ridge e escolhe α por leave-one-out
log.info("Treinado: %s — %d entradas → saúde (%%), α escolhido (LOOCV interno ao treino) = %.4f%s\n",  # confirma o que foi treinado:
         type(reg).__name__, reg.n_features_in_, reg.alpha_, nota_alpha(reg))  # nome, entradas, α e aviso de borda

met2 = {}                                             # métricas do estágio 2, por partição e modo
for nome, d in [("Treino", d_tr), ("Val", d_va), ("Teste", d_te)]:  # avalia nas três partições
    for modo, pista in [("pista real", d.pista_cn.values),          # modo de referência: com a classe real
                        ("pista predita (cascata)", pista_pred[nome])]:  # modo de operação: com a classe do estágio 1
        cont = reg.predict(sc2.transform(X_estagio2(d, cols, pista, ohe)))  # saúde contínua estimada [%]
        met2[f"{nome} — {modo}"] = relatar_regressao(cont, d.deg_pct.values,  # compara com a saúde real e escreve no log,
                                                     f"ESTÁGIO 2 — {nome} — {modo}")  #   com partição e modo no título

# ---------------- Salvamento ----------------
joblib.dump(clf, MODELS_DIR / "estagio1_pista.pkl")       # regressão logística treinada
joblib.dump(sc1, MODELS_DIR / "estagio1_scaler.pkl")      # padronização do estágio 1
joblib.dump(reg, MODELS_DIR / "estagio2_degradacao.pkl")  # Ridge treinado
joblib.dump(sc2, MODELS_DIR / "estagio2_scaler.pkl")      # padronização do estágio 2
joblib.dump(ohe, MODELS_DIR / "onehot_pista.pkl")         # codificador um-de-quatro da classe da via
with open(MODELS_DIR / "resultados.json", "w") as f:      # abre o arquivo de métricas
    json.dump(dict(dataset=CAMPANHA, passo_pp=PASSO_PP, niveis=DEG_LEVELS.tolist(),       # campanha e faixas de saúde,
                   colunas_mfcc=cols, n_features_e1=len(cols) + 2, n_features_e2=len(cols) + 6,   # entradas de cada estágio,
                   alpha=float(reg.alpha_), seeds_treino=s_tr, seeds_val=s_va, seeds_teste=s_te,  # α e sementes de cada partição,
                   estagio1=met1, estagio2=met2, gerado_em=str(datetime.now())),                  # métricas e data do treino
              f, indent=2, default=float)                 # grava indentado; números numpy viram float

t = met2["Teste — pista predita (cascata)"]               # as métricas que valem para o TCC: teste, em cascata
log.info("\n=== CONCLUÍDO — sistema final, só com o assento ===\n"                    # resumo final:
         "  Estágio 1 (teste)        : %s — %.2f %% de acurácia\n"                     #   modelo e acurácia do estágio 1,
         "  Estágio 2 (teste, cascata): %s (α = %.4f) — erro %.2f p.p. | %.1f %% exato | "  #   modelo, α, erro de faixa e acerto exato do estágio 2,
         "%.1f %% dentro de ±1 classe\n"                                               #   e % dentro de ±1 faixa;
         "  Modelo    : %s\n  Log       : %s\n"                                        #   onde ficaram modelo e log
         "  Próximo passo: python 2_classificar.py <arquivo.csv | pasta>",            #   e o que rodar depois
         type(clf).__name__, met1["Teste"]["acuracia"], type(reg).__name__, reg.alpha_,  # valores, na ordem
         t["erro_pp"], t["acuracia"], t["dentro_1_classe"], MODELS_DIR, _LOG_FILE)       #   dos marcadores %
