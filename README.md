# Fábrica de software con IA

API en Python (FastAPI) y web en React, con un flujo donde el agente planifica, construye y revisa, y **una persona aprueba**.

La app de ejemplo registra movimientos con datos ficticios y guarda todo en memoria: al reiniciar la API se borran.

## Cómo fluye una tarea

| Paso | Quién lo hace | Cómo avanza |
|---|---|---|
| 1. Ticket | Tú | Formulario de issue con criterios y riesgo |
| 2. Plan | Agente, solo lectura | Pones la etiqueta `agente:planificar` |
| 3. **Aprobar el plan** | **Tú** | Pones `plan-aprobado`. Si el riesgo es alto, antes va `seguridad-aprobada` |
| 4. Construcción | Agente, con un reintento | Abre un pull request, o pone `necesita-persona` |
| 5. Controles | CI | `backend`, `frontend`, `fabrica` y `seguridad` en verde |
| 6. Revisión | Agente | Comenta errores posibles; no aprueba |
| 7. **Aprobar y hacer merge** | **Tú** | O pones `agente:corregir` para que atienda tus comentarios |
| 8. **Producción** | **Tú** | Flujo manual «4 · Desplegar» |

## Ponerla en marcha

Necesitas `git`, [uv](https://docs.astral.sh/uv/), Node 24 y la [CLI de GitHub](https://cli.github.com). Para que `main` quede protegida en un repositorio privado hace falta GitHub Pro.

**1. Prueba local**

```bash
make instalar
make check
make dev-api     # en una terminal
make dev-web     # en otra; abre http://localhost:5173
```

**2. Sube el repositorio y configúralo**

```bash
git init -b main && git add -A && git commit -m "Fábrica inicial"
gh auth login
gh repo create mi-proyecto --private --source . --push
scripts/configurar_github.sh
git commit -am "Asignar aprobador" && git push
```

Si GitHub rechaza el último push porque `main` ya está protegida, súbelo con un pull request.

**3. Crea la identidad del agente**

En GitHub: *Settings → Developer settings → GitHub Apps → New GitHub App*.

- Desactiva el webhook.
- Permisos de repositorio: *Contents*, *Issues* y *Pull requests*, en lectura y escritura. Ninguno más.
- Genera una clave privada e instala la app solo en este repositorio.

```bash
gh variable set APP_CLIENT_ID --body "<Client ID de la app>"
gh secret set APP_PRIVATE_KEY < clave.pem
gh secret set ANTHROPIC_API_KEY
```

Usa una clave de API exclusiva para esto, con un límite de gasto en la consola de Claude. Después borra `clave.pem`.

**4. Enciéndela**

```bash
gh variable set FABRICA_ACTIVA --body true
```

Con `false` se apaga: no empiezan tareas nuevas. Lo que ya esté corriendo se cancela en la pestaña *Actions*.

## Límites

| Límite | Valor | Dónde se cambia |
|---|---|---|
| Gasto estimado por plan | US$ 1 | `1-planificar.yml` |
| Gasto estimado por construcción | US$ 4 + US$ 2 del reintento | `2-construir.yml` |
| Gasto estimado por revisión | US$ 1 | `3-revisar.yml` |
| Tamaño del cambio | 400 líneas | `scripts/verificar_cambios.py` |
| Modelo | `claude-sonnet-5-6` | Variable `CLAUDE_MODEL` |

El tope por ejecución es una estimación y puede pasarse un poco; el límite firme es el de la consola.

El agente tampoco puede cambiar la fábrica, sus reglas, la configuración ni las dependencias.

## Medir

```bash
python3 scripts/metricas.py tu-usuario/mi-proyecto
```

Muestra cambios aceptados, rechazados, corregidos y el costo por cambio aceptado, con los intentos fallidos incluidos. El tiempo que dedicas a revisar anótalo aparte.

## Lo que debes saber

- **Tú puedes saltarte la protección en un pull request.** Es necesario porque GitHub no te deja aprobar los tuyos. En un equipo, quita `bypass_actors` de `scripts/configurar_github.sh`.
- **El trabajo que ejecuta al agente tiene la clave de API.** No tiene permisos de escritura ni credenciales de producción, pero sí salida a internet. Por eso importan el límite de gasto y no usar datos reales.
- **El despliegue está sin completar.** «4 · Desplegar» falla a propósito hasta que pongas los comandos de tu nube.
- **No hay inicio de sesión ni base de datos.** Hacen falta antes de usar datos reales o publicar la app.
