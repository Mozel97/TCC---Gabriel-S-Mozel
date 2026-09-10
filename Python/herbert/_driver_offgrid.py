import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import DoE_Simulacoes as doe
doe.degradacoes = [95, 88, 81, 73, 63, 55]
import gerar_dataset_mfcc as gm
raiz = Path(gm.__file__).resolve().parent / 'dados'
gm.gerar(int(sys.argv[1]), int(sys.argv[2]),
         {gm.FRAME_S: raiz / 'mfcc_offgrid'}, [gm.FRAME_S])
