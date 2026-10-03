"""Auxiliar de regerar_tudo.py: campanha G, graus de saude fora da grade."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
import DoE_Simulacoes as doe
doe.degradacoes = [95, 88, 81, 73, 63, 55]
import gerar_dataset_mfcc as gm
gm.gerar(int(sys.argv[1]), int(sys.argv[2]),
         {gm.FRAME_S: C.DADOS / "mfcc_offgrid"}, [gm.FRAME_S])
