# Catálogo del Kanban

Índice completo de las 80 issues reales del proyecto. Cada fila enlaza a la ficha de GitHub, que contiene la descripción, los criterios de aceptación, las dependencias y la evidencia. Los 28 pull requests históricos del tablero no se incluyen aquí: se documentan en el [README del Kanban](README.md).

**Leyenda:** ✅ Done · 🔄 In progress · `—` sin área.

## Qué construyó cada work item

| Work item | Resultado de producto | Evidencia principal |
| --- | --- | --- |
| **WI-newdataset** (#178) | ActionHub deja de ser solo UVL: `BaseDataset`, `WorkflowDataset`, paquete ZIP, L1/L2/L4, ficha extensible, seeders y pruebas de no regresión. | `app/features/workflow/`, `docs/dominio/workflow-package.md` |
| **WI-fakenodo** (#177) | Servicio HTTP que simula Zenodo: depositions, archivos, publicación, DOI y nueva versión. | `fakenodo/`, `app/features/zenodo/` |
| **WI-196** | Versionado mayor real: `DatasetVersion`, archivos por versión, UI para añadir/reemplazar/quitar, publicación con DOI nuevo y Concept DOI estable. | `app/features/dataset/versioning.py`, `docs/dominio/versioning-design.md` |
| **WI-197** | Historial de versiones, aviso de versión antigua, descarga exacta y distinción Concept DOI / DOI de versión. | `app/features/dataset/templates/dataset/`, `docs/dominio/versioning-design.md` |
| **WI-194** | Explorador con búsqueda, autor, fechas, etiquetas, tipo, nota, trigger, runner y acción; URL compartible. | `app/features/explore/`, `docs/dominio/analisis_explorer.md` |
| **WI-213** | Badge SVG dinámico, nota de seguridad, caché corta y caja para copiar Markdown/HTML. | `app/features/dataset/badge.py`, `docs/dominio/` |
| **WI-192** | Panel de métricas personales: catálogo, actividad, evolución mensual y gráfico. | `app/features/metrics/`, `docs/dominio/metrics-audit.md` |
| **WI-214** | Contador único de descargas y visitas, visible en ficha, explorador, API y stats. | `app/features/metrics/`, `app/features/dataset/api.py` |
| **Enablers E-00…E-06** | Repo, CI, staging, seguridad, documentación, demo y QA cruzada. | `.github/workflows/`, `docs/defensa/`, `docs/seguridad.md` |
| **QA #91 y #111** | Revisión diferida de PRs históricos y corrección de los hallazgos externos de M3. | `docs/diario/ACTA-2026-11.md`, `docs/diario/ACTA-2026-12.md` |

## Sin hito

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [1](https://github.com/Action-Hub-EGC/actionhub/issues/1) | WI-newdataset - Evolving uvlhub into a "Actionhub" | ✅ | `—` | Issue madre: alcance, WIs y criterios del proyecto. |
| [111](https://github.com/Action-Hub-EGC/actionhub/issues/111) | [QA] Corregir hallazgos de la revisión externa de M3 | ✅ | `—` | Corrección de los hallazgos de la revisión externa de M3. |

## M1 · Dominio

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [10](https://github.com/Action-Hub-EGC/actionhub/issues/10) | [WI-newdataset] Audit UVL-specific code and split common vs type-specific | ✅ | `model` | Auditoría del código UVL y separación común/específico. |
| [24](https://github.com/Action-Hub-EGC/actionhub/issues/24) | [WI-fakenodo] Audit Zenodo calls and record the design decision | ✅ | `fakenodo` | Auditoría de llamadas a Zenodo y decisión de diseño. |
| [72](https://github.com/Action-Hub-EGC/actionhub/issues/72) | [E-00] Repo setup: README, .env, docker compose, plantillas y protección de ramas | ✅ | `setup` | Repo setup: README, .env, compose, plantillas y protección. |
| [73](https://github.com/Action-Hub-EGC/actionhub/issues/73) | [E-01] CI pipeline: lint, tests, cobertura y Docker | ✅ | `ci` | CI pipeline: lint, tests, cobertura, fakenodo y Docker. |

## M2 · Producto

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [3](https://github.com/Action-Hub-EGC/actionhub/issues/3) | [WI-fakenodo] Create fakenodo, a test service that simulates the Zenodo API | ✅ | `—` | fakenodo completo: API, estados, DOI y nueva versión. |
| [11](https://github.com/Action-Hub-EGC/actionhub/issues/11) | [WI-newdataset] Extract BaseDataset and refactor UVLDataset (no regression) | ✅ | `model` | Extracción de BaseDataset y UVLDataset sin regresión. |
| [12](https://github.com/Action-Hub-EGC/actionhub/issues/12) | [WI-newdataset] Create WorkflowDataset model and migration | ✅ | `model` | WorkflowDataset y WorkflowVersion con migración. |
| [13](https://github.com/Action-Hub-EGC/actionhub/issues/13) | [WI-newdataset] Scaffold the workflow feature | ✅ | `ui` | Scaffold de la feature workflow. |
| [14](https://github.com/Action-Hub-EGC/actionhub/issues/14) | [WI-newdataset] Define the package format and the upload flow | ✅ | `ui` | Formato de paquete ZIP y flujo de subida. |
| [15](https://github.com/Action-Hub-EGC/actionhub/issues/15) | [WI-newdataset] L1 syntactic validation | ✅ | `validation` | Validación L1 de sintaxis YAML. |
| [16](https://github.com/Action-Hub-EGC/actionhub/issues/16) | [WI-newdataset] L2 schema validation | ✅ | `validation` | Validación L2 contra el esquema de GitHub Actions. |
| [17](https://github.com/Action-Hub-EGC/actionhub/issues/17) | [WI-newdataset] Extract workflow metadata | ✅ | `validation` | Extracción de metadatos del workflow. |
| [19](https://github.com/Action-Hub-EGC/actionhub/issues/19) | [WI-newdataset] Dataset lifecycle and fakenodo sync | ✅ | `model` | Ciclo de vida del workflow y publicación en fakenodo. |
| [25](https://github.com/Action-Hub-EGC/actionhub/issues/25) | [WI-fakenodo] Service skeleton and container | ✅ | `fakenodo` | Esqueleto y contenedor de fakenodo. |
| [26](https://github.com/Action-Hub-EGC/actionhub/issues/26) | [WI-fakenodo] Deposition store and state model | ✅ | `fakenodo` | Almacén de depositions y máquina de estados. |
| [27](https://github.com/Action-Hub-EGC/actionhub/issues/27) | [WI-fakenodo] Create, get, list and delete depositions | ✅ | `fakenodo` | CRUD de depositions. |
| [28](https://github.com/Action-Hub-EGC/actionhub/issues/28) | [WI-fakenodo] File upload endpoint | ✅ | `fakenodo` | Subida de archivos a depositions. |
| [29](https://github.com/Action-Hub-EGC/actionhub/issues/29) | [WI-fakenodo] Publish endpoint (DOI) | ✅ | `fakenodo` | Publicación y DOI de prueba. |
| [30](https://github.com/Action-Hub-EGC/actionhub/issues/30) | [WI-fakenodo] New version and versioning rules | ✅ | `fakenodo` | Nueva versión y reglas de versionado en fakenodo. |
| [31](https://github.com/Action-Hub-EGC/actionhub/issues/31) | [WI-fakenodo] Switch uvlhub to fakenodo with ZENODO_API_URL | ✅ | `fakenodo` | Cambio a fakenodo mediante ZENODO_API_URL. |
| [32](https://github.com/Action-Hub-EGC/actionhub/issues/32) | [WI-fakenodo] Build Zenodo links from configuration | ✅ | `ui` | Enlaces de Zenodo construidos desde configuración. |
| [33](https://github.com/Action-Hub-EGC/actionhub/issues/33) | [WI-fakenodo] Tests for the versioning rule | ✅ | `testing` | Tests de la regla de versionado. |
| [34](https://github.com/Action-Hub-EGC/actionhub/issues/34) | [WI-fakenodo] CI job and documentation for fakenodo | ✅ | `ci` | Job de CI y documentación de fakenodo. |
| [35](https://github.com/Action-Hub-EGC/actionhub/issues/35) | [WI-196] Audit file storage, Zenodo flow and DOIMapping | ✅ | `model` | Auditoría de almacenamiento, Zenodo y DOIMapping. |
| [36](https://github.com/Action-Hub-EGC/actionhub/issues/36) | [WI-196] Version model and migration (concept DOI) | ✅ | `model` | Modelo de versión y migración con Concept DOI. |
| [37](https://github.com/Action-Hub-EGC/actionhub/issues/37) | [WI-196] Store files per version | ✅ | `model` | Almacenamiento de archivos por versión. |
| [48](https://github.com/Action-Hub-EGC/actionhub/issues/48) | [WI-194] Audit explore filter and design URL parameters | ✅ | `ui` | Auditoría del explorador y diseño de parámetros. |
| [49](https://github.com/Action-Hub-EGC/actionhub/issues/49) | [WI-194] Author filter (name, affiliation or ORCID) | ✅ | `ui` | Filtro por autor, afiliación u ORCID. |
| [50](https://github.com/Action-Hub-EGC/actionhub/issues/50) | [WI-194] Publication date range filter | ✅ | `ui` | Filtro por rango de fechas. |
| [51](https://github.com/Action-Hub-EGC/actionhub/issues/51) | [WI-194] Tag filter usable from the form (multiple tags) | ✅ | `ui` | Filtro múltiple por etiquetas. |
| [56](https://github.com/Action-Hub-EGC/actionhub/issues/56) | [WI-213] Build the dataset URL from configuration (no hard-coded http://) | ✅ | `model` | URL del dataset desde configuración, sin http:// fijo. |
| [61](https://github.com/Action-Hub-EGC/actionhub/issues/61) | [WI-192] Audit existing records and /profile/summary | ✅ | `model` | Auditoría de registros y /profile/summary. |
| [62](https://github.com/Action-Hub-EGC/actionhub/issues/62) | [WI-192] Aggregation queries per user | ✅ | `model` | Consultas de agregación por usuario. |
| [66](https://github.com/Action-Hub-EGC/actionhub/issues/66) | [WI-214] Decide and document: unique vs. every download | ✅ | `docs` | Decisión y documento sobre descargas únicas. |
| [67](https://github.com/Action-Hub-EGC/actionhub/issues/67) | [WI-214] Per-dataset counter service (downloads and views) | ✅ | `model` | Servicio de contadores por dataset. |

## M3 · Calidad

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [2](https://github.com/Action-Hub-EGC/actionhub/issues/2) | [WI-newdataset] Evolve uvlhub into ActionHub (WorkflowDataset) | ✅ | `—` | Dominio ActionHub y tipo WorkflowDataset. |
| [4](https://github.com/Action-Hub-EGC/actionhub/issues/4) | [WI-196] Major versioning (new version of datasets) | ✅ | `—` | Versionado mayor de datasets, de la auditoría a la UI. |
| [5](https://github.com/Action-Hub-EGC/actionhub/issues/5) | [WI-197] Version history and navigation between versions | ✅ | `—` | Historial de versiones y navegación entre versiones. |
| [6](https://github.com/Action-Hub-EGC/actionhub/issues/6) | [WI-194] Advanced search with facets | ✅ | `—` | Buscador avanzado con facetas y URL compartible. |
| [7](https://github.com/Action-Hub-EGC/actionhub/issues/7) | [WI-213] Embeddable badge (for GitHub/websites) | ✅ | `—` | Badge SVG embebible con nota de seguridad. |
| [8](https://github.com/Action-Hub-EGC/actionhub/issues/8) | [WI-192] Personal metrics dashboard | ✅ | `—` | Panel de métricas personales. |
| [9](https://github.com/Action-Hub-EGC/actionhub/issues/9) | [WI-214] Download counter for datasets | ✅ | `—` | Contador de descargas por dataset. |
| [18](https://github.com/Action-Hub-EGC/actionhub/issues/18) | [WI-newdataset] L4 security rules and A-F grade | ✅ | `validation` | Reglas L4 y calificación A–F. |
| [20](https://github.com/Action-Hub-EGC/actionhub/issues/20) | [WI-newdataset] Extensible explorer and dataset page | ✅ | `ui` | Explorador y ficha extensibles por tipo. |
| [21](https://github.com/Action-Hub-EGC/actionhub/issues/21) | [WI-newdataset] Download and seeders for the new type | ✅ | `model` | Descarga y seeders del tipo workflow. |
| [22](https://github.com/Action-Hub-EGC/actionhub/issues/22) | [WI-newdataset] Tests: UVL no-regression and new type | ✅ | `testing` | Pruebas de no regresión UVL y del tipo nuevo. |
| [23](https://github.com/Action-Hub-EGC/actionhub/issues/23) | [WI-newdataset] Documentation and team diary | ✅ | `docs` | Documentación y diario del dominio workflow. |
| [38](https://github.com/Action-Hub-EGC/actionhub/issues/38) | [WI-196] New version service: add, replace or remove files and publish | ✅ | `model` | Servicio de nueva versión: añadir, reemplazar, quitar y publicar. |
| [39](https://github.com/Action-Hub-EGC/actionhub/issues/39) | [WI-196] UI: new version flow (add, replace, remove files) | ✅ | `ui` | UI completa de nueva versión para el propietario. |
| [40](https://github.com/Action-Hub-EGC/actionhub/issues/40) | [WI-196] Keep old DOIs working (DOIMapping) | ✅ | `model` | Compatibilidad de DOI antiguos mediante DOIMapping. |
| [41](https://github.com/Action-Hub-EGC/actionhub/issues/41) | [WI-196] Tests against fakenodo | ✅ | `testing` | Tests contra fakenodo del versionado. |
| [42](https://github.com/Action-Hub-EGC/actionhub/issues/42) | [WI-197] List of versions on the dataset page | ✅ | `ui` | Lista de versiones en la ficha. |
| [43](https://github.com/Action-Hub-EGC/actionhub/issues/43) | [WI-197] Highlight latest version and warn on older ones | ✅ | `ui` | Aviso de versión antigua y resalte de la última. |
| [44](https://github.com/Action-Hub-EGC/actionhub/issues/44) | [WI-197] Open and download previous versions | ✅ | `ui` | Apertura y descarga de versiones anteriores. |
| [45](https://github.com/Action-Hub-EGC/actionhub/issues/45) | [WI-197] Concept DOI vs. specific DOI | ✅ | `ui` | Distinción entre Concept DOI y DOI de versión. |
| [46](https://github.com/Action-Hub-EGC/actionhub/issues/46) | [WI-197] Group minor editions under their major version (optional) | ✅ | `ui` | Agrupación opcional de ediciones menores. |
| [47](https://github.com/Action-Hub-EGC/actionhub/issues/47) | [WI-197] Tests for version list, DOI resolution and old version download | ✅ | `testing` | Tests de historial, resolución de DOI y descarga antigua. |
| [52](https://github.com/Action-Hub-EGC/actionhub/issues/52) | [WI-194] Filters by type-specific properties | ✅ | `ui` | Filtros por propiedades específicas del tipo. |
| [53](https://github.com/Action-Hub-EGC/actionhub/issues/53) | [WI-194] Facet form and shareable URLs | ✅ | `ui` | Formulario de facetas y URL compartible. |
| [54](https://github.com/Action-Hub-EGC/actionhub/issues/54) | [WI-194] Tests for each filter and their combinations | ✅ | `testing` | Tests de filtros y combinaciones. |
| [55](https://github.com/Action-Hub-EGC/actionhub/issues/55) | [WI-213] Dynamic SVG badge route | ✅ | `ui` | Ruta dinámica del badge SVG. |
| [57](https://github.com/Action-Hub-EGC/actionhub/issues/57) | [WI-213] Copy box with Markdown and HTML code | ✅ | `ui` | Caja de copia Markdown/HTML del badge. |
| [58](https://github.com/Action-Hub-EGC/actionhub/issues/58) | [WI-213] Short-lived caching for the badge | ✅ | `ui` | Caché corta del badge. |
| [59](https://github.com/Action-Hub-EGC/actionhub/issues/59) | [WI-213] Show the security grade on the badge for workflow datasets | ✅ | `ui` | Nota de seguridad en el badge de workflows. |
| [60](https://github.com/Action-Hub-EGC/actionhub/issues/60) | [WI-213] Tests: valid SVG and correct values | ✅ | `testing` | Tests de SVG válido y valores correctos. |
| [63](https://github.com/Action-Hub-EGC/actionhub/issues/63) | [WI-192] Evolution over the last months | ✅ | `model` | Evolución mensual de métricas. |
| [64](https://github.com/Action-Hub-EGC/actionhub/issues/64) | [WI-192] Dashboard UI: totals and a simple chart | ✅ | `ui` | UI del panel con totales y gráfico. |
| [65](https://github.com/Action-Hub-EGC/actionhub/issues/65) | [WI-192] Tests with seeded data | ✅ | `testing` | Tests con datos sembrados. |
| [68](https://github.com/Action-Hub-EGC/actionhub/issues/68) | [WI-214] Show the counter on the dataset page and in explore | ✅ | `ui` | Contador visible en ficha y explorador. |
| [69](https://github.com/Action-Hub-EGC/actionhub/issues/69) | [WI-214] Expose the counter in /api/v1/datasets | ✅ | `model` | Contadores en /api/v1/datasets. |
| [70](https://github.com/Action-Hub-EGC/actionhub/issues/70) | [WI-214] Optional: /api/v1/datasets/<id>/stats | ✅ | `model` | Endpoint opcional /api/v1/datasets/<id>/stats. |
| [71](https://github.com/Action-Hub-EGC/actionhub/issues/71) | [WI-214] Tests: the counter increases and appears in the API | ✅ | `testing` | Tests del contador y su presencia en la API. |
| [74](https://github.com/Action-Hub-EGC/actionhub/issues/74) | [E-02] Despliegue a staging y smoke test | ✅ | `ci` | CD staging, /health y smoke test. |
| [75](https://github.com/Action-Hub-EGC/actionhub/issues/75) | [E-03] Seguridad: bandit, pip-audit, Trivy y CodeQL | ✅ | `ci` | Security: bandit, pip-audit, Trivy y CodeQL. |
| [78](https://github.com/Action-Hub-EGC/actionhub/issues/78) | [E-06] Revisión cruzada y refuerzo de QA | ✅ | `testing` | Revisión cruzada y refuerzo de QA. |
| [91](https://github.com/Action-Hub-EGC/actionhub/issues/91) | [QA] Revisión diferida de los PR #81, #83, #84, #85, #86, #88, #89 y #90 | ✅ | `qa` | Revisión diferida de ocho PRs de M1/M2. |

## M4 · Cierre

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [76](https://github.com/Action-Hub-EGC/actionhub/issues/76) | [E-04] Documentación, diario y ADRs | ✅ | `docs` | Documentación, diario, ADRs, API, kanban y release M4. |

## M5 · Defensa

| # | Tarjeta | Estado | Área | Resultado |
| ---: | --- | :---: | --- | --- |
| [77](https://github.com/Action-Hub-EGC/actionhub/issues/77) | [E-05] Demo, vídeo y ensayo de defensa | 🔄 | `docs` | Demo, vídeo de 10 minutos, ensayo y defensa. |

## Cómo se mantiene

- Cada issue se crea con la plantilla de `.github/ISSUE_TEMPLATE/`.

- El estado del tablero se actualiza al mover la tarjeta, no al cerrar la issue.

- La evidencia se pega en la issue antes de pasarla a Done.

- Las issues de un hito no se cierran hasta publicar su release.

- Las tarjetas cerradas no se borran: son trazabilidad para la defensa.

