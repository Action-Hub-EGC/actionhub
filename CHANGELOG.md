# Changelog

Todas las releases de ActionHub. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado
`MAJOR.MINOR.PATCH-hito`.

## [0.4.1-m4] — 2026-12-05 · Fix de versionado sobre seeds

### Corregido

- `BuildError` en el editor de nueva versión cuando el Concept DOI aún no está
  asignado.
- La publicación de una nueva versión sobre un dataset o workflow sembrado
  registra automáticamente en fakenodo la deposition que falta, conserva el DOI
  de la versión 1 y asigna el Concept DOI compartido.
- Tests de regresión en `test_new_version.py`.

## [0.4.0-m4] — 2026-12-04 · Cierre

### Añadido

- Arquitectura, API, ADRs 001–010 y catálogo completo del Kanban.
- Guía de estudio desde cero, guion de vídeo de 10 minutos, runbook de cambio en
  vivo, banco de preguntas y checklist oficial.
- Portada de ActionHub con publicaciones UVL y workflow, estadísticas y CTA.
- Cita del dataset basada en sus autores y DOI.
- Logo, favicon y metadatos propios de ActionHub.
- `CHANGELOG.md` y `SECURITY.md`.
- 720 tests y 93,48 % de cobertura; el CI y Security quedan verdes.

### Cambiado

- La API de datasets consulta `BaseDataset`, por lo que sirve UVL y workflow.
- Todos los workflows de GitHub Actions fijan las acciones por SHA.
- Los datos de Zenodo usan la etiqueta `actionhub` en lugar de `uvlhub`.
- Los tests de portada y E2E se adaptan a la nueva UI.

### Corregido

- La portada ya no muestra la publicación de UVLHub ni enlaces al repositorio
  original.
- La ficha ya no muestra la cita de UVLHub; muestra la cita del dataset.
- El pie y la marca ya no dicen UVLHub.

## [0.3.0-m3] — 2026-12-01 · Calidad

### Añadido

- Flujo web de nueva versión para el propietario (#39).
- Historial de versiones, aviso de versión antigua y descarga exacta.
- Búsqueda por facetas, badge SVG, métricas y contador.
- Seguridad L4 con nota A–F.
- CD staging con `/health` y smoke test.
- Imagen de producción en GHCR.
- 715 tests y 93,40 % de cobertura; suelo del 90 %.

### Cambiado

- Docker Hub se sustituye por GHCR.
- La cobertura se limita a código de producción.
- `main` se actualiza a `trunk` con merge `--ff-only`.

## [0.2.1-m2] — 2026-11-23 · M2 cerrado

### Añadido

- `WorkflowDataset`, `WorkflowVersion` y paquete ZIP.
- Validación L1/L2 y extracción de metadatos.
- fakenodo con depositions, archivos, publicación y nueva versión.
- `DatasetVersion` y Concept DOI.
- Filtros de autor, fecha y etiquetas.

## [0.2.0-m2] — 2026-11-23 · M2

### Añadido

- Dominio workflow y fakenodo.
- Versionado mayor y archivos por versión.
- Primeros filtros del explorador.

## [0.1.0] — 2026-11-09 · M1

### Añadido

- Fork de UVLHub y estructura de ActionHub.
- Repositorio, CI, Docker Compose y plantillas.
- Auditorías de UVL, Zenodo y métricas.
