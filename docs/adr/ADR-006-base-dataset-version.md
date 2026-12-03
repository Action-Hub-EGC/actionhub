# ADR-006 · `BaseDataset` con herencia de tabla única y `DatasetVersion`

- **Estado:** Aceptada.
- **Fecha:** 20 de noviembre de 2026.
- **Decisores:** José Fernando Gutiérrez, Rafael de la Rosa, equipo ActionHub.
- **Issues relacionados:** #11, #12, #36, #37.

## Contexto

ActionHub necesitaba dos tipos de dataset (UVL y workflow) que compartieran
catálogo, autores, DOI, métricas, explorador y contadores. A la vez, cada
publicación debía conservar sus propios archivos y su propio DOI.

Las opciones eran:

1. una tabla por tipo;
2. una tabla común con un campo JSON para lo específico;
3. una tabla común con herencia y tablas auxiliares para el contenido.

## Decisión

Se usa **herencia de tabla única**:

- `BaseDataset` es la tabla `data_set`.
- `type` es el discriminador (`uvl` o `workflow`).
- `UVLDataset` y `WorkflowDataset` son subclases SQLAlchemy.
- `DatasetVersion` es común y guarda `number`, `doi`, `deposition_id`,
  `change_note` y `published_at`.
- El contenido específico cuelga de la versión:
  - UVL: `FeatureModel` → `Hubfile`.
  - Workflow: `WorkflowVersion` → `Hubfile`.

La tabla histórica `data_set` no se renombra para no romper migraciones ni
código heredado.

## Alternativas consideradas

1. **Una tabla por tipo.** Duplica catálogo, autores y métricas; el explorador
   necesitaría UNION y el contador común se rompería.
2. **JSON para todo.** Rápido al principio, pero sin integridad referencial,
   índices ni consultas por tipo.
3. **Tabla de versiones separada por tipo.** Duplica la lógica de DOI y de
   historial; el `Concept DOI` se vuelve difícil de mantener.

## Consecuencias

**Positivas**

- Un solo catálogo y un solo contador para todos los tipos.
- El explorador consulta `BaseDataset` y hace outer joins.
- Añadir un tipo nuevo es extender el discriminador y registrar su bloque.
- Las versiones son comunes: el historial y el DOI funcionan igual.

**Negativas / riesgos**

- La tabla `data_set` tiene columnas de dos dominios.
- Hay que tener cuidado con `polymorphic_on` y con las filas antiguas.
- Las migraciones deben convivir con datos heredados.

## Evidencia

- `app/features/dataset/models.py`.
- `app/features/workflow/models.py`.
- Migraciones `002`, `003` y `006`.
- `docs/dominio/versioning-design.md`.
- `docs/dominio/dataset-types.md`.
- `app/features/dataset/tests/test_dataset_versions.py`.
