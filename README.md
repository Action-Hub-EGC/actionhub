# ActionHub

[![CI pipeline](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_pipeline.yml/badge.svg)](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_pipeline.yml)
[![Security](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_security.yml/badge.svg)](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_security.yml)
[![Release](https://img.shields.io/github/v/release/Action-Hub-EGC/actionhub)](https://github.com/Action-Hub-EGC/actionhub/releases)
[![License](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)

ActionHub es un registro abierto de workflows de GitHub Actions. Cada workflow se
publica como un paquete versionado, se valida automáticamente y recibe una
calificación de seguridad de A a F antes de descargarlo. Cada versión conserva
sus archivos y su DOI; el Concept DOI enlaza siempre a la última publicada.

Proyecto de **Evolución y Gestión de la Configuración (EGC) 2026/2027**, Grupo 1,
Universidad de Sevilla. Es un fork de [UVLHub](https://github.com/EGCETSII/uvlhub)
adaptado a un dominio distinto: en lugar de modelos de características UVL,
gestiona workflows de GitHub Actions, sin dejar de soportar UVL.

## Estado

**M4 · Cierre** cerrado y publicado en [`v0.4.0-m4`](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.0-m4)
el 4 de diciembre de 2026. M3 quedó cerrado en
[`v0.3.0-m3`](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.3.0-m3).

- 716 tests y 93,43 % de cobertura; suelo del 90 %.
- 0 issues abiertas de M3.
- Staging: <https://actionhub-staging.onrender.com> (`/health` verificado y smoke correcto).
- Imagen: `ghcr.io/action-hub-egc/actionhub:v0.4.0-m4` y `:latest`.
- Entrega oficial: **11/12/2026, 15:00**.
- Defensa: **16/12/2026, 12:50, aula A4.33, tutor DRO**.

## Enlaces

### Producto y documentación

- [Arquitectura](docs/arquitectura.md)
- [API](docs/api.md)
- [Documentación completa](docs/README.md)
- [Tipos de dataset](docs/dominio/dataset-types.md)
- [Paquete de workflow](docs/dominio/workflow-package.md)
- [Versionado y Concept DOI](docs/dominio/versioning-design.md)
- [Seguridad](docs/seguridad.md)
- [ADRs](docs/adr/README.md)
- [Kanban](docs/kanban/README.md) · [catálogo de issues](docs/kanban/catalogo.md)

### Entrega y defensa

- [Checklist oficial](docs/defensa/checklist-entrega-oficial.md)
- [Guía de estudio desde cero](docs/defensa/guia-estudio-actionhub.md)
- [Guion de vídeo de 10 minutos](docs/defensa/guion-video-10min.md)
- [Guion de demo de 5 minutos](docs/defensa/guion-demo.md)
- [Cambio en vivo](docs/defensa/cambio-en-vivo.md)
- [Banco de preguntas](docs/defensa/banco-preguntas.md)
- [Presentación de defensa](docs/defensa/Defensa_ActionHub_M3.pptx)
- [Release de cierre M4](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.0-m4)

### Infraestructura

- [Despliegue a staging](docs/deployment/staging.md)
- [Publicación de la imagen](docs/deployment/registry.md)
- [fakenodo](fakenodo/README.md)
- [Tablero del proyecto](https://github.com/orgs/Action-Hub-EGC/projects/1)
- [Issues](https://github.com/Action-Hub-EGC/actionhub/issues)

## Arranque rápido

Requisitos: Docker Desktop con Docker Compose.

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up --build
```

En Windows (PowerShell):

```powershell
Copy-Item .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up --build
```

Abre [http://localhost](http://localhost). La primera vez, el entrypoint aplica
las migraciones y siembra la base de datos; puede tardar varios minutos.

Para arrancar sin reconstruir:

```bash
docker compose -f docker/docker-compose.dev.yml up
```

## Comandos útiles

```bash
# Logs
docker compose -f docker/docker-compose.dev.yml logs -f web

# Parar
docker compose -f docker/docker-compose.dev.yml down

# Reset completo
docker compose -f docker/docker-compose.dev.yml down -v

# Tests rápidos
docker compose -f docker/docker-compose.dev.yml exec web \
  pytest app/features/ --ignore-glob='*selenium*'

# Estilo
docker compose -f docker/docker-compose.dev.yml exec web ruff check app rosemary fakenodo
docker compose -f docker/docker-compose.dev.yml exec web black --check app rosemary fakenodo

# Migraciones y datos de ejemplo
docker compose -f docker/docker-compose.dev.yml exec web flask db upgrade
docker compose -f docker/docker-compose.dev.yml exec web rosemary db:seed -y
```

`rosemary db:seed` crea dos usuarios (`user1@example.com` y
`user2@example.com`, contraseña `1234`), cuatro datasets UVL y seis workflows de
ejemplo con notas de seguridad de la A a la F. Ver
[datos de ejemplo](docs/dominio/workflow-package.md#datos-de-ejemplo).

## Staging

Entorno desplegado desde `trunk` en Render:
<https://actionhub-staging.onrender.com> (fakenodo:
<https://actionhub-fakenodo-staging.onrender.com>).

Cada push a `trunk` con el CI en verde se despliega y pasa un smoke test
([`CD_staging.yml`](.github/workflows/CD_staging.yml)). La guía de
[despliegue a staging](docs/deployment/staging.md) explica cómo montarlo, qué
variables hacen falta y cómo lanzar el smoke a mano.

## Estructura

```text
app/            aplicación Flask
fakenodo/       servicio que simula la API de Zenodo en desarrollo
rosemary/       CLI de generación de features
docker/         compose, imágenes y entrypoints
migrations/     migraciones de Alembic
scripts/        espera de base de datos, smoke test y utilidades
tests/          pruebas transversales
docs/           documentación del equipo
.github/        CI, CD y plantillas de issues
```

## Ramas

Se usa **EGCFlow**:

- `main`: releases. Solo recibe merges desde `trunk` mediante tag.
- `trunk`: integración. Aquí se fusionan las ramas de tarea.
- `feature/<issue>-<slug>`: una tarea, vida máxima de tres días.
- `hotfix/<slug>`: corrección urgente sobre `main`.

No se crean ramas por persona. Las ramas se actualizan a diario sobre `trunk` y
se eliminan al fusionarse. **No se usan pull requests**: la revisión se registra
en la issue y la integración es directa tras el CI verde. Los detalles están en
[CONTRIBUTING.md](CONTRIBUTING.md).

## Work items

| WI | Issue | Dificultad |
| --- | --- | --- |
| newdataset | [#178](https://github.com/EGCETSII/uvlhub/issues/178) | Común |
| fakenodo | [#177](https://github.com/EGCETSII/uvlhub/issues/177) | Común |
| Versionado mayor | [#196](https://github.com/EGCETSII/uvlhub/issues/196) | Alta |
| Historial de versiones | [#197](https://github.com/EGCETSII/uvlhub/issues/197) | Alta |
| Búsqueda avanzada | [#194](https://github.com/EGCETSII/uvlhub/issues/194) | Media |
| Badge embebible | [#213](https://github.com/EGCETSII/uvlhub/issues/213) | Media |
| Panel de métricas | [#192](https://github.com/EGCETSII/uvlhub/issues/192) | Baja |
| Contador de descargas | [#214](https://github.com/EGCETSII/uvlhub/issues/214) | Baja |

## Equipo

| Persona | Rol |
| --- | --- |
| Marcos Á. Ayala Blanco | Jefe de Proyecto |
| Rafael de la Rosa Regaña | DevOps |
| Jaime García-Castillejo Carmona | Desarrollador |
| José Fernando Gutiérrez Montero | Desarrollador |
| Francisco Casasola Calzadilla | DevOps |
| Alejandro Ramos Rivera | Desarrollador |

## Licencia

El código hereda la licencia del proyecto original UVLHub. La documentación
propia del equipo se publica bajo
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
