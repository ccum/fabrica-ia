---
name: construir-con-pruebas
description: Implementa un plan ya aprobado, empezando por las pruebas. Úsala para construir o corregir un cambio.
---

1. Lee `.tarea/ticket.md` y `.tarea/plan.md`. Si existe `.tarea/comentarios.md`, es una corrección: atiende esos comentarios sin rehacer lo demás. Si existe `.tarea/fallo.txt`, el intento anterior falló: empieza por ahí.
2. Escribe primero la prueba que demuestra cada criterio de aceptación.
3. Implementa lo mínimo para que pase.
4. Ejecuta `make check` y corrige hasta que pase.
5. No hagas commit ni push: de eso se encarga el flujo.

Si el plan no se puede cumplir tal como está, no improvises: detente y explica por qué.

Tu mensaje final será la descripción del pull request. Inclúyelo así, en menos de 25 líneas:

- **Qué cambió**
- **Cómo se comprueba**: qué prueba cubre cada criterio.
- **Dónde mirar con más cuidado**
- **Dudas o diferencias con el plan**, si las hay.
