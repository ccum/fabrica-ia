#!/usr/bin/env bash
# Ejecuta Gemini CLI con permisos mínimos y deja el resultado en .tarea/ejecucion.json.
#   scripts/gemini.sh lectura|construccion <turnos máximos> <instrucción>
# Necesita GEMINI_API_KEY y GEMINI_MODEL.
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION=0.74.1
modo=$1 turnos=$2 instruccion=$3
politica="$PWD/scripts/politicas/$modo.toml"
[ -f "$politica" ] || { echo "::error::No existe la política $modo."; exit 1; }
: "${GEMINI_API_KEY:?Falta el secreto GEMINI_API_KEY}" "${GEMINI_MODEL:?Falta la variable GEMINI_MODEL}"

# Una configuración dentro del repositorio podría cambiar los permisos del agente.
for ruta in .gemini .agents .env; do
  [ ! -e "$ruta" ] || { echo "::error::$ruta no se permite en el repositorio."; exit 1; }
done

mkdir -p .tarea
: > .tarea/ejecucion.json

# Todo lo propio de la CLI queda fuera del repositorio.
casa=$(mktemp -d)
mkdir -p "$casa/.gemini"
printf '%s\n' node_modules/ .venv/ dist/ .git/ > "$casa/ignorar"
# respectGitIgnore: el ticket y el plan están en .tarea/, que git ignora.
cat > "$casa/.gemini/settings.json" <<JSON
{
  "model": { "maxSessionTurns": $turnos },
  "context": {
    "fileName": ["CLAUDE.md"],
    "fileFiltering": { "respectGitIgnore": false, "customIgnoreFilePaths": ["$casa/ignorar"] }
  },
  "privacy": { "usageStatisticsEnabled": false },
  "security": {
    "auth": { "selectedType": "gemini-api-key" },
    "environmentVariableRedaction": { "enabled": true }
  }
}
JSON

if [ -z "${GEMINI_BIN:-}" ]; then
  npm install --silent --no-audit --no-fund --ignore-scripts --prefix "$casa/cli" "@google/gemini-cli@$VERSION"
  GEMINI_BIN="$casa/cli/node_modules/.bin/gemini"
fi

GEMINI_CLI_HOME="$casa" "$GEMINI_BIN" --skip-trust --approval-mode default --extensions none \
  --admin-policy "$politica" --model "$GEMINI_MODEL" --output-format json \
  --prompt "$instruccion" < /dev/null > .tarea/ejecucion.json || {
  codigo=$?
  printf '{"codigo": %d, "turnos": %d}\n' "$codigo" "$turnos" > .tarea/ejecucion.json
  exit "$codigo"
}
