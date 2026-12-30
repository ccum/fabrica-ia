"""Frena cambios del agente que deben quedar en manos de una persona.

Revisa el índice de git, no la carpeta de trabajo: así se ejecuta siempre la
versión aprobada de este archivo y no una que venga dentro del cambio.
"""

import subprocess
import sys

MAX_LINEAS = 400
CARPETAS_PROTEGIDAS = (".github/", ".claude/", ".gemini/", ".agents/", "scripts/", "docs/")
ARCHIVOS_PROTEGIDOS = {
    ".gitignore",
    "CLAUDE.md",
    "Makefile",
    "backend/pyproject.toml",
    "backend/uv.lock",
    "frontend/biome.json",
    "frontend/package-lock.json",
    "frontend/package.json",
    "frontend/tsconfig.json",
    "frontend/vite.config.ts",
}
MODOS_NORMALES = {"000000", "100644", "100755"}


def problemas(crudo: str, numeros: str) -> list[str]:
    """Recibe las salidas de `git diff --raw -z` y `git diff --numstat -z`."""
    hallados = []
    campos = crudo.split("\0")[:-1]
    if not campos:
        return ["El agente no cambió ningún archivo."]
    for info, ruta in zip(campos[::2], campos[1::2], strict=True):
        if info.split()[1] not in MODOS_NORMALES:
            hallados.append(f"{ruta}: no se aceptan enlaces simbólicos ni submódulos.")
        nombre = ruta.rsplit("/", 1)[-1]
        if (
            ruta.startswith(CARPETAS_PROTEGIDAS)
            or ruta in ARCHIVOS_PROTEGIDOS
            or nombre.startswith(".env")
            or nombre in {".gitattributes", ".npmrc"}
        ):
            hallados.append(f"{ruta}: archivo protegido, lo cambia una persona.")

    lineas = 0
    for registro in numeros.split("\0")[:-1]:
        mas, menos, ruta = registro.split("\t", 2)
        if mas == "-":
            hallados.append(f"{ruta}: no se aceptan archivos binarios.")
        else:
            lineas += int(mas) + int(menos)
    if lineas > MAX_LINEAS:
        hallados.append(f"Son {lineas} líneas y el máximo es {MAX_LINEAS}: divide el ticket.")
    return hallados


def git_diff(formato: str) -> str:
    return subprocess.run(
        ["git", "diff", "--cached", "--no-renames", "-z", formato],
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def main() -> int:
    hallados = problemas(git_diff("--raw"), git_diff("--numstat"))
    for problema in hallados:
        print(f"::error::{problema}")
    return 1 if hallados else 0


if __name__ == "__main__":
    sys.exit(main())
