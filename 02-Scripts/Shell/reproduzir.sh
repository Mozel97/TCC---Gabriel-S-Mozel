#!/usr/bin/env bash
# =============================================================================
# REPRODUCAO DOS RESULTADOS DO TEXTO, A PARTIR DOS DADOS VERSIONADOS
# =============================================================================
# Etapas (nenhuma simula de novo, exceto a 0 se pedida):
#   0. --simular : regera todos os dados (regerar_tudo.sh, horas)
#   1. confere o simulador contra a base MATLAB
#   2. retreina o sistema final (so assento) e a referencia (dois sensores)
#   3. linhas de base, teste fora da grade, vies por nivel e validacao 2
#   4. regera as figuras do LaTeX
#   5. compila o TCC (se houver latexmk/XeLaTeX)
# Modelos, metricas e figuras sao regravados nas pastas versionadas; o resumo
# do `git diff` ao final mostra se algo mudou (o esperado e nada mudar).
#
# Uso:  bash 02-Scripts/Shell/reproduzir.sh [--simular]
# =============================================================================
set -eu
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PYTHON:-$RAIZ/.venv/bin/python}"
S="$RAIZ/02-Scripts/Python"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
passo() { echo; echo "=== $* ==="; }

if [ "${1:-}" = "--simular" ]; then
  passo "0. regeracao dos dados de simulacao"
  bash "$RAIZ/02-Scripts/Shell/regerar_tudo.sh"
fi

passo "1. simulador contra a base MATLAB"
"$PY" "$RAIZ/03-QA/verificacao/conferir_base.py" | tail -15

passo "2. sistema final e referencia (velocidades continuas)"
"$PY" "$S/3_modelos/Pipeline_SoAssento.py" mfcc_vcont | tail -4
"$PY" "$S/3_modelos/Regressao_Degradacao_Pipeline.py" mfcc_vcont | tail -4

passo "3. avaliacoes citadas no texto"
"$PY" "$S/4_avaliacao/linhas_de_base.py" | tail -6
"$PY" "$S/4_avaliacao/Teste_ForaDaGrade_vcont.py" | tail -3
"$PY" "$S/4_avaliacao/Vies_por_Nivel.py" | head -2
if ls "$S/dados/resultados_fixedphase/"*.npz >/dev/null 2>&1; then
  "$PY" "$S/4_avaliacao/Validacao2_Reexecucao.py" | tail -6
else
  echo "validacao 2 pulada: faltam os .npz da campanha B (regerar com regerar_tudo.sh B)"
fi

passo "4. figuras do LaTeX"
"$PY" "$S/5_figuras/Figuras_LaTeX.py" | grep -- "->" | sort -u

passo "5. TCC em LaTeX"
if command -v latexmk >/dev/null 2>&1; then
  (cd "$RAIZ/01-Documentacao/LaTeX" && latexmk -r _latexmkrc -interaction=nonstopmode main.tex >/dev/null 2>&1 \
     && echo "PDF em 01-Documentacao/LaTeX/build/main.pdf" || echo "falha na compilacao: ver build/main.log")
else
  echo "latexmk nao encontrado: compile no Overleaf (XeLaTeX) ou instale o TeX Live"
fi

passo "o que mudou nas pastas versionadas"
# ignora so os metadados de execucao (data de geracao e pasta temporaria de entrada)
git -C "$RAIZ" diff --stat -I'"gerado_em"' -I'"entrada"' -- \
    02-Scripts/Python/modelos_treinados 03-QA/metricas 01-Documentacao/LaTeX/0-figuras 03-QA/figuras
echo "(vazio = tudo reproduzido sem diferenca; para voltar aos arquivos versionados: git checkout -- <pasta>)"
