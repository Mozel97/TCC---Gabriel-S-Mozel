#!/usr/bin/env bash
# Abre o painel interativo do grafo do código (Understand-Anything).
# Só leitura: não chama LLM e nada sai da máquina.
#
# Uso: bash 03-QA/understand-anything/abrir_grafo.sh [--port <n>] [--no-open]
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../.." && pwd)"
PLUGIN="$AQUI/understand-anything-plugin"
VIEWER="$PLUGIN/packages/viewer"
export PATH="$HOME/.local/bin:$PATH"

# O plugin procura o grafo em <raiz>/.ua; aqui .ua aponta para a pasta grafo/.
if [ ! -e "$RAIZ/.ua" ]; then
  ln -s 03-QA/understand-anything/grafo "$RAIZ/.ua"
fi

if [ ! -f "$VIEWER/dist/index.html" ] || [ ! -f "$VIEWER/bin/dist/staleness.js" ]; then
  echo "Compilando o visualizador (só na primeira vez)..."
  (cd "$PLUGIN" && pnpm install --frozen-lockfile && pnpm --filter understand-anything-viewer build)
fi

exec node "$VIEWER/bin/viewer.mjs" "$RAIZ" "$@"
