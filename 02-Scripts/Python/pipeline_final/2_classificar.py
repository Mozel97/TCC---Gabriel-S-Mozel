"""
=============================================================================
PASSO 2 — CLASSIFICACAO PELO SISTEMA FINAL — TCC Gabriel S. Mozel
=============================================================================
Recebe um arquivo CSV, ou uma pasta de arquivos, com a aceleracao vertical do
assento e responde a classe da via e a saude da suspensao, pela cadeia de dois
estagios treinada no passo 1 (pipeline_final/modelo/).

    python 2_classificar.py <arquivo.csv | pasta> [--vel KMH] [--saida ARQ.csv]

Formatos aceitos, reconhecidos pelas colunas:
  celular  time_s, seat_vertical_acceleration_m_s2
           velocidade no nome (..._speed_<v>kmh.csv) ou em --vel
  TCC      a8, vel_kmh, fs  e, opcionais, a1, pista, deg_pct
           (formato de intercambio, ver 6_diagnostico/intercambio/README.md)

Registros em taxa diferente de 1000 Hz sao reamostrados para 1000 Hz antes da
extracao (mfcc.py). A coluna a1 (chassi), se houver, e ignorada.

Opcoes:
  --vel KMH        velocidade, quando nao estiver no nome nem nas colunas
  --saida ARQ.csv  onde gravar o detalhamento por arquivo; para pastas o
                   padrao e <pasta>_resposta_degradacao.csv, AO LADO da pasta,
                   para nao misturar a resposta com os arquivos de entrada

A classe da via e a saude sao sempre PREDITAS. As colunas `pista` e `deg_pct`
(que guarda a SAUDE, nao a degradacao), e os graus indicados no nome do
arquivo ou da pasta, servem so para mostrar o erro — nunca entram no modelo.

Adaptado de 6_diagnostico/exemplos/diagnosticar.py com --modelo final: mesma
leitura, mesmos atributos e mesma predicao, sem o modelo generico e sem a
calibracao.
=============================================================================
"""
import argparse                                       # lê os argumentos da linha de comando
import json                                           # lê o resultados.json gravado com o modelo
import re                                             # expressões regulares, para achar velocidade e gabarito no nome do arquivo
import warnings                                       # controle dos avisos das bibliotecas
from datetime import datetime                         # formata a data do treino
from pathlib import Path                              # caminhos de arquivos

import joblib                                         # carrega os modelos .pkl
import numpy as np                                    # vetores
import pandas as pd                                   # lê os CSVs e monta a tabela de saída

import mfcc                                           # extrator de atributos desta pasta

warnings.filterwarnings("ignore", message=".*InconsistentVersion.*")  # pickles gravados em outra versão do scikit-learn: não poluir a saída

AQUI = Path(__file__).resolve().parent                # pasta deste script (pipeline_final)
MODELO = AQUI / "modelo"                              # pasta do modelo gravado pelo passo 1
# faixa de velocidade efetivamente coberta pelo treino; fora dela o modelo
# extrapola (ver o efeito de borda da Secao 5.6.3)
FAIXA_VEL = (20.5, 119.5)                             # menor e maior velocidade vistas no treino [km/h]
DURACAO_MIN_S = 7.5                                   # registro mínimo [s]: dois quadros de 5 s com 50 % de sobreposição

_SPEED = re.compile(r"speed_([0-9.eE+\-]+?)kmh", re.I)        # velocidade no nome, formato celular: ..._speed_7.000000e+01kmh
_VEL = re.compile(r"_vel(\d+(?:\.\d+)?)", re.I)               # velocidade no nome, formato TCC: ..._vel080
_DEG = re.compile(r"_deg(\d+(?:\.\d+)?)", re.I)               # saúde no nome do arquivo: ..._deg85
_FATOR = re.compile(r"factor_(\d)p(\d+)", re.I)               # saúde no nome da pasta: factor_0p70 = 70 %
_DANO = re.compile(r"damage_(\d+(?:\.\d+)?)pct", re.I)        # dano no nome da pasta: damage_30pct = saúde de 70 %
_PISTA = re.compile(r"(?:road_|pista)([A-D])(?:_|\b)", re.I)  # classe da via no nome: road_B ou pistaB


def carregar_modelo():                                # lê os 5 arquivos do modelo
    if not (MODELO / "estagio1_pista.pkl").exists():  # modelo ainda não treinado
        raise SystemExit(f"modelo ausente em {MODELO}: rode antes o 1_treinar.py")  # para e diz o que fazer
    return dict(clf=joblib.load(MODELO / "estagio1_pista.pkl"),       # regressão logística (estágio 1)
                sc1=joblib.load(MODELO / "estagio1_scaler.pkl"),      # padronização do estágio 1
                reg=joblib.load(MODELO / "estagio2_degradacao.pkl"),  # Ridge (estágio 2)
                sc2=joblib.load(MODELO / "estagio2_scaler.pkl"),      # padronização do estágio 2
                ohe=joblib.load(MODELO / "onehot_pista.pkl"))         # codificador um-de-quatro da classe da via


def descrever_modelo(m):                              # cabeçalho da saída, com o modelo carregado
    """Cabecalho com o modelo carregado, lido dos proprios objetos e do
    resultados.json gravado pelo 1_treinar.py."""
    clf, reg = m["clf"], m["reg"]                     # os dois estimadores
    origem = ""                                       # campanha e data do treino, quando o resultados.json existir
    if (MODELO / "resultados.json").exists():         # o passo 1 grava esse arquivo junto com o modelo
        r = json.loads((MODELO / "resultados.json").read_text())  # informações do treino
        quando = datetime.fromisoformat(r["gerado_em"]).strftime("%d/%m/%Y %H:%M")  # data do treino no formato dd/mm/aaaa hh:mm
        origem = f", campanha {r['dataset']}, treinado em {quando}"  # texto com campanha e data
    vias = f"{'ABCD'[int(clf.classes_.min()) - 1]} a {'ABCD'[int(clf.classes_.max()) - 1]}"  # classes que o modelo conhece, em letras
    alfa = f"{reg.alpha_:g}".replace(".", ",")        # α escolhido no treino, com vírgula decimal
    return (f"modelo: sistema final{origem}\n"        # linha 1: origem do modelo
            f"  pasta     : {MODELO}\n"               # linha 2: pasta do modelo
            f"  estagio 1 : {type(clf).__name__} (regressao logistica, C = {clf.C:g}), "  # linha 3: tipo do estágio 1,
            f"{clf.n_features_in_} entradas -> classe da via {vias}\n"                   #   entradas e saída
            f"  estagio 2 : {type(reg).__name__} (regressao de Ridge, alfa = {alfa}), "  # linha 4: tipo do estágio 2,
            f"{reg.n_features_in_} entradas -> saude em %")                              #   entradas e saída


def gabarito_do_nome(caminho):                        # saúde e classe reais escritas no nome, quando houver
    """Saude e classe de via indicadas no nome do arquivo ou da pasta, se houver."""
    saude = pista = None                              # sem gabarito, por padrão
    nome, pasta = caminho.name, caminho.parent.name   # nome do arquivo e da pasta que o contém
    if (m := _DEG.search(nome)):                      # saúde no nome do arquivo
        saude = float(m.group(1))                     #   lê o número
    elif (m := _FATOR.search(pasta)):                 # senão, fator de saúde no nome da pasta
        saude = float(f"{m.group(1)}.{m.group(2)}") * 100  #   0p70 -> 0.70 -> 70 %
    elif (m := _DANO.search(pasta)):                  # senão, dano no nome da pasta
        saude = 100.0 - float(m.group(1))             #   saúde = 100 - dano
    if (m := _PISTA.search(nome)):                    # classe da via no nome do arquivo
        pista = m.group(1).upper()                    #   em letra maiúscula
    return saude, pista                               # gabaritos, ou None quando não houver


def ler(csv, vel_cli):                                # lê um CSV e devolve sinal, taxa, velocidade e gabaritos
    d = pd.read_csv(csv)                              # tabela do arquivo
    cols = {c.lower(): c for c in d.columns}          # nome da coluna em minúsculas -> nome original
    saude_gab, pista_gab = gabarito_do_nome(csv)      # gabaritos vindos do nome
    vel = fs = None                                   # ainda desconhecidas
    if "a8" in cols:                                  # formato TCC: a coluna a8 é a aceleração do assento
        formato = "TCC"                               # registra o formato
        a = d[cols["a8"]].to_numpy(float)             # sinal do assento [m/s²]
        if "fs" in cols:                              # taxa de amostragem na coluna fs
            fs = float(d[cols["fs"]].iloc[0])         #   lida da primeira linha
        if "vel_kmh" in cols:                         # velocidade na coluna vel_kmh
            vel = float(d[cols["vel_kmh"]].iloc[0])   #   lida da primeira linha
        if "deg_pct" in cols:                         # gabarito de saúde na coluna deg_pct
            v = pd.to_numeric(d[cols["deg_pct"]], errors="coerce").iloc[0]  # converte em número; texto vira NaN
            if not pd.isna(v):                        # só usa se for número
                saude_gab = float(v)                  #   saúde real [%]
        if "pista" in cols and isinstance(d[cols["pista"]].iloc[0], str):  # gabarito da classe na coluna pista
            pista_gab = d[cols["pista"]].iloc[0].strip().upper() or pista_gab  # letra da classe; se vazia, fica a do nome
    else:                                             # formato celular: tempo e aceleração
        formato = "celular"                           # registra o formato
        ct = cols.get("time_s", d.columns[0])         # coluna do tempo (ou a primeira)
        ca = cols.get("seat_vertical_acceleration_m_s2", d.columns[1])  # coluna da aceleração (ou a segunda)
        t = d[ct].to_numpy(float)                     # instantes [s]
        a = d[ca].to_numpy(float)                     # aceleração do assento [m/s²]
        fs = 1.0 / np.diff(t).mean()                  # taxa = 1 / intervalo médio entre amostras [Hz]
    if vel is None:                                   # velocidade ainda não encontrada
        m = _SPEED.search(csv.name) or _VEL.search(csv.name)  # procura no nome do arquivo
        vel = float(m.group(1)) if m else vel_cli     # do nome; senão, da opção --vel
    if vel is None:                                   # nenhuma fonte de velocidade
        raise ValueError("velocidade ausente — informe no nome (speed_<v>kmh) ou em --vel")  # o registro é pulado
    if fs is None:                                    # sem taxa de amostragem
        raise ValueError("taxa de amostragem ausente — inclua a coluna fs ou time_s")      # o registro é pulado
    if len(a) / fs < DURACAO_MIN_S:                   # registro curto demais
        raise ValueError(f"registro de {len(a)/fs:.1f} s; o minimo e {DURACAO_MIN_S:g} s")  # o registro é pulado
    return dict(a=a, fs=fs, vel=vel, formato=formato,   # o que a predição precisa,
                saude_gab=saude_gab, pista_gab=pista_gab)  #   mais os gabaritos para mostrar o erro


def prever(f20, vel, m):                              # aplica a cascata a um registro
    """Estagio 1 da a classe da via; o estagio 2 recebe a classe PREDITA."""
    x1 = np.hstack([f20, vel, vel ** 2]).reshape(1, -1)  # 22 entradas: 20 atributos, velocidade e velocidade²
    proba = m["clf"].predict_proba(m["sc1"].transform(x1))[0]  # probabilidade de cada classe de via
    pista = int(m["clf"].classes_[proba.argmax()])    # classe mais provável (1 a 4)
    x2 = np.hstack([x1.ravel(),                       # 26 entradas: as 22,
                    m["ohe"].transform(pd.DataFrame({"pista_cn": [pista]}))[0]]).reshape(1, -1)  #   mais a classe PREDITA em um-de-quatro
    return pista, float(proba.max()), float(m["reg"].predict(m["sc2"].transform(x2))[0])  # classe, confiança e saúde estimada [%]


def fmt(x, casas=2):                                  # número com vírgula decimal
    return f"{x:.{casas}f}".replace(".", ",")         # formata com 'casas' decimais e troca o ponto pela vírgula


def main():                                           # programa principal
    ap = argparse.ArgumentParser(description="Classificacao pelo sistema final (so o assento)")  # define a linha de comando
    ap.add_argument("alvo", help="um arquivo CSV ou uma pasta com varios")          # argumento obrigatório
    ap.add_argument("--vel", type=float, default=None, help="velocidade em km/h")   # opção de velocidade
    ap.add_argument("--saida", default=None, help="CSV com o detalhamento por arquivo")  # opção de arquivo de saída
    args = ap.parse_args()                            # lê os argumentos

    alvo = Path(args.alvo)                            # caminho informado
    if alvo.is_file():                                # um arquivo só
        csvs = [alvo]                                 #   lista com ele
    else:                                             # uma pasta
        csvs = [c for c in sorted(alvo.glob("*.csv")) if not c.name.endswith("resposta_degradacao.csv")]  # todos os CSVs, menos respostas anteriores
    if not csvs:                                      # nada para classificar
        raise SystemExit(f"nenhum CSV em {alvo}")     #   encerra com mensagem
    m = carregar_modelo()                             # lê o modelo do passo 1
    vmin, vmax = FAIXA_VEL                            # faixa de velocidade do treino

    print(descrever_modelo(m))                        # cabeçalho: qual modelo está em uso
    linhas = []                                       # um resultado por arquivo
    for c in csvs:                                    # para cada registro
        try:                                          # um arquivo com problema não interrompe os demais
            r = ler(c, args.vel)                      # lê sinal, taxa, velocidade e gabaritos
            pista, conf, saude = prever(mfcc.atributos20(r["a"], r["fs"]), r["vel"], m)  # extrai os 20 atributos e aplica a cascata
        except Exception as e:                        # erro de leitura ou de formato
            print(f"\n  [pulado] {c.name}: {e}")      #   avisa
            continue                                  #   e segue para o próximo arquivo
        via = "ABCD"[pista - 1]                       # classe em letra
        print(f"\n{c.name}")                          # nome do arquivo
        print(f"  formato {r['formato']} | fs {fmt(r['fs'], 1)} Hz | "      # formato e taxa,
              f"{fmt(len(r['a']) / r['fs'], 1)} s | {fmt(r['vel'], 1)} km/h")  #   duração e velocidade
        print(f"  via predita : {via}   (confianca {fmt(100 * conf, 1)} %)"     # classe predita e confiança,
              + (f"   gabarito {r['pista_gab']}" if r["pista_gab"] else ""))   #   e a real, se conhecida
        print(f"  SAUDE       : {fmt(saude, 1)} %   ->   DEGRADACAO {fmt(100 - saude, 1)} %"  # saúde e degradação estimadas,
              + (f"   gabarito {fmt(r['saude_gab'], 1)} %  (erro {fmt(abs(saude - r['saude_gab']))} p.p.)"  #   e a saúde real com o erro,
                 if r["saude_gab"] is not None else ""))  #   se conhecida
        avisos = []                                   # alertas deste registro
        if not vmin <= r["vel"] <= vmax:              # velocidade fora da faixa do treino
            avisos.append(f"velocidade fora da faixa de treino ({vmin:g}-{vmax:g} km/h): o modelo extrapola")  # alerta de extrapolação
        if conf < 0.9:                                # classe da via pouco certa
            avisos.append("classe da via incerta; cada 1 % de erro na via custa ~1 p.p. na saude")  # alerta de incerteza
        if not 45 <= saude <= 105:                    # saúde fora do intervalo plausível
            avisos.append("saude fora do intervalo de treino (50-100 %): leia como indicativo")  # alerta de extrapolação
        for a in avisos:                              # mostra cada alerta
            print(f"  [atencao] {a}")                 #   numa linha
        linhas.append(dict(arquivo=c.name, formato=r["formato"], fs_hz=r["fs"],    # guarda o resultado do arquivo: identificação,
                           duracao_s=len(r["a"]) / r["fs"], vel_kmh=r["vel"],      #   duração e velocidade,
                           via_predita=via, confianca_via=conf, saude_pct=saude,   #   predições,
                           degradacao_pct=100 - saude, via_gabarito=r["pista_gab"],  #   degradação e gabaritos
                           saude_gabarito=r["saude_gab"]))                         #   (a saúde real, se houver)
    if not linhas:                                    # nenhum arquivo deu certo
        raise SystemExit("nenhum arquivo pode ser classificado")  # encerra com mensagem

    t = pd.DataFrame(linhas)                          # tabela com um registro por linha
    if len(t) > 1:                                    # o resumo só faz sentido com vários registros
        s = t.saude_pct                               # saúdes estimadas
        ic = 1.96 * s.std() / np.sqrt(len(s))         # meia largura do IC de 95 % da média (aproximação normal)
        print("\n" + "=" * 66)                        # separador
        print(f"  {len(t)} registros | vias preditas: "  # quantos registros
              + ", ".join(f"{k}={v}" for k, v in t.via_predita.value_counts().sort_index().items()))  # e quantos por classe
        print(f"  SAUDE MEDIA : {fmt(s.mean(), 1)} %   (desvio {fmt(s.std())}, "      # média e desvio,
              f"IC 95 % da media {fmt(s.mean() - ic, 1)} a {fmt(s.mean() + ic, 1)} %)")  #   e o intervalo de confiança
        print(f"  DEGRADACAO  : {fmt(100 - s.mean(), 1)} %")  # degradação média
        g = t.dropna(subset=["saude_gabarito"])       # só os registros com gabarito
        if len(g):                                    # se houver algum
            # so os registros com gabarito entram na comparacao
            print(f"  gabarito    : {fmt(g.saude_gabarito.mean(), 1)} % em {len(g)} de {len(t)} registros   "  # saúde real média,
                  f"(predito nesses {fmt(g.saude_pct.mean(), 1)} %; erro da media "                         #   a predita nesses registros,
                  f"{fmt(abs(g.saude_pct.mean() - g.saude_gabarito.mean()))} p.p.; erro medio por "         #   o erro da média
                  f"registro {fmt((g.saude_pct - g.saude_gabarito).abs().mean())} p.p.)")                   #   e o erro médio por registro
        print("=" * 66)                               # separador
    saida = Path(args.saida) if args.saida else (     # arquivo de saída: o de --saida,
        None if alvo.is_file() else alvo.parent / f"{alvo.name}_resposta_degradacao.csv")  #   ou, para pastas, <pasta>_resposta_degradacao.csv ao lado dela
    if saida:                                         # se houver onde gravar
        t.to_csv(saida, index=False)                  #   grava a tabela
        print(f"\ndetalhamento por arquivo em {saida}")  #   e avisa onde ficou


if __name__ == "__main__":                            # só roda quando chamado como script
    main()                                            # executa o programa
