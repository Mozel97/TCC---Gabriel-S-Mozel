#!/usr/bin/env bash
# =============================================================================
# REGERACAO DOS DADOS DE SIMULACAO
# =============================================================================
# Confere o simulador contra a base MATLAB e regera as campanhas:
#   C, D/E/F, G, B e A   pelo 02-Scripts/Python/1_simulacao/regerar_tudo.py
#                        (14 400 simulacoes, ~2,5 h com 4 processos; a A ocupa ~23 GB)
#   C e G com velocidades continuas, que sustentam o sistema final
#                        (gerar_campanha_vcont.py, ~40 min)
# Os resultados vao para 02-Scripts/Python/dados/.
#
# Uso:  bash 02-Scripts/Shell/regerar_tudo.sh              (todas as etapas)
#       bash 02-Scripts/Shell/regerar_tudo.sh C G          (so as etapas pedidas: C DEF G B A VC)
# Outro interpretador: PYTHON=/caminho/python bash ...
# =============================================================================
set -eu
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PYTHON:-$RAIZ/.venv/bin/python}"
SIM="$RAIZ/02-Scripts/Python/1_simulacao"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

echo "=== conferencia do simulador contra Carro_biod.m ==="
"$PY" "$RAIZ/03-QA/verificacao/conferir_base.py" | sed -n '1,22p'

ETAPAS=("$@")
[ ${#ETAPAS[@]} -eq 0 ] && ETAPAS=(C DEF G B A VC)
PADRAO=()
for e in "${ETAPAS[@]}"; do [ "$e" != VC ] && PADRAO+=("$e"); done
[ ${#PADRAO[@]} -gt 0 ] && "$PY" "$SIM/regerar_tudo.py" "${PADRAO[@]}"

if printf '%s\n' "${ETAPAS[@]}" | grep -qx VC; then
  echo "=== campanhas C e G com velocidades continuas ==="
  "$PY" "$SIM/gerar_campanha_vcont.py" 30 4
  "$PY" "$SIM/gerar_campanha_vcont.py" --offgrid 3 3
fi
