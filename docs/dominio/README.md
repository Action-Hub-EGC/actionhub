# Dominio

Documentación del dominio de ActionHub. Actualizada al cierre de **M4 · Cierre**
(4 de diciembre de 2026).

- Modelo común `BaseDataset` y tipos `UVLDataset` y `WorkflowDataset`.
- [Tipos de dataset, bloques de la página común y cómo añadir un tipo](dataset-types.md).
- Versionado mayor: `DatasetVersion`, Concept DOI y migración `006`.
- Validación: L1 sintáctica y L2 de esquema, L4 de seguridad (no bloqueante). L3
  queda fuera de alcance (#2).
- Manifiesto `actionhub.yaml` y formato de paquete de workflow.
- Catálogo de reglas y cálculo de la calificación A–F.
- Métricas de dominio, contadores por dataset y facetas de exploración.
- [Auditoría del código UVL y separación común / específico](uvl-audit.md).
- [Auditoría de registros y métricas de perfil](metrics-audit.md).
- [Formato de paquete de workflow](workflow-package.md).
- [Diseño e implementación del versionado de datasets](versioning-design.md).
- [Análisis del explorador](analisis_explorer.md).

La arquitectura completa está en [`../arquitectura.md`](../arquitectura.md) y la
API en [`../api.md`](../api.md).
