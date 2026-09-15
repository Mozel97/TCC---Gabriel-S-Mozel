#!/usr/bin/env bash
# Roda todos os exemplos de 06_EXEMPLOS e grava as saidas em _saidas_exemplos.txt.
# Uso:  bash rodar_exemplos.sh            (usa o ambiente do projeto, se houver)
#       bash rodar_exemplos.sh python3    (usa outro interpretador)
set -u
cd "$(dirname "$0")"
PY="${1:-}"
if [ -z "$PY" ]; then
  if [ -x ../../Python/.venv/bin/python ]; then PY=../../Python/.venv/bin/python; else PY=python3; fi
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
echo "Exemplo 6 — espectro por grau de degradacao (~1 min):"
echo "  $PY ../01_CODIGO/analise/Figura_FFT_Degradacao.py --pista C --vel 80 --saida ex6_espectro"
echo
echo "saidas completas em $(pwd)/$LOG"
