"""Reúne lo que el agente necesita leer y comprueba que haya aprobación.

    contexto.py ticket <issue>       escribe .tarea/ticket.md
    contexto.py plan <issue>         además exige y escribe .tarea/plan.md
    contexto.py correccion <pr>      además escribe .tarea/comentarios.md

Solo se usan comentarios de personas con acceso al repositorio y del propio flujo.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

MARCA_PLAN = "<!-- plan-agente -->"
BOT_FLUJO = "github-actions[bot]"
CONFIABLES = {"OWNER", "MEMBER", "COLLABORATOR"}
TAREA = Path(".tarea")

Dato = dict[str, Any]


class Detener(Exception):
    """Falta algo que debe resolver una persona."""


def api(ruta: str) -> Any:
    repo = os.environ["GITHUB_REPOSITORY"]
    salida = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", f"repos/{repo}/{ruta}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    paginas = json.loads(salida)
    if paginas and isinstance(paginas[0], list):
        return [dato for pagina in paginas for dato in pagina]
    return paginas[0]


def es_confiable(comentario: Dato) -> bool:
    return comentario["author_association"] in CONFIABLES


def buscar_plan(comentarios: list[Dato]) -> str:
    for c in reversed(comentarios):
        if c["user"]["login"] == BOT_FLUJO and MARCA_PLAN in (c["body"] or ""):
            return str(c["body"])
    raise Detener("No hay un plan publicado. Pon primero la etiqueta agente:planificar.")


def riesgo(cuerpo: str) -> str:
    hallado = re.search(r"### Riesgo\s+(Bajo|Medio|Alto)", cuerpo)
    return hallado.group(1) if hallado else "sin indicar"


def comprobar_riesgo(cuerpo: str, etiquetas: set[str]) -> None:
    nivel = riesgo(cuerpo)
    if nivel in {"Alto", "sin indicar"} and "seguridad-aprobada" not in etiquetas:
        raise Detener(
            f"El riesgo es «{nivel}»: hace falta la etiqueta seguridad-aprobada "
            "antes de poner plan-aprobado."
        )


def ticket_en_texto(issue: Dato, comentarios: list[Dato]) -> str:
    partes = [f"# {issue['title']}", issue["body"] or "(sin descripción)"]
    partes += [
        f"## Comentario de {c['user']['login']}\n\n{c['body']}"
        for c in comentarios
        if es_confiable(c)
    ]
    return "\n\n".join(partes) + "\n"


def escribir_ticket(numero: int, con_plan: bool) -> None:
    issue = api(f"issues/{numero}")
    comentarios = api(f"issues/{numero}/comments")
    TAREA.mkdir(exist_ok=True)
    (TAREA / "ticket.md").write_text(ticket_en_texto(issue, comentarios))
    if con_plan:
        comprobar_riesgo(issue["body"] or "", {e["name"] for e in issue["labels"]})
        (TAREA / "plan.md").write_text(buscar_plan(comentarios))


def escribir_correccion(pr: int) -> None:
    rama = api(f"pulls/{pr}")["head"]["ref"]
    hallado = re.fullmatch(r"agente/issue-(\d+)", rama)
    if not hallado:
        raise Detener(f"La rama {rama} no la creó la fábrica.")
    escribir_ticket(int(hallado.group(1)), con_plan=True)

    notas = []
    for c in api(f"pulls/{pr}/reviews") + api(f"issues/{pr}/comments"):
        if c["body"] and (es_confiable(c) or c["user"]["login"] == BOT_FLUJO):
            notas.append(f"## {c['user']['login']}\n\n{c['body']}")
    for c in api(f"pulls/{pr}/comments"):
        if es_confiable(c):
            lugar = f"{c['path']}:{c.get('line') or '?'}"
            notas.append(f"## {c['user']['login']} en {lugar}\n\n{c['body']}")
    if not notas:
        raise Detener("El pull request no tiene comentarios que atender.")
    (TAREA / "comentarios.md").write_text("\n\n".join(notas) + "\n")


def main() -> int:
    modo, numero = sys.argv[1], int(sys.argv[2])
    try:
        if modo == "correccion":
            escribir_correccion(numero)
        else:
            escribir_ticket(numero, con_plan=modo == "plan")
    except Detener as motivo:
        print(f"::error::{motivo}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
