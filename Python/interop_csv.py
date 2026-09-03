"""
=============================================================================
FORMATO DE INTERCÂMBIO CSV — TCC Gabriel S. Mozel
=============================================================================
Formato simétrico para trocar simulações com o professor (MATLAB ⇄ Python).

Cada arquivo carrega UMA simulação:

    a1,a8,vel_kmh,pista,deg_pct,fs
    0.1234,0.5678,60,A,60,1000
    ...                              (uma linha por amostra; metadados repetidos)

    a1      aceleração do CHASSI   [m/s²]  — at(1,:) no MATLAB (OPCIONAL)
    a8      aceleração do ASSENTO  [m/s²]  — at(8,:) no MATLAB
    vel_kmh velocidade do veículo  [km/h]  — ENTRADA do modelo
    pista   classe ISO 8608 A–D (ou pista_cn 1–4) — GABARITO, não entrada
    deg_pct grau de saúde da suspensão [%] — GABARITO, não entrada
    fs      taxa de amostragem     [Hz]

A coluna `a1` é OPCIONAL. Sem ela, roda apenas a variante só-assento
(Pipeline_SoAssento) — que precisa somente do acelerômetro do banco e da
velocidade. Com ela, rodam todos os modelos.

IMPORTANTE — o que é entrada e o que é gabarito:
    ENTRADA  : a1, a8, vel_kmh, fs
    GABARITO : pista (a classe é PREDITA pelo Estágio 1) e deg_pct (predito
               pelo Estágio 2). Ambos existem no arquivo apenas para calcular
               as métricas; nenhum modelo os recebe.

Teste cego: omita a coluna `deg_pct`, ou preencha com vazio/NaN. O pipeline
roda normalmente e apenas não calcula erro.

Os metadados também podem vir no NOME do arquivo, no padrão já usado pelo
professor, e nesse caso valem como conferência cruzada contra as colunas:
    sim_017_pistaA_vel060_deg060.csv
=============================================================================
"""

import gzip
import re
from pathlib import Path

import numpy as np
import pandas as pd

# 7 dígitos significativos: verificado que o desvio na predição final é de
# 2e-05 p.p. — cinco ordens de grandeza abaixo do erro do modelo (2,4 p.p.).
# Abaixo de 4 dígitos a predição começa a mudar de verdade.
PRECISAO = "%.7g"

PISTA_PARA_CN = {"A": 1, "B": 2, "C": 3, "D": 4}
CN_PARA_PISTA = {v: k for k, v in PISTA_PARA_CN.items()}

# sim_017_pistaA_vel060_deg060.csv  |  ..._degNA.csv para teste cego
_PADRAO_NOME = re.compile(
    r"sim_(?P<sim_id>\d+)_pista(?P<pista>[A-D])_vel(?P<vel>\d+)_deg(?P<deg>\d+|NA)",
    re.IGNORECASE)


def montar_nome(sim_id, pista, vel_kmh, deg_pct=None):
    """Nome canônico, compatível com o padrão do DoE_Simulacoes.m."""
    deg = "NA" if deg_pct is None or (isinstance(deg_pct, float) and np.isnan(deg_pct)) \
        else f"{int(deg_pct):03d}"
    return f"sim_{int(sim_id):03d}_pista{pista}_vel{int(vel_kmh):03d}_deg{deg}.csv"


def parse_nome(caminho):
    """Extrai metadados do nome do arquivo; {} se o nome não seguir o padrão."""
    m = _PADRAO_NOME.search(Path(caminho).name)
    if not m:
        return {}
    d = m.groupdict()
    return dict(sim_id=int(d["sim_id"]), pista=d["pista"].upper(),
                vel_kmh=float(d["vel"]),
                deg_pct=None if d["deg"].upper() == "NA" else float(d["deg"]))


def salvar_csv(caminho, a1, a8, vel_kmh, pista, deg_pct=None, fs=1000.0,
               compacto=True):
    """Grava uma simulação no formato de intercâmbio.
    `a1` pode ser None: o arquivo sai sem a coluna do chassi, e só a variante
    só-assento poderá ser executada sobre ele.

    compacto=True (padrão): metadados em linhas de comentário no cabeçalho e
    apenas os sinais em colunas — ~6x menor. Se o nome terminar em `.gz`, o
    arquivo sai comprimido.
    compacto=False: metadados repetidos em cada linha (formato longo)."""
    a8 = np.asarray(a8).ravel()
    if a1 is not None:
        a1 = np.asarray(a1).ravel()
        if a1.size != a8.size:
            raise ValueError(f"a1 e a8 têm tamanhos diferentes: {a1.size} vs {a8.size}")

    if isinstance(pista, (int, np.integer)):
        pista = CN_PARA_PISTA[int(pista)]

    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    if compacto:
        # metadados UMA vez, em linhas de comentário; só os sinais em colunas.
        # ~6x menor que repetir os metadados em cada uma das 30 000 linhas.
        deg_txt = "NA" if deg_pct is None else f"{float(deg_pct):g}"
        cab = (f"# formato=intercambio-1\n"
               f"# pista={pista},vel_kmh={float(vel_kmh):g},deg_pct={deg_txt},"
               f"fs={float(fs):g},n={a8.size}\n")
        corpo = pd.DataFrame({**({"a1": a1} if a1 is not None else {}), "a8": a8}) \
                  .to_csv(index=False, float_format=PRECISAO)
        dados = (cab + corpo).encode()
        if str(caminho).endswith(".gz"):
            caminho.write_bytes(gzip.compress(dados, 6))
        else:
            caminho.write_bytes(dados)
        return caminho

    # formato longo: metadados repetidos em cada linha (compatibilidade)
    pd.DataFrame({
        **({"a1": a1} if a1 is not None else {}),
        "a8": a8,
        "vel_kmh": float(vel_kmh),
        "pista": pista,
        "deg_pct": np.nan if deg_pct is None else float(deg_pct),
        "fs": float(fs),
    }).to_csv(caminho, index=False, float_format=PRECISAO)
    return caminho


def carregar_csv(caminho):
    """
    Lê uma simulação. Metadados vêm das colunas; o nome do arquivo, quando
    segue o padrão, é usado como conferência cruzada (divergência é erro —
    pega arquivo renomeado ou copiado por engano).

    Retorna dict com: a1, a8, fs, vel_kmh, pista, pista_cn, deg_pct, arquivo.
    `deg_pct` vem None em teste cego.
    """
    caminho = Path(caminho)

    # cabeçalho compacto: linhas iniciadas por '#' com os metadados
    abrir = gzip.open if str(caminho).endswith(".gz") else open
    meta_cab = {}
    with abrir(caminho, "rt", encoding="utf-8") as fh:
        for linha in fh:
            if not linha.startswith("#"):
                break
            for par in linha.lstrip("#").strip().split(","):
                if "=" in par:
                    k, v = par.split("=", 1)
                    meta_cab[k.strip()] = v.strip()
    df = pd.read_csv(caminho, comment="#")

    # `a8` (assento) é obrigatório; `a1` (chassi) é opcional — sem ele apenas os
    # modelos da variante só-assento podem rodar.
    if "a8" not in df.columns:
        raise ValueError(f"{caminho.name}: falta a coluna obrigatória 'a8'")

    def _const(col, default=None):
        """Metadado: procura na coluna e, se ausente, no cabeçalho comentado."""
        if col not in df.columns:
            if col in meta_cab:
                v = meta_cab[col]
                if v.upper() == "NA":
                    return None
                try:
                    return float(v)
                except ValueError:
                    return v
            return default
        v = df[col].dropna().unique()
        if len(v) == 0:
            return default
        if len(v) > 1:
            raise ValueError(f"{caminho.name}: coluna '{col}' não é constante: {v[:5]}")
        return v[0]

    meta_nome = parse_nome(caminho)

    vel_kmh = _const("vel_kmh", meta_nome.get("vel_kmh"))
    if vel_kmh is None:
        raise ValueError(f"{caminho.name}: velocidade ausente (coluna e nome)")

    pista = _const("pista", meta_nome.get("pista"))
    pista_cn = _const("pista_cn")
    if pista is None and pista_cn is not None:
        pista = CN_PARA_PISTA[int(pista_cn)]
    if pista is None:
        raise ValueError(f"{caminho.name}: classe de pista ausente")
    pista = str(pista).strip().upper()
    if pista not in PISTA_PARA_CN:
        raise ValueError(f"{caminho.name}: pista '{pista}' inválida (esperado A–D)")

    deg_pct = _const("deg_pct", meta_nome.get("deg_pct"))
    if deg_pct is not None and np.isnan(float(deg_pct)):
        deg_pct = None

    fs = float(_const("fs", 1000.0))

    # conferência cruzada nome × conteúdo
    for campo, do_nome in (("vel_kmh", meta_nome.get("vel_kmh")),
                           ("deg_pct", meta_nome.get("deg_pct"))):
        do_conteudo = {"vel_kmh": vel_kmh, "deg_pct": deg_pct}[campo]
        if do_nome is not None and do_conteudo is not None \
                and abs(float(do_nome) - float(do_conteudo)) > 1e-9:
            raise ValueError(
                f"{caminho.name}: '{campo}' diverge entre nome ({do_nome}) "
                f"e conteúdo ({do_conteudo}) — arquivo renomeado?")
    if meta_nome.get("pista") and meta_nome["pista"] != pista:
        raise ValueError(f"{caminho.name}: pista diverge entre nome "
                         f"({meta_nome['pista']}) e conteúdo ({pista})")

    return dict(
        a1=df["a1"].to_numpy(float) if "a1" in df.columns else None,
        a8=df["a8"].to_numpy(float),
        fs=fs, vel_kmh=float(vel_kmh),
        pista=pista, pista_cn=PISTA_PARA_CN[pista],
        deg_pct=None if deg_pct is None else float(deg_pct),
        arquivo=caminho.name,
    )


def listar(pasta, padrao="*.csv"):
    return sorted(Path(pasta).glob(padrao))
