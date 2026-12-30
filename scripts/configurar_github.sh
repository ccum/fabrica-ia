#!/usr/bin/env bash
# Configura el repositorio de GitHub: etiquetas, variables, entorno y protección de main.
# Uso, desde la raíz del repositorio y con `gh auth login` hecho:
#   scripts/configurar_github.sh
set -euo pipefail
cd "$(dirname "$0")/.."

repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
usuario=$(gh api user --jq .login)
echo "Repositorio: $repo · aprobador: $usuario"

if grep -q '@TU_USUARIO' .github/CODEOWNERS; then
  printf '* @%s\n' "$usuario" > .github/CODEOWNERS
  echo "CODEOWNERS actualizado: súbelo con un commit."
fi

etiqueta() { gh label create "$1" --color "$2" --description "$3" --force; }
etiqueta agente:planificar 1d76db "Pide un plan al agente"
etiqueta plan-aprobado 0e8a16 "Una persona aprobó el plan: construir"
etiqueta seguridad-aprobada 5319e7 "Revisión de seguridad hecha, obligatoria en riesgo alto"
etiqueta agente:corregir fbca04 "Pide al agente atender los comentarios"
etiqueta corregido c5def5 "El agente hizo correcciones"
etiqueta necesita-persona d93f0b "El agente no pudo terminar"

gh variable set CLAUDE_MODEL --body "claude-sonnet-5-6"
gh variable set APROBADORES_PRODUCCION --body "[\"$usuario\"]"
gh variable set FABRICA_ACTIVA --body "false"
gh api -X PUT "repos/$repo/environments/produccion" --silent

reglas=$(gh api "repos/$repo/rulesets" --jq '.[].name' 2>/dev/null || true)
if [[ "$reglas" == *"Proteger main"* ]]; then
  echo "La protección de main ya existe."
elif gh api -X POST "repos/$repo/rulesets" --silent --input - <<'JSON'
{
  "name": "Proteger main",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "bypass_actors": [{ "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request" }],
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": false,
        "required_review_thread_resolution": true
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "backend" },
          { "context": "frontend" },
          { "context": "fabrica" },
          { "context": "seguridad" }
        ]
      }
    }
  ]
}
JSON
then
  echo "main protegida."
else
  echo "ATENCIÓN: main quedó SIN protección. En un repositorio privado hace falta GitHub Pro."
fi

echo "Listo. La fábrica está apagada; sigue con el paso 3 del README."
