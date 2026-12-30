"""Mide la fábrica con lo que ya quedó registrado en GitHub.

    python3 scripts/metricas.py dueño/repositorio

Necesita la CLI de GitHub (`gh`) con la sesión iniciada.
"""

import os
import re
import sys
from typing import Any

from contexto import BOT_FLUJO, api

MARCA_PETICIONES = re.compile(r"<!-- peticiones-agente:(\d+) -->")


def peticiones_totales(comentarios: list[dict[str, Any]]) -> int:
    return sum(
        int(peticiones)
        for c in comentarios
        if c["user"]["login"] == BOT_FLUJO
        for peticiones in MARCA_PETICIONES.findall(c["body"] or "")
    )


def resumen(prs: list[dict[str, Any]], comentarios: list[dict[str, Any]]) -> str:
    propios = [p for p in prs if p["head"]["ref"].startswith("agente/issue-")]
    aceptados = [p for p in propios if p["merged_at"]]
    rechazados = [p for p in propios if p["state"] == "closed" and not p["merged_at"]]
    corregidos = [p for p in propios if any(e["name"] == "corregido" for e in p["labels"])]
    peticiones = peticiones_totales(comentarios)
    por_cambio = f"{peticiones / len(aceptados):.1f}" if aceptados else "sin cambios aceptados aún"
    return "\n".join(
        [
            f"Pull requests del agente:   {len(propios)}",
            f"Aceptados:                  {len(aceptados)}",
            f"Rechazados:                 {len(rechazados)}",
            f"Con correcciones pedidas:   {len(corregidos)}",
            f"Peticiones a Gemini:        {peticiones}",
            f"Peticiones por aceptado:    {por_cambio}",
        ]
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    os.environ["GITHUB_REPOSITORY"] = sys.argv[1]
    print(resumen(api("pulls?state=all&per_page=100"), api("issues/comments?per_page=100")))
