"""Saca el texto final y el costo de una ejecución del agente.

    leer_ejecucion.py <archivo de ejecución> <archivo de texto de salida>

Suma el costo en .tarea/costo.txt, porque una tarea puede tener varios intentos.
"""

import json
import sys
from pathlib import Path
from typing import Any

COSTO = Path(".tarea/costo.txt")


def resultado(mensajes: list[dict[str, Any]]) -> tuple[str, float]:
    finales = [m for m in mensajes if m.get("type") == "result"]
    if not finales:
        return "El agente terminó sin dar un resultado.", 0.0
    ultimo = finales[-1]
    texto = ultimo.get("result") or f"El agente se detuvo: {ultimo.get('subtype', 'desconocido')}."
    # Sin comentarios HTML, para que el agente no pueda imitar las marcas de la fábrica.
    return str(texto).replace("<!--", "&lt;!--"), float(ultimo.get("total_cost_usd") or 0)


def main() -> int:
    origen, destino = Path(sys.argv[1]), Path(sys.argv[2])
    if origen.is_file():
        texto, costo = resultado(json.loads(origen.read_text()))
    else:
        texto, costo = "El agente no llegó a ejecutarse.", 0.0
    COSTO.parent.mkdir(exist_ok=True)
    previo = float(COSTO.read_text()) if COSTO.exists() else 0.0
    COSTO.write_text(f"{previo + costo:.4f}")
    destino.write_text(texto + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
