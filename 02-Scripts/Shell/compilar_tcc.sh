#!/usr/bin/env bash
# =============================================================================
# COMPILA O TCC EM LaTeX E CONFERE O LIMITE DE PAGINAS
# =============================================================================
# Uso (de qualquer pasta):
#   bash 02-Scripts/Shell/compilar_tcc.sh            compila so o que mudou
#   bash 02-Scripts/Shell/compilar_tcc.sh --limpo    apaga os auxiliares e compila do zero
#   bash 02-Scripts/Shell/compilar_tcc.sh --final    compilacao limpa e copia para
#                                                     01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf
#   bash 02-Scripts/Shell/compilar_tcc.sh --abrir    compila e abre o PDF
# As opcoes podem ser combinadas (por exemplo: --final --abrir).
#
# Ao final mostra: paginas do corpo (Introducao a Conclusao, limite de 15),
# paginas do pos-texto (limite de 5), linhas que estouram a margem, referencias
# e citacoes indefinidas e campos de dados.tex ainda em amarelo.
# =============================================================================
set -u
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$RAIZ/01-Documentacao/LaTeX" || exit 1
LIMPO=0; FINAL=0; ABRIR=0
for a in "$@"; do
  case "$a" in
    --limpo) LIMPO=1 ;;
    --final) LIMPO=1; FINAL=1 ;;
    --abrir) ABRIR=1 ;;
    *) echo "opcao desconhecida: $a (use --limpo, --final ou --abrir)"; exit 2 ;;
  esac
done
command -v latexmk >/dev/null || { echo "latexmk nao encontrado: confira o TeX Live no PATH"; exit 1; }

if [ $LIMPO = 1 ]; then
  echo "apagando auxiliares de build/ ..."
  latexmk -r _latexmkrc -C main.tex >/dev/null 2>&1
fi
mkdir -p build
echo "compilando (XeLaTeX, BibTeX e glossarios; a primeira vez leva ~1 min) ..."
if ! latexmk -r _latexmkrc -interaction=nonstopmode main.tex > build/compilar_tcc.txt 2>&1 \
   || [ ! -f build/main.pdf ]; then
  echo
  echo "FALHOU. Primeiros erros (arquivo:linha: mensagem):"
  grep -nE "^\./[^:]+:[0-9]+:|^! " build/main.log 2>/dev/null | head -15
  echo "log completo: 01-Documentacao/LaTeX/build/main.log"
  exit 1
fi

TOTAL=$(pdfinfo build/main.pdf 2>/dev/null | awk '/^Pages:/ {print $2}')
read -r INI REF < <(pdftotext build/main.pdf - 2>/dev/null | awk 'BEGIN {RS="\f"}
  !/Sumário/ && ini == "" && /(^|\n)1\. INTRODUÇÃO(\n|$)/ {ini = NR}
  !/Sumário/ && ref == "" && /(^|\n)REFERÊNCIAS(\n|$)/   {ref = NR}
  END {print (ini == "" ? 0 : ini), (ref == "" ? 0 : ref)}')
CORPO=$(( REF - INI )); POS=$(( TOTAL - REF + 1 ))
OVER=$(grep -c "Overfull" build/main.log)
REFS=$(grep -cE "Reference .* undefined" build/main.log)
CITS=$(grep -cE "Citation .* undefined" build/main.log)
AMARELO=$(grep -c "colorbox{yellow}" dados.tex)
marca() { if [ "$1" -le "$2" ]; then echo "ok"; else echo "PASSOU DO LIMITE"; fi; }

echo
echo "PDF        : 01-Documentacao/LaTeX/build/main.pdf ($TOTAL paginas)"
if [ "$INI" -gt 0 ] && [ "$REF" -gt 0 ]; then
  echo "corpo      : $CORPO paginas, da Introducao a Conclusao (limite 15): $(marca $CORPO 15)"
  echo "pos-texto  : $POS paginas, referencias e apendices (limite 5): $(marca $POS 5)"
else
  echo "corpo      : nao foi possivel localizar '1. INTRODUÇÃO' e 'REFERÊNCIAS' no PDF"
fi
echo "avisos     : $OVER linhas estourando a margem | $REFS referencias e $CITS citacoes indefinidas"
[ "$AMARELO" -gt 0 ] && echo "dados.tex  : $AMARELO campos ainda marcados em amarelo (orientador, banca, data)"

if [ $FINAL = 1 ]; then
  cp build/main.pdf TCC_Gabriel_Mozel.pdf
  echo
  echo "PDF final  : 01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf"
  [ "$AMARELO" -gt 0 ] && echo "ATENCAO    : preencha os campos em amarelo de dados.tex antes de entregar"
fi
if [ $ABRIR = 1 ]; then
  xdg-open "$( [ $FINAL = 1 ] && echo TCC_Gabriel_Mozel.pdf || echo build/main.pdf )" >/dev/null 2>&1 &
fi
exit 0
