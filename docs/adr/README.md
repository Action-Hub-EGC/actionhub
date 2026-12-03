# Registro de decisiones de arquitectura (ADR)

Cada ADR explica **por qué** el proyecto tomó una decisión, qué alternativas se
consideraron y qué consecuencias tiene. No sustituye a la documentación de uso:
la completa.

| ID | Decisión | Estado | Fecha |
| --- | --- | --- | --- |
| [ADR-001](ADR-001-fork-uvlhub.md) | Fork de UVLHub y sustitución de la capa de dominio | Aceptada | 6/11/2026 |
| [ADR-002](ADR-002-manifiesto-fuente-verdad.md) | Manifiesto como fuente de verdad de metadatos | Aceptada | 6/11/2026 |
| [ADR-003](ADR-003-validacion-cuatro-capas.md) | Validación en cuatro capas desacopladas | Aceptada; L3 fuera de M3 | 6/11/2026 |
| [ADR-004](ADR-004-actionlint-contenedor.md) | `actionlint` en contenedor con versión fijada | Aceptada; implementación pospuesta | 6/11/2026 |
| [ADR-005](ADR-005-fakenodo-servicio-independiente.md) | fakenodo como servicio independiente | Aceptada | 6/11/2026 |
| [ADR-006](ADR-006-base-dataset-version.md) | `BaseDataset` con herencia de tabla única y `DatasetVersion` | Aceptada | 20/11/2026 |
| [ADR-007](ADR-007-versionado-concept-doi.md) | Versionado mayor con DOI por versión y Concept DOI | Aceptada | 20/11/2026 |
| [ADR-008](ADR-008-registro-features.md) | Registro declarativo de features, bloques y filtros | Aceptada | 24/11/2026 |
| [ADR-009](ADR-009-ghcr.md) | GHCR en lugar de Docker Hub | Aceptada | 30/11/2026 |
| [ADR-010](ADR-010-cobertura-90.md) | Cobertura mínima del 90 % sobre producción | Aceptada | 30/11/2026 |

## Cómo añadir un ADR

1. Copia la estructura de uno existente: contexto, decisión, alternativas,
   consecuencias y evidencia.
2. Numera de forma consecutiva y usa un nombre descriptivo.
3. Añádelo a la tabla anterior.
4. Si reemplaza a otro, marca el anterior como **Reemplazada por ADR-XXX**.
5. Enlaza la issue y el commit que lo justifican.

Las decisiones de organización (roles, reuniones, régimen interno) no van aquí:
se registran en el [diario del equipo](../diario/) y en el
[acta fundacional](../acta-fundacional/).
