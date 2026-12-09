# ActionHub

[![CI pipeline](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_pipeline.yml/badge.svg)](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_pipeline.yml)
[![Security](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_security.yml/badge.svg)](https://github.com/Action-Hub-EGC/actionhub/actions/workflows/CI_security.yml)
[![Release](https://img.shields.io/github/v/release/Action-Hub-EGC/actionhub)](https://github.com/Action-Hub-EGC/actionhub/releases)
[![Tests](https://img.shields.io/badge/tests-720%20passed-brightgreen)](#calidad)
[![Coverage](https://img.shields.io/badge/coverage-93.48%25-green)](#calidad)
[![Python](https://img.shields.io/badge/python-3.13-blue)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/docker-compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)

**Registro abierto de workflows de GitHub Actions: paquetes versionados, DOI y calificación de seguridad A–F.**

ActionHub convierte un workflow suelto en una publicación reproducible: lo empaqueta, lo valida, le asigna un DOI y muestra su calidad antes de que alguien lo descargue.

Proyecto de **Evolución y Gestión de la Configuración (EGC) 2026/2027**, Equipo ActionHub, Universidad de Sevilla. Fork de [UVLHub](https://github.com/EGCETSII/uvlhub) adaptado a workflows de GitHub Actions, sin dejar de soportar UVL.

## Demo rápida

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml down -v   # solo si quieres datos limpios
docker compose -f docker/docker-compose.dev.yml up -d --build
```

El entrypoint aplica migraciones y siembra solo si la base está vacía. **No ejecutes `db:seed` después**: duplicarías datos. Abre <http://localhost>. Usuario: `user1@example.com` · contraseña: `1234`.

| Paso | URL | Qué enseña |
| --- | --- | --- |
| 1 | `/` | Portada, estado y últimas publicaciones |
| 2 | `/explore` | Búsqueda y filtros por tipo, nota, autor, tags, trigger y runner |
| 3 | `/doi/10.1234/workflow1/` | Workflow `secure-node-ci`, nota **A** |
| 4 | `/doi/10.1234/workflow6/` | Workflow `pr-preview-deploy`, nota **F** y aviso |
| 5 | `/doi/10.1234/dataset1/` | Versiones, DOI, historial y descarga |
| 6 | `/profile/summary` | Métricas del propietario |
| 7 | `/api/v1/datasets/1/stats` | API de totales y serie mensual |
| 8 | `/health` | Commit desplegado y estado de la base de datos |

**Para grabar el vídeo:** guion y kit en [`docs/defensa/guion-video-10min.md`](docs/defensa/guion-video-10min.md) y [`docs/defensa/kit-grabacion.md`](docs/defensa/kit-grabacion.md).

## Estado

| Elemento | Valor |
| --- | --- |
| Release de cierre | [`v0.4.1-m4`](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4) |
| Release de calidad | [`v0.3.0-m3`](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.3.0-m3) |
| Staging | <https://actionhub-staging.onrender.com> |
| Imagen | `ghcr.io/action-hub-egc/actionhub:v0.4.1-m4` y `:latest` |
| Calidad | **720 tests**, **93,48 %** de cobertura, suelo del 90 % |
| Issues M3 | **0 abiertas** |
| Entrega | **11/12/2026, 15:00** |
| Defensa | **16/12/2026, 12:50**, aula **A4.33**, tutor **DRO** |

## Qué hace

- **Empaqueta.** Un ZIP con `actionhub.yaml`, `workflow.yml`, `README.md` y `LICENSE`.
- **Valida.** L1 sintáctica, L2 de esquema y L4 de seguridad A–F antes de publicar.
- **Versiona.** Cada versión conserva sus archivos y su DOI; el Concept DOI apunta a la última.
- **Descubre.** Explorador con filtros y URL compartible.
- **Comparte.** Badge SVG, cita, métricas y API.
- **Demuestra.** CI, Security, cobertura, staging, smoke test y GHCR.

## Arquitectura en 20 segundos

```mermaid
flowchart LR
    U[Usuario] --> N[nginx / Render]
    N --> F[Flask ActionHub]
    F --> DB[(MariaDB)]
    F --> FS[(uploads/)]
    F --> Z[fakenodo]
    C[GitHub Actions] -->|CI / CD| F
    C -->|release| H[GHCR]
```

Monolito modular Flask con features auto-registradas. `BaseDataset` comparte catálogo, autores, DOI, métricas y versiones entre UVL y workflow. `DatasetVersion` guarda el DOI y los archivos de cada publicación. fakenodo simula Zenodo en desarrollo y CI.

Detalle completo: [`docs/arquitectura.md`](docs/arquitectura.md).

## Work items

| WI | Qué se construyó | Dónde verlo |
| --- | --- | --- |
| **newdataset** | `WorkflowDataset`, paquete ZIP, L1/L2/L4, ficha | `/workflow/upload`, `/doi/10.1234/workflow1/` |
| **fakenodo** | Zenodo simulado con depositions, DOI y versiones | `fakenodo/` |
| **196** | Versionado mayor y nueva versión desde la web | `/doi/10.1234/dataset1/` |
| **197** | Historial, aviso de versión antigua y descarga exacta | Ficha → historial |
| **194** | Explorador con facetas y URL compartible | `/explore` |
| **213** | Badge SVG y caja Markdown/HTML | `/doi/10.1234/workflow1/badge.svg` |
| **192** | Panel de métricas personales | `/profile/summary` |
| **214** | Contador único y API de stats | `/api/v1/datasets/1/stats` |

## Calidad

| Control | Qué comprueba |
| --- | --- |
| `CI pipeline` | Conventional Commits, Ruff, Black, Pytest, cobertura, fakenodo y build |
| `Security` | bandit, pip-audit, Trivy repositorio/imagen y CodeQL |
| `E2E (Selenium)` | Navegador real, semanal/manual |
| `Load (Locust)` | Carga del explorador, semanal/manual |
| `CD staging` | CI del mismo SHA, Render, `/health` y smoke |
| `Publish image` | Gate CI + Security y push a GHCR |

La cobertura se calcula solo sobre `app` y `fakenodo`, omite tests y tiene suelo del **90 %**.

## Documentación

| Documento | Para qué |
| --- | --- |
| [Arquitectura](docs/arquitectura.md) | Capas, features, datos, flujos y decisiones |
| [API](docs/api.md) | Endpoints, ejemplos y errores |
| [Documentación completa](docs/README.md) | Índice único |
| [ADRs](docs/adr/README.md) | 10 decisiones con alternativas y consecuencias |
| [Diario del equipo](docs/diario/README.md) | 12 actas, decisiones, cronología y evidencias |
| [Kanban](docs/kanban/README.md) | EGCFlow, tablero y catálogo de 80 issues |
| [Guía de estudio](docs/defensa/guia-estudio-actionhub.md) | De cero a defender el proyecto |
| [Guion de vídeo](docs/defensa/guion-video-10min.md) | 10 minutos, pantalla + voz |
| [Kit de grabación](docs/defensa/kit-grabacion.md) | Clips, OBS, montaje y checklist |
| [Checklist oficial](docs/defensa/checklist-entrega-oficial.md) | Entrega, formulario y defensa |
| [Banco de preguntas](docs/defensa/banco-preguntas.md) | 65 preguntas y respuestas |

## Arranque

Requisitos: Docker Desktop con Docker Compose.

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up --build
```

En Windows:

```powershell
Copy-Item .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up --build
```

La primera vez, el entrypoint aplica migraciones y siembra datos. Puede tardar varios minutos.

### Comandos útiles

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

# Migraciones
docker compose -f docker/docker-compose.dev.yml exec web flask db upgrade

# Reset + seed (destructivo: borra la base y vuelve a sembrar)
docker compose -f docker/docker-compose.dev.yml exec web rosemary db:seed --reset -y
```

`rosemary db:seed --reset` crea dos usuarios (`user1@example.com` y `user2@example.com`, contraseña `1234`), cuatro datasets UVL y seis workflows con notas A–F. Ver [datos de ejemplo](docs/dominio/workflow-package.md#datos-de-ejemplo).

## Staging

Entorno desplegado desde `trunk` en Render: <https://actionhub-staging.onrender.com>.
fakenodo: <https://actionhub-fakenodo-staging.onrender.com>.

Cada push a `trunk` con CI verde se despliega y pasa smoke test. Guía: [despliegue a staging](docs/deployment/staging.md).

## Estructura

```text
app/            aplicación Flask
fakenodo/       Zenodo simulado para desarrollo
rosemary/       CLI de features, seeders y tests
docker/         compose, imágenes y entrypoints
migrations/     migraciones de Alembic
scripts/        espera de BD, smoke test y utilidades
tests/          pruebas transversales
docs/           documentación del equipo
.github/        CI, CD y plantillas de issues
```

## Ramas

EGCFlow:

- `main`: releases.
- `trunk`: integración.
- `feature/<issue>-<slug>`: una tarea, máximo tres días.
- `hotfix/<slug>`: corrección urgente.

Sin pull requests: la revisión se registra en la issue y el merge es `--ff-only` tras el CI verde. Detalles en [CONTRIBUTING.md](CONTRIBUTING.md).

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

El código hereda la licencia de UVLHub. La documentación propia se publica bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
