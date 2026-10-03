"""Auxiliar de regerar_tudo.py: roda um DoE de sinal bruto (campanhas A e B)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos  # noqa: F401  (poe as etapas no sys.path)
import DoE_Simulacoes as doe
doe.run_doe(sys.argv[1], seed_base=int(sys.argv[2]),
            seed_group_size=int(sys.argv[3]))
