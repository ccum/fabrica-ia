"""Saca el texto final y las peticiones de una ejecución del agente.

    leer_ejecucion.py <archivo de ejecución> <archivo de texto de salida>

Suma las peticiones en .tarea/peticiones.txt, porque una tarea puede tener varios intentos.
"""

import json
import sys
from pathlib import Path
from typing import Any

PETICIONES = Path(".tarea/peticiones.txt")
SIN_TURNOS = 53  # Código de salida de Gemini CLI al llegar al máximo de turnos.


def resultado(ejecucion: dict[str, Any]) -> tuple[str, int]:
    codigo = ejecucion.get("codigo")
    if codigo == SIN_TURNOS:
        turnos = int(ejecucion["turnos"])
        return f"El agente se detuvo: llegó al máximo de {turnos} turnos.", turnos
    if codigo is not None:
        # Al fallar, la CLI no informa de cuántas peticiones hizo.
        return (
            f"El agente falló con el código {codigo}. "
            "El registro de la ejecución dice por qué; puede ser la cuota diaria de Gemini.",
            0,
        )
    modelos = ejecucion.get("stats", {}).get("models", {}).values()
    peticiones = sum(int(m["api"]["totalRequests"]) for m in modelos)
    texto = ejecucion.get("response") or "El agente terminó sin dar un resultado."
    # Sin comentarios HTML, para que el agente no pueda imitar las marcas de la fábrica.
    return str(texto).replace("<!--", "&lt;!--"), peticiones


def main() -> int:
    origen, destino = Path(sys.argv[1]), Path(sys.argv[2])
    if origen.is_file() and origen.stat().st_size:
        texto, peticiones = resultado(json.loads(origen.read_text()))
    else:
        texto, peticiones = "El agente no llegó a ejecutarse.", 0
    PETICIONES.parent.mkdir(exist_ok=True)
    previas = int(PETICIONES.read_text()) if PETICIONES.exists() else 0
    PETICIONES.write_text(str(previas + peticiones))
    destino.write_text(texto + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
