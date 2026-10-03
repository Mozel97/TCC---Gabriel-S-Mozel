#!/usr/bin/env bash
# Roda os exemplos de 02-Scripts/Python/6_diagnostico/exemplos e grava as saidas
# em _saidas_exemplos.txt, na pasta dos exemplos.
# Uso:  bash 02-Scripts/Shell/rodar_exemplos.sh            (usa o .venv da raiz)
#       bash 02-Scripts/Shell/rodar_exemplos.sh python3    (outro interpretador)
set -u
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$RAIZ/02-Scripts/Python/6_diagnostico/exemplos"
PY="${1:-}"
if [ -z "$PY" ]; then
  if [ -x "$RAIZ/.venv/bin/python" ]; then PY="$RAIZ/.venv/bin/python"; else PY=python3; fi
fi
LOG=_saidas_exemplos.txt

rodar() {
  echo
  echo "\$ python diagnosticar.py $*"
  "$PY" diagnosticar.py "$@" 2>&1 | grep -v RuntimeWarning
}

{
  echo "# saidas geradas em $(date '+%d/%m/%Y %H:%M') com $PY"
  rodar ex1_arquivo_unico/seat_accel_road_B_speed_7.000000e+01kmh.csv
  rodar ex1_arquivo_unico/seat_accel_road_B_speed_7.000000e+01kmh.csv --modelo final
  rodar ex2_pasta_veiculo/damage_30pct_factor_0p70
  rodar ex2_pasta_veiculo/damage_30pct_factor_0p70 --calibrar 1.0629,-8.535
  rodar ex3_celular_ruidoso/damage_15pct_factor_0p85
  rodar ex3_celular_ruidoso/damage_15pct_factor_0p85 --modelo final
  rodar ex4_formato_tcc
  rodar ex5_teste_cego/veiculo_misterioso
} 2>&1 | tee "$LOG"

echo
echo "Exemplo 6, espectro por grau de degradacao (~1 min):"
echo "  $PY ../../5_figuras/Figura_FFT_Degradacao.py --pista C --vel 80 --saida ex6_espectro"
echo
echo "saidas completas em $(pwd)/$LOG"
