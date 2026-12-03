# ADR-004 · `actionlint` en contenedor con versión fijada

- **Estado:** Aceptada; implementación pospuesta porque L3 queda fuera de M3.
- **Fecha:** 6 de noviembre de 2026.
- **Decisores:** equipo ActionHub (Grupo 1).
- **Issues relacionados:** #2, #15, #18.

## Contexto

`actionlint` es el analizador estático de referencia para workflows de GitHub
Actions. Instalarlo en el host o descargar la última versión en cada ejecución
habría hecho que el resultado dependiera de la máquina y del día.

## Decisión

Si se implementa L3, `actionlint` se ejecutará:

- dentro de un contenedor;
- con una versión fijada explícitamente;
- sin acceso a red durante la validación;
- como capa **no bloqueante** en M3, porque el alcance acordado en #2 solo
  incluye L1 y L2 como bloqueantes.

La columna `WorkflowDataset.actionlint_version` existe para guardar la versión
usada cuando L3 se active.

## Alternativas consideradas

1. **Instalar `actionlint` con `go install` en CI.** Depende de la versión de Go
   y de la red.
2. **Descargar el binario latest.** No es determinista y rompe la reproducibilidad.
3. **No dejar rastro de la versión.** Imposible saber con qué analizador se
   validó un workflow antiguo.

## Consecuencias

**Positivas**

- La validación es reproducible y aislada.
- No contamina la imagen de producción.
- La columna de versión permite auditoría futura.

**Negativas / riesgos**

- L3 no está activa; la columna queda a `NULL`.
- Hay que mantener una imagen y actualizarla con criterio.
- El equipo debe documentar que la ausencia de L3 es una limitación consciente.

## Evidencia

- `docs/acta-fundacional/acta-fundacional-publica.md` (tabla de alcance).
- `docs/diario/ACTA-2026-10.md` (decisión de dejar L3 fuera).
- `app/features/workflow/models.py` (`actionlint_version`).
- `docs/dominio/dataset-types.md`.
