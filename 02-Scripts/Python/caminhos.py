"""
=============================================================================
CAMINHOS DO PROJETO
=============================================================================
Unico lugar com os caminhos de dados, modelos e resultados. Todo script de
02-Scripts/Python comeca com

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # 02-Scripts/Python
    import caminhos as C

(parents[2] nos scripts de 6_diagnostico/<subpasta>) e usa C.DADOS, C.MODELOS,
C.METRICAS etc. Ao ser importado, este modulo poe as pastas de etapa no
sys.path, e os scripts continuam a se importar pelo nome (import DoE_Simulacoes,
import gerar_dataset_mfcc), como antes da reorganizacao.

As saidas podem ser desviadas por variavel de ambiente, para conferir uma
reexecucao sem sobrescrever os resultados versionados:

    TCC_MODELOS=/tmp/m TCC_LOGS=/tmp/l python 3_modelos/Pipeline_SoAssento.py mfcc_vcont

Mapa das pastas de dados (dentro de C.DADOS):

    resultados_10 ... resultados_60   campanha A (fase variavel), .npz + dataset_ML.csv
    resultados_fixedphase             campanha B (fase fixa por grupo)
    mfcc                              campanha C, grade de 10 p.p. e seis velocidades
    mfcc_vcont                        campanha C refeita com velocidades continuas
    mfcc_5pp, mfcc_5pp_f10, _f15      campanhas D, E e F (grade de 5 p.p.; quadros de 5, 10, 15 s)
    mfcc_offgrid                      campanha G, saude fora da grade
    mfcc_offgrid_vcont                campanha G refeita com velocidades continuas
    campanha_generica                 treino do modelo generico
    campanha_herbertdom, _vprof       treino no dominio do orientador
    orientador/                       datasets do orientador (fora do git)
=============================================================================
"""
import os
import sys
from pathlib import Path

PY = Path(__file__).resolve().parent             # 02-Scripts/Python
SCRIPTS = PY.parent                              # 02-Scripts
RAIZ = SCRIPTS.parent                            # raiz do repositorio
DOC = RAIZ / "01-Documentacao"
QA = RAIZ / "03-QA"


def _pasta(variavel, padrao):
    return Path(os.environ.get(variavel, padrao))


# entradas
DADOS = _pasta("TCC_DADOS", PY / "dados")
DADOS_ORIENTADOR = DADOS / "orientador"

# saidas (desviaveis por variavel de ambiente)
MODELOS = _pasta("TCC_MODELOS", PY / "modelos_treinados")
METRICAS = _pasta("TCC_METRICAS", QA / "metricas")
LOGS = _pasta("TCC_LOGS", QA / "logs")
FIGURAS = _pasta("TCC_FIGURAS", QA / "figuras")
FIG_LATEX = _pasta("TCC_FIG_LATEX", DOC / "LaTeX" / "0-figuras")

# referencias fixas
LATEX = DOC / "LaTeX"
VERSOES = DOC / "Versoes-anteriores"
MATLAB = SCRIPTS / "MATLAB"
CARRO_BIOD = MATLAB / "base_Fedatto" / "Carro_biod.m"
PROJETO_ORIENTADOR = MATLAB / "projeto_orientador"
EXEMPLOS = PY / "6_diagnostico" / "exemplos"
PACOTE_BANCA = PY / "6_diagnostico" / "pacote_banca"

# pastas de etapa no sys.path, logo depois da pasta do script em execucao
ETAPAS = ["1_simulacao", "2_atributos", "3_modelos", "4_avaliacao", "5_figuras",
          "6_diagnostico", "6_diagnostico/exemplos", "6_diagnostico/intercambio",
          "7_documento", "dados_orientador"]
for _etapa in reversed(ETAPAS):
    _p = str(PY / _etapa)
    if _p not in sys.path:
        sys.path.insert(1, _p)
