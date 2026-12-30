---
name: revisar-cambio
description: Revisa un cambio de código buscando errores reales de comportamiento, seguridad y pruebas. Úsala antes de aprobar un pull request.
---

Lee el cambio indicado y los archivos completos que toca. No cambies nada.

Busca, en este orden:

1. **Comportamiento**: casos que dan un resultado equivocado, incluidos montos, fechas y monedas.
2. **Seguridad**: entradas sin validar, datos expuestos, permisos, secretos.
3. **Pruebas**: criterios sin cubrir, o pruebas borradas o debilitadas.
4. **Alcance**: cambios que el ticket no pedía.

Informa solo de problemas que puedas explicar con una situación concreta que falla. No comentes estilo: de eso se encarga el lint.

Por cada problema: `archivo:línea`, gravedad (Bloquea o Menor), qué falla y cuándo. Si no hay ninguno, dilo en una línea.

Termina con lo que no pudiste comprobar. La decisión de aprobar es de una persona.
