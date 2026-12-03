# ADR-001 · Fork de UVLHub y sustitución de la capa de dominio

- **Estado:** Aceptada.
- **Fecha:** 6 de noviembre de 2026.
- **Decisores:** equipo ActionHub (Grupo 1).
- **Issues relacionados:** #2, #10, #11, #72.

## Contexto

El proyecto de EGC parte de UVLHub, una aplicación Flask que publica modelos de
características UVL. El equipo debe convertirla en un registro de workflows de
GitHub Actions sin perder las partes que ya funcionan: autenticación, catálogo,
metadatos, DOI, Zenodo, explorador, métricas, perfiles y despliegue.

Reescribir la aplicación desde cero habría permitido un diseño más limpio, pero
también habría tirado meses de infraestructura probada y habría hecho mucho más
difícil llegar a los hitos M1–M3.

## Decisión

Se mantiene el fork de UVLHub como base y se sustituye **solo la capa de
dominio**:

- `BaseDataset` conserva la identidad común del catálogo.
- `UVLDataset` mantiene el comportamiento heredado.
- `WorkflowDataset` añade el dominio nuevo.
- `DatasetVersion` es común a ambos tipos.
- La tabla física sigue siendo `data_set`; el discriminador `type` decide la
  clase que construye SQLAlchemy.
- Las features comunes (`auth`, `dataset`, `explore`, `metrics`, `profile`,
  `zenodo`, `hubfile`) se reutilizan.

## Alternativas consideradas

1. **Aplicación nueva desde cero.** Más libertad, pero demasiado riesgo para el
   calendario y pérdida de funcionalidad ya validada.
2. **Fork con dos aplicaciones separadas.** Duplicaba autenticación, catálogo y
   despliegue; imposible de mantener con seis personas y tres meses.
3. **Fork con un campo JSON para todo el dominio workflow.** Habría evitado
   migraciones, pero habría hecho imposibles las consultas, los índices y las
   validaciones relacionales.

## Consecuencias

**Positivas**

- Se conserva la plataforma y se entrega antes.
- UVL sigue funcionando: hay pruebas de no regresión.
- El catálogo, las métricas y el explorador sirven a los dos tipos.

**Negativas / riesgos**

- La tabla `data_set` mezcla columnas de dos dominios.
- Hay que mantener compatibilidad con código heredado de UVL.
- El equipo debe entender una base de código que no escribió.

## Evidencia

- `app/features/dataset/models.py` (`BaseDataset`, `UVLDataset`, `DatasetVersion`).
- `app/features/workflow/models.py` (`WorkflowDataset`, `WorkflowVersion`).
- `docs/dominio/uvl-audit.md`.
- `docs/dominio/dataset-types.md`.
- Migraciones `002` y `003`.
