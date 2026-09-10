#!/usr/bin/env bash
# =============================================================================
# REGERACAO COMPLETA APOS AS CORRECOES EM DoE_Simulacoes.py
# =============================================================================
# Correcoes aplicadas na fonte:
#   linha 141 — Kv passa a usar k3*w/k4*w (era c3*w/c4*w), conforme Carro_biod.m
#   linha 113 — m13 = 32,697 (era 62,697), fechando os ~90 kg do biodinamico
#
# A aceleracao do assento muda ~15 % em RMS, entao TODAS as campanhas e todos
# os modelos precisam ser refeitos. Ordem: primeiro as campanhas de MFCC, que
# sustentam o sistema final e os numeros de destaque; depois as campanhas com
# sinal bruto, que ocupam disco.
#
# Uso:  bash regerar_tudo.sh
# =============================================================================
set -u
cd "$(dirname "$0")/../.." || exit 1
RAIZ=$(pwd)
VENV="$RAIZ/Python/.venv/bin/python3"
COD="$RAIZ/TCC_Final/01_CODIGO"
DADOS="$RAIZ/TCC_Final/02_DADOS"
LOG="$RAIZ/Python/herbert/regeracao.log"
export OMP_NUM_THREADS=1
export PYTHONPATH="$COD/simulacao:$COD/features"

msg() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

msg "=== inicio da regeracao ==="
msg "Kv e m13 corrigidos na fonte; conferindo antes de gastar tempo de CPU"
"$VENV" "$RAIZ/Python/herbert/conferir_base.py" 2>&1 | sed -n '1,22p' | tee -a "$LOG"

cd "$RAIZ/Python" || exit 1

# --------------------------------------------------------------- campanha C
# 30 rodadas x 144 sims, grade de 10 p.p. — base do sistema final
msg ""
msg "--- CAMPANHA C — MFCC, grade de 10 p.p. (30 rodadas x 144 = 4320 sims)"
rm -f "$DADOS/processados/features_mfcc/campanha_C_mfcc/"*.csv
for i in $(seq 0 29); do echo "$((1000 + i*100)) $i"; done | \
  xargs -P 4 -n 2 "$VENV" "$COD/features/gerar_dataset_mfcc.py" >> "$LOG" 2>&1
msg "    -> $(ls "$DADOS/processados/features_mfcc/campanha_C_mfcc/"*.csv 2>/dev/null | wc -l) arquivos"

# ------------------------------------------------------------ campanhas D/E/F
# mesma passada gera os tres comprimentos de quadro (5, 10 e 15 s)
msg ""
msg "--- CAMPANHAS D/E/F — grade de 5 p.p., quadros de 5/10/15 s (30 x 264 = 7920 sims)"
for d in campanha_D_mfcc_5pp campanha_E_mfcc_5pp_quadro10s campanha_F_mfcc_5pp_quadro15s; do
  rm -f "$DADOS/processados/features_mfcc/$d/"*.csv
done
for i in $(seq 0 29); do echo "$((5000 + i*100)) $((100+i)) 5 10,15"; done | \
  xargs -P 4 -n 4 "$VENV" "$COD/features/gerar_dataset_mfcc.py" >> "$LOG" 2>&1
for d in campanha_D_mfcc_5pp campanha_E_mfcc_5pp_quadro10s campanha_F_mfcc_5pp_quadro15s; do
  msg "    $d -> $(ls "$DADOS/processados/features_mfcc/$d/"*.csv 2>/dev/null | wc -l) arquivos"
done

# --------------------------------------------------------------- campanha G
# graus ausentes da grade de treino: 55, 63, 73, 81, 88 e 95 %
msg ""
msg "--- CAMPANHA G — fora da grade (3 rodadas x 144 = 432 sims)"
rm -f "$RAIZ/Python/dados/mfcc_offgrid/"*.csv
for s in 8000 8100 8200; do
  "$VENV" - "$s" <<'PY' >> "$LOG" 2>&1
import sys, runpy
sys.path.insert(0, __import__("os").environ["PYTHONPATH"].split(":")[0])
import DoE_Simulacoes as doe
doe.degradacoes = [95, 88, 81, 73, 63, 55]     # graus ineditos
sys.argv = ["gerar_dataset_mfcc.py", sys.argv[1], "900"]
import gerar_dataset_mfcc as gm
gm.SAIDA_SUBDIR = "mfcc_offgrid"
runpy.run_module("gerar_dataset_mfcc", run_name="__main__")
PY
done
msg "    -> $(ls "$RAIZ/Python/dados/mfcc_offgrid/"*.csv 2>/dev/null | wc -l) arquivos"

msg ""
msg "=== campanhas de MFCC concluidas ==="
