.PHONY: instalar check backend frontend seguridad fabrica dev-api dev-web

instalar:
	cd backend && uv sync --frozen
	cd frontend && npm ci

# Lo que debe pasar antes de cualquier pull request. El agente usa este mismo comando.
check: backend frontend fabrica

backend:
	cd backend && uv run --frozen ruff check . && uv run --frozen ruff format --check .
	cd backend && uv run --frozen mypy
	cd backend && uv run --frozen pytest -q

frontend:
	cd frontend && npm run lint
	cd frontend && npm test
	cd frontend && npm run build

seguridad:
	cd backend && uv run --frozen bandit -q -ll -r app ../scripts -x ../scripts/tests
	cd backend && uv run --frozen pip-audit
	cd frontend && npm audit --audit-level=high

# Pruebas de los scripts de la propia fábrica.
fabrica:
	cd scripts && python3 -m unittest discover -q -s tests -t .

dev-api:
	cd backend && uv run uvicorn app.main:app --reload

dev-web:
	cd frontend && npm run dev
