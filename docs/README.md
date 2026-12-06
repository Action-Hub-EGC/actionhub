# Documentación de ActionHub

Índice único de la documentación del equipo. Si buscas un documento y no está
aquí, es que falta: añádelo.

## 1. Empieza aquí

| Documento | Para qué |
| --- | --- |
| [README del repositorio](../README.md) | Estado, arranque rápido, release y enlaces |
| [Arquitectura](arquitectura.md) | Cómo está construido y por qué |
| [API](api.md) | Endpoints JSON y ejemplos |
| [Guía de estudio](defensa/guia-estudio-actionhub.md) | Explicación desde cero, con código y defensa |
| [Kanban](kanban/README.md) | Cómo se trabaja y cómo se lee el tablero |

## 2. Producto y dominio

| Documento | Contenido |
| --- | --- |
| [Tipos de dataset](dominio/dataset-types.md) | `BaseDataset`, UVL, workflow y bloques |
| [Paquete de workflow](dominio/workflow-package.md) | ZIP, manifiesto, L1/L2/L4 y descarga |
| [Versionado](dominio/versioning-design.md) | `DatasetVersion`, Concept DOI y nueva versión |
| [Explorador](dominio/analisis_explorer.md) | Búsqueda, filtros y parámetros de URL |
| [Métricas](dominio/metrics-audit.md) | Contadores, atribución y panel |
| [Auditoría UVL](dominio/uvl-audit.md) | Separación común/específico |
| [Auditoría Zenodo](zenodo-api-audit.md) | Llamadas, estados y decisión de fakenodo |

## 3. Decisiones

| Documento | Contenido |
| --- | --- |
| [ADRs](adr/README.md) | 10 decisiones con contexto, alternativas y consecuencias |
| [Acta fundacional](acta-fundacional/README.md) | Constitución, roles y alcance |
| [Diario del equipo](diario/README.md) | 12 actas de sesiones y decisiones, con índice y cronología |

## 4. Operación

| Documento | Contenido |
| --- | --- |
| [Staging](deployment/staging.md) | Render, filess.io, `/health`, smoke y problemas |
| [Registro de imagen](deployment/registry.md) | GHCR, tags, visibilidad y login |
| [fakenodo](../fakenodo/README.md) | API simulada de Zenodo |
| [Contribución](../CONTRIBUTING.md) | Ramas, commits, revisión y DoR/DoD |

## 5. Calidad y seguridad

| Documento | Contenido |
| --- | --- |
| [Seguridad](seguridad.md) | bandit, pip-audit, Trivy, CodeQL y excepciones |
| [Kanban](kanban/catalogo.md) | Catálogo de las 80 issues |
| [Checklist oficial](defensa/checklist-entrega-oficial.md) | Entrega, vídeo, congelación y defensa |

## 6. Defensa

| Documento | Contenido |
| --- | --- |
| [Índice de defensa](defensa/README.md) | Todo el material de M5 |
| [Guía de estudio](defensa/guia-estudio-actionhub.md) | Estudio desde cero |
| [Guion de demo](defensa/guion-demo.md) | 5 minutos |
| [Guion de vídeo](defensa/guion-video-10min.md) | 10 minutos con los seis, pantalla + voz |
| [Kit de grabación](defensa/kit-grabacion.md) | Clips, OBS, montaje y checklist |
| [Cambio en vivo](defensa/cambio-en-vivo.md) | Runbook de 10 minutos |
| [Banco de preguntas](defensa/banco-preguntas.md) | 65 preguntas y respuestas |
| [Checklist oficial](defensa/checklist-entrega-oficial.md) | Fechas, formulario y hoja |
| [Checklist interno](defensa/checklist-m4-m5.md) | M4/M5 |
| [Presentación](defensa/Defensa_ActionHub_M3.pptx) | PPTX editable y PDF |

## 7. Convenciones

- **Idioma:** español en la documentación; nombres de código y comandos en su
  forma original.
- **Formato:** Markdown UTF-8, rutas relativas y enlaces comprobables.
- **Evidencia:** cada afirmación importante enlaza a un archivo, commit, run o
  release.
- **Actualización:** un cambio de comportamiento actualiza el documento en el
  mismo commit.
- **Defensa:** si un documento no se entiende sin contexto, se añade contexto; no
  se asume conocimiento.

## 8. Estado

| Documento | Estado |
| --- | --- |
| README | Actualizado a M4 |
| Arquitectura | Actualizado |
| API | Actualizado |
| ADRs | 10/10 |
| Kanban | Catálogo completo |
| Guía de estudio | Completa |
| Defensa | Guiones y checklist |
| Acta M3 | Cerrada |
| Acta M4 | Cerrada en `ACTA-2026-12` |

La documentación se revisa antes de cada release. La release de cierre es
[`v0.4.1-m4`](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4).
