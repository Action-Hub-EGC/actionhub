# Guía de estudio de ActionHub

**De cero a poder defender el proyecto sin haberlo escrito.**

ActionHub · EGC 2026/2027 · Equipo ActionHub · Universidad de Sevilla

---

## Cómo usar esta guía

Esta guía está escrita para alguien que **no sabe nada de ActionHub**. No supone
que conozcas Flask, SQLAlchemy, Docker, GitHub Actions ni Zenodo. Cada concepto
se explica primero en lenguaje normal y después se baja al código.

### Los tres niveles

| Nivel | Qué debes saber | Dónde está |
| --- | --- | --- |
| **Producto** | Qué problema resuelve, quién lo usa, qué se puede hacer | Capítulos 1–4 |
| **Arquitectura** | Cómo se organiza, qué piezas hay, cómo se comunican | Capítulos 5–8 |
| **Código y defensa** | Qué archivo hace qué, cómo se prueba, cómo se despliega | Capítulos 9–19 |

### Cómo estudiar en 7 días

| Día | Qué leer | Qué hacer |
| --- | --- | --- |
| 1 | Capítulos 1–4 | Abrir la app, recorrer las pantallas, contar el pitch en 1 minuto |
| 2 | Capítulos 5–7 | Dibujar la arquitectura y el modelo de datos de memoria |
| 3 | Capítulo 8 | Explicar cada feature en 2 minutos |
| 4 | Capítulos 9–10 | Seguir un workflow desde el ZIP hasta el DOI |
| 5 | Capítulos 11–13 | Ejecutar tests, mirar un run de CI y un CD |
| 6 | Capítulos 14–16 | Repasar hitos, ADRs y banco de preguntas |
| 7 | Capítulos 17–19 | Simulacro completo con cronómetro |

### Regla de oro

No memorices frases. Entiende **por qué** cada pieza existe. Si te olvidas de un
nombre, puedes reconstruirlo: «esto lo hace el servicio de versionado», «esto
lo guarda `DatasetVersion`», «esto lo comprueba el CD con `/health`».

---

# 1. ActionHub en dos minutos

## 1.1. La idea

ActionHub es un **registro abierto de workflows de GitHub Actions**.

Un workflow de GitHub Actions es un archivo YAML que le dice a GitHub qué hacer
cuando pasa algo: por ejemplo, ejecutar tests cuando alguien hace un push, o
publicar una imagen cuando se crea una release.

Hoy esos workflows viven dentro de repositorios, cada uno en su sitio. Si quieres
reutilizar uno, tienes que copiarlo, confiar en que funciona y no tienes una
versión citable. ActionHub los convierte en **publicaciones**:

- se suben como un paquete ZIP;
- se validan antes de publicarse;
- reciben un **DOI** (un identificador permanente, como el de un artículo);
- tienen **versiones** que no se sobrescriben;
- muestran una **nota de seguridad A–F**;
- se pueden buscar, descargar, citar y enlazar con un badge.

## 1.2. La frase para el tribunal

> «ActionHub es un registro abierto de workflows de GitHub Actions. Cada workflow
> se publica como un paquete versionado, se valida automáticamente, recibe un DOI
> y una calificación de seguridad A–F antes de descargarlo.»

## 1.3. El problema, en tres puntos

1. **Dispersión.** Cada workflow vive en un repositorio distinto.
2. **Falta de versión citable.** No puedes decir «usé exactamente esta versión».
3. **Calidad invisible.** No sabes si el workflow es seguro antes de usarlo.

## 1.4. La solución, en tres piezas

1. **Paquete + manifiesto.** Todo lo necesario para reproducir el workflow.
2. **Validación + nota.** L1, L2 y L4 antes de publicar.
3. **DOI + versiones.** Cada publicación es citable y las antiguas no se pierden.

## 1.5. Los números del cierre de M3

| Métrica | Valor |
| --- | --- |
| Tests | 720 (M4) · 715 (M3) |
| Cobertura | 93,48 % (M4) · 93,40 % (M3) |
| Suelo de cobertura | 90 % |
| Issues M3 abiertas | 0 |
| Release | `v0.3.0-m3` |
| Staging | <https://actionhub-staging.onrender.com> |
| Imagen | `ghcr.io/action-hub-egc/actionhub` |

M4 añade la documentación y la release de cierre `v0.4.1-m4`. M5 es la defensa.

## 1.6. Lo que **no** es ActionHub

- No ejecuta workflows. No es un runner de GitHub Actions.
- No sustituye a GitHub. Es un catálogo y un registro.
- No certifica seguridad. Informa con una heurística.
- No es un microservicio. Es un monolito modular con un servicio aparte
  (`fakenodo`) que simula Zenodo.

---

# 2. El contexto de la asignatura

## 2.1. EGC

EGC es **Evolución y Gestión de la Configuración**. La asignatura trata de cómo
gestionar el cambio en un producto software: versiones, ramas, releases,
trazabilidad, pruebas, integración y despliegue.

El proyecto no es solo «programar una app». Es demostrar que el equipo sabe:

- planificar con hitos y work items;
- trabajar con ramas y revisiones;
- probar y medir;
- desplegar y verificar;
- documentar decisiones;
- defender lo construido.

## 2.2. Work items del curso

| WI | Qué pide | Qué construimos |
| --- | --- | --- |
| **newdataset** (#178) | Evolucionar UVLHub a otro dominio | `WorkflowDataset`, paquete ZIP, L1/L2/L4, ficha |
| **fakenodo** (#177) | Simular Zenodo | Servicio HTTP con depositions, archivos, DOI y versiones |
| **196** | Versionado mayor | `DatasetVersion`, archivos por versión, UI y publicación |
| **197** | Historial de versiones | Lista, aviso de versión antigua, descarga exacta |
| **194** | Búsqueda avanzada | Filtros por autor, fecha, tags, tipo, nota, trigger, runner, acción |
| **213** | Badge embebible | SVG con nota, caché y caja Markdown/HTML |
| **192** | Panel de métricas | Totales, actividad y evolución mensual |
| **214** | Contador de descargas | Contador único, ficha, explorador, API y stats |

## 2.3. Hitos

| Hito | Fecha | Contenido |
| --- | --- | --- |
| M0 | 9/11/2026 | Constitución y acta fundacional |
| M1 | 18/11/2026 | Dominio, repo, CI y auditorías |
| M2 | 23/11/2026 | Producto: workflow, fakenodo, versionado, filtros |
| M3 | 30/11/2026 | Calidad: tests, seguridad, staging, release |
| M4 | 7/12/2026 | Cierre: documentación y release |
| M5 | 16/12/2026 | Defensa |

## 2.4. Entrega oficial

- **Viernes 11/12/2026, 15:00:** formulario online.
- **Vídeo máximo 10 minutos**, con todos los miembros.
- **16/12/2026, 12:50, aula A4.33, tutor DRO:** defensa.
- **Hoja de evaluación impresa y firmada.**
- **Asistencia obligatoria.**

La defensa tiene:

1. 5 minutos de sistema funcionando en local o contenedor (cada persona).
2. 5 minutos de presentación de resultados.
3. 10 minutos de cambio en vivo.
4. 15 minutos de preguntas.

## 2.5. Equipo y roles

| Persona | Rol | Foco |
| --- | --- | --- |
| Marcos Á. Ayala | Jefe de proyecto | Alcance, tablero, cierre, release |
| Rafael de la Rosa | DevOps | Docker, CD, Render, GHCR |
| Jaime García-Castillejo | Desarrollador | Versionado, DOI, tests |
| José Fernando Gutiérrez | Desarrollador | Modelo workflow, validación, seguridad |
| Francisco Casasola | DevOps | CI, Security, cobertura |
| Alejandro Ramos | Desarrollador | Explorador, ficha, badge, métricas |

---

# 3. El dominio, explicado desde cero

## 3.1. Dataset

Un **dataset** es una publicación con metadatos, autores, archivos y una
identidad. En ActionHub hay dos tipos:

- **UVL:** modelos de características.
- **workflow:** paquetes de GitHub Actions.

La identidad es la misma: título, descripción, autores, etiquetas, DOI y
versiones. Eso permite un catálogo único y un contador único.

## 3.2. Workflow de GitHub Actions

Un workflow es un YAML con:

```yaml
name: CI
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha>
      - run: pytest
```

Piezas:

- `on`: cuándo se ejecuta.
- `jobs`: trabajos.
- `runs-on`: máquina.
- `steps`: pasos.
- `uses`: acción reutilizable.
- `run`: comando.

ActionHub no ejecuta ese YAML. Lo valida, lo guarda y lo publica.

## 3.3. Paquete

Un **paquete** es un ZIP con:

| Archivo | Obligatorio | Para qué |
| --- | --- | --- |
| `actionhub.yaml` | Sí | Metadatos del catálogo |
| `workflow.yml` | Sí | El workflow real |
| `README.md` | Sí | Documentación |
| `LICENSE` | Sí | Licencia |
| `CHANGELOG.md` | No | Historial |
| `fixtures/` | No | Datos de ejemplo |

El manifiesto es la fuente de verdad de los metadatos. El ZIP se puede volver a
subir tal cual.

## 3.4. DOI

Un **DOI** (Digital Object Identifier) es un identificador permanente de una
publicación. En ActionHub:

- cada **versión** tiene su DOI;
- el **Concept DOI** identifica el dataset completo y apunta a la última versión;
- un DOI antiguo sigue resolviendo a su versión.

Analogía: el Concept DOI es el «ISSN» de la revista; el DOI de versión es el
«número» de cada ejemplar.

## 3.5. Deposition

Una **deposition** es el borrador de publicación en Zenodo. Tiene:

- un `id`;
- archivos;
- estado (`unsubmitted`, `done`);
- un DOI cuando se publica;
- un `conceptrecid` que la enlaza con las demás versiones.

fakenodo imita esta API para no depender de Zenodo en desarrollo.

## 3.6. Versión

Una **versión** es una publicación concreta. Tiene:

- número (`1`, `2`, …);
- DOI;
- deposition;
- archivos;
- nota de cambio;
- fecha de publicación.

Una versión publicada es **inmutable**. Para cambiar algo se crea otra.

## 3.7. Badge

Un **badge** es una imagen SVG pequeña que se pega en un README. Muestra el
título, las descargas y la nota de seguridad. Se genera en
`/doi/<doi>/badge.svg`.

## 3.8. Métricas

- **Visita:** alguien abre la ficha.
- **Descarga:** alguien descarga el paquete.
- **Contador único:** no cuenta cada clic; cuenta una vez por usuario o
  navegador y dataset.
- **Serie mensual:** descargas y visitas por mes.

---

# 4. Recorrido del producto

## 4.1. Portada

`/` muestra:

- hero con la propuesta de valor;
- últimas publicaciones;
- estadísticas del hub;
- enlaces al repositorio, releases y documentación.

## 4.2. Explorador

`/explore` permite:

- buscar por texto;
- filtrar por tipo (`uvl`, `workflow`);
- filtrar por autor, afiliación u ORCID;
- filtrar por rango de fechas;
- filtrar por etiquetas;
- filtrar por nota A–F;
- filtrar por trigger, runner o acción;
- ordenar por más nuevo o más antiguo.

Los filtros se guardan en la URL. Copiar la URL reproduce la búsqueda.

## 4.3. Ficha de dataset

`/doi/<doi>/` muestra:

- título, descripción, autores y etiquetas;
- tipo;
- DOI de la versión y Concept DOI;
- archivos;
- contadores;
- historial de versiones;
- aviso si estás en una versión antigua;
- bloque específico del tipo;
- badge y cita.

## 4.4. Subida de UVL

`/dataset/upload`:

1. rellenas metadatos;
2. subes uno o más `.uvl`;
3. se valida la sintaxis;
4. se crea el dataset y la versión 1;
5. se publica en Zenodo/fakenodo.

## 4.5. Subida de workflow

`/workflow/upload`:

1. subes un ZIP;
2. se valida estructura, manifiesto, L1 y L2;
3. se calcula L4;
4. se guarda como borrador validado;
5. el propietario pulsa **Publicar con DOI**.

## 4.6. Nueva versión

`/dataset/<id>/new-version`:

1. se abre un borrador `v2`;
2. se copian los archivos de `v1`;
3. se añaden, reemplazan o quitan archivos;
4. se publica;
5. se crea un DOI nuevo y el Concept DOI sigue igual.

## 4.7. Panel de métricas

`/profile/summary`:

- datasets del propietario;
- visitas y descargas;
- tasa de descarga;
- evolución mensual;
- gráfico.

## 4.8. API

- `/api/v1/datasets/`
- `/api/v1/datasets/<id>`
- `/api/v1/datasets/<id>/stats`
- `/health`

Detalle en [`docs/api.md`](../api.md).

---

# 5. La base técnica, desde cero

## 5.1. Python

Lenguaje de programación. El proyecto usa Python 3.13. Un archivo `.py` contiene
funciones y clases.

## 5.2. Flask

Framework web minimalista. Una **ruta** asocia una URL a una función:

```python
@workflow_bp.route("/workflow/<int:dataset_id>")
def detail(dataset_id):
    ...
```

Flask recibe la petición, ejecuta la función y devuelve una respuesta HTML o JSON.

## 5.3. Jinja

Motor de plantillas. Permite escribir HTML con huecos:

```html
<h1>{{ dataset.ds_meta_data.title }}</h1>
{% for author in dataset.ds_meta_data.authors %}
  <p>{{ author.name }}</p>
{% endfor %}
```

## 5.4. SQLAlchemy

ORM: traduce clases Python a tablas SQL. `BaseDataset` es una clase; `data_set`
es la tabla. Una consulta como `BaseDataset.query.filter_by(type="workflow")`
se convierte en SQL.

## 5.5. MariaDB

Base de datos relacional. Guarda usuarios, datasets, versiones, archivos,
contadores y DOIs. En local va en Docker; en staging, en filess.io.

## 5.6. Alembic / Flask-Migrate

Herramienta de migraciones. Cada cambio de esquema es un archivo en
`migrations/versions/`:

- `001`: esquema inicial.
- `002`: `BaseDataset` y `UVLDataset`.
- `003`: `WorkflowDataset` y `WorkflowVersion`.
- `004`: metadatos del workflow.
- `005`: seguridad y estado.
- `006`: `DatasetVersion` y Concept DOI.

## 5.7. Docker

Empaqueta la aplicación y sus dependencias en una imagen. `docker compose`
levanta varios contenedores: web, nginx, MariaDB, fakenodo, Selenium.

## 5.8. nginx

Proxy inverso. Recibe el puerto 80 y pasa las peticiones a Flask. También sirve
estáticos.

## 5.9. gunicorn

Servidor WSGI de producción. Ejecuta Flask con workers. En Render se usa un
worker para no agotar las conexiones de la base de datos.

## 5.10. pytest

Framework de tests. Un test es una función que prepara un caso, ejecuta código y
comprueba un resultado con `assert`.

## 5.11. Selenium

Automatiza un navegador. Se usa para probar la interfaz de extremo a extremo.

## 5.12. Locust

Genera carga: simula usuarios que visitan el explorador y la API.

## 5.13. GitHub Actions

CI/CD de GitHub. Un workflow `.github/workflows/*.yml` se ejecuta en eventos
(push, release, schedule). Cada ejecución tiene jobs y pasos.

## 5.14. Render

Plataforma de despliegue. Construye una imagen Docker y la sirve. El plan gratuito
duerme el servicio tras 15 minutos sin tráfico.

## 5.15. GHCR

GitHub Container Registry. Guarda la imagen de producción:
`ghcr.io/action-hub-egc/actionhub`.

## 5.16. fakenodo

Servicio Flask que imita la API de Zenodo. Guarda depositions en SQLite y
devuelve un DOI de prueba. Permite desarrollo y CI sin red ni credenciales.

---

# 6. Arquitectura

## 6.1. Vista general

```text
Navegador → nginx → gunicorn → Flask → SQLAlchemy → MariaDB
                                   ├→ uploads/
                                   └→ fakenodo (HTTP)
```

## 6.2. Monolito modular

Todo el producto está en una aplicación Flask, pero dividido en features:

```text
app/features/
  auth/        login y usuarios
  public/      portada y health
  dataset/     datasets, versiones, DOI, badge, API
  hubfile/     archivos
  featuremodel/ modelos UVL
  flamapy/     validación UVL
  explore/     buscador
  workflow/    workflows, paquete, L1/L2/L4
  zenodo/      cliente de Zenodo
  metrics/     contadores y panel
  profile/     perfil
  team/        página del equipo
  webhook/     despliegue opcional
```

Cada feature tiene:

- `routes.py`: URLs;
- `models.py`: tablas;
- `services.py`: lógica;
- `repositories.py`: consultas;
- `forms.py`: formularios;
- `templates/`: HTML;
- `tests/`: pruebas.

No todas usan todas las capas. Una feature pequeña puede tener solo rutas y
modelos.

## 6.3. Capas

| Capa | Responsabilidad | Ejemplo |
| --- | --- | --- |
| Ruta | Recibir petición, permisos, respuesta | `workflow/routes.py` |
| Formulario | Validar entrada | `WorkflowPackageForm` |
| Servicio | Caso de uso y transacción | `WorkflowDatasetService` |
| Repositorio | Consulta y persistencia | `WorkflowDatasetRepository` |
| Modelo | Esquema y relaciones | `WorkflowDataset` |
| Plantilla | Presentación | `workflow/detail.html` |

## 6.4. Arranque

`app/__init__.py`:

1. crea `Flask(__name__)`;
2. carga configuración;
3. ajusta el puerto de MariaDB;
4. configura el pool;
5. inicializa SQLAlchemy y Migrate;
6. registra features;
7. configura logging, errores y Jinja.

## 6.5. Carga de features

`app/feature_loader.py`:

1. lee `[tool.splent].features` de `pyproject.toml`;
2. añade `features_dev` o `features_prod` según el entorno;
3. para cada feature, importa `config`, `routes`, `models`, `hooks`, `signals`;
4. ejecuta `init_feature(app)`;
5. registra los blueprints.

Esto permite que un test cargue solo las features necesarias y que producción
añada `webhook`.

## 6.6. Registros

- **Nav:** cada feature añade su enlace con `register_nav_item`.
- **Bloques:** cada tipo de dataset registra su plantilla con
  `register_dataset_block`.
- **Filtros:** cada tipo registra sus filtros con `register_explore_filter`.

La ficha común no sabe qué es un workflow; solo recorre los bloques registrados.

## 6.7. Petición típica

`GET /doi/10.1234/workflow1/`:

1. Flask busca la ruta `dataset.subdomain_index`.
2. `DOIResolutionService` resuelve el DOI.
3. Se registra la visita con cookie.
4. `DatasetCounterService` obtiene los contadores.
5. `blocks_for("workflow")` devuelve la plantilla del bloque.
6. Jinja renderiza `view_dataset.html` y el bloque.
7. Se devuelve HTML y se pone la cookie.

## 6.8. Por qué no microservicios

- El equipo es pequeño.
- El despliegue es más simple.
- Una sola base de datos y una sola transacción.
- fakenodo sí es aparte porque simula un tercero.

---

# 7. Modelo de datos

## 7.1. Diagrama

```text
User 1 ─── N BaseDataset 1 ─── N DatasetVersion
                 │                     │
                 │                     ├── N FeatureModel ─── N Hubfile
                 │                     └── 1 WorkflowVersion ─── N Hubfile
                 │
                 └── 1 DSMetaData ─── N Author
                              │
                              └── 1 DSMetrics
```

## 7.2. `User`

- `id`, `email`, `password` (hash), `created_at`.
- Relación con `BaseDataset`.
- `set_password` y `check_password` usan Werkzeug.

## 7.3. `BaseDataset`

Tabla `data_set`.

| Campo | Tipo | Para qué |
| --- | --- | --- |
| `id` | int | Identidad |
| `user_id` | FK | Propietario |
| `ds_meta_data_id` | FK | Metadatos |
| `created_at` | datetime | Fecha |
| `type` | string | `uvl` o `workflow` |

Métodos importantes:

- `latest_dataset_version()`: última versión, publicada o borrador.
- `latest_published_dataset_version()`: última con DOI.
- `current_dataset_version()`: la que ve el público.
- `files()`: archivos de la versión actual.
- `get_public_doi()`: URL pública.
- `get_badge_url()` y `get_badge_embed()`.

## 7.4. `UVLDataset`

Subclase con `polymorphic_identity="uvl"`.

- `feature_models`: modelos UVL.
- `current_feature_models()`: los de la versión actual.
- `files()`: archivos de los modelos actuales.

`DataSet = UVLDataset` se mantiene por compatibilidad.

## 7.5. `WorkflowDataset`

Subclase con `polymorphic_identity="workflow"`.

| Campo | Para qué |
| --- | --- |
| `manifest_json` | Manifiesto |
| `validation_status` | `draft`, `validated`, `failed`, `published` |
| `security_score` | 0–100 |
| `grade` | A–F |
| `actionlint_version` | Reservado para L3 |
| `package_format` | `zip` |

Métodos:

- `latest_version()`: `WorkflowVersion` actual.
- `workflow_metadata()`: metadatos extraídos.
- `has_security_warning()`: D/E/F.
- `security_grade(version)`: nota de una versión.

## 7.6. `DatasetVersion`

| Campo | Para qué |
| --- | --- |
| `dataset_id` | Dataset |
| `number` | 1, 2, 3… |
| `deposition_id` | Deposition en Zenodo |
| `doi` | DOI de la versión |
| `change_note` | Nota de cambio |
| `created_at` | Creación |
| `published_at` | Publicación |

Restricción: `(dataset_id, number)` único.

## 7.7. `WorkflowVersion`

| Campo | Para qué |
| --- | --- |
| `workflow_dataset_id` | Workflow |
| `dataset_version_id` | Versión común |
| `manifest_json` | Manifiesto |
| `workflow_yaml` | YAML |
| `metadata_json` | Triggers, jobs, runners, acciones |
| `created_at` | Fecha |

`dataset_version_id` es único: una `WorkflowVersion` por `DatasetVersion`.

## 7.8. `FeatureModel` y `FMMetaData`

- `FeatureModel` enlaza un dataset UVL con sus archivos.
- `FMMetaData` guarda título, descripción, licencia, tags, versión UVL.
- `FMMetrics` guarda métricas del modelo.

## 7.9. `Hubfile`

- `name`, `checksum`, `size`.
- `feature_model_id` o `workflow_version_id`, exactamente uno.
- `to_dict()` para la API.

## 7.10. `DSMetaData`

- `title`, `description`, `publication_type`.
- `dataset_doi`: DOI de la última versión.
- `concept_doi`, `conceptrecid`.
- `deposition_id`.
- `authors`, `tags`, `ds_metrics`.

## 7.11. Contadores

`DSDownloadRecord`:

- `user_id` (nullable), `user_key` calculado (`COALESCE(user_id, 0)`),
  `dataset_id`, `download_cookie`, `download_date`.
- Índice único `(user_key, dataset_id, download_cookie)`.

`DSViewRecord` es igual, con `view_cookie`.

¿Por qué `user_key`? Porque MariaDB no considera iguales dos `NULL`; el valor 0
representa a un visitante anónimo.

## 7.12. `DOIMapping`

- `dataset_doi_old`, `dataset_doi_new`.
- Redirige enlaces históricos.

## 7.13. Migraciones

| Migración | Qué añade |
| --- | --- |
| 001 | Esquema inicial de UVLHub |
| 002 | `BaseDataset`, `UVLDataset` |
| 003 | `WorkflowDataset`, `WorkflowVersion` |
| 004 | `metadata_json` |
| 005 | Seguridad y estado |
| 006 | `DatasetVersion`, Concept DOI y archivos por versión |

---

# 8. Las features, una por una

## 8.1. `auth`

**Qué hace:** registro, login y logout.

- Rutas: `/signup/`, `/login`, `/logout`.
- Modelo: `User`.
- Servicio: `AuthenticationService`.
- Seguridad: contraseña con hash, sesión Flask-Login, CSRF en formularios.

## 8.2. `public`

**Qué hace:** portada y `/health`.

- `/`: últimos datasets, contadores y enlaces.
- `/health`: `SELECT 1`, commit de Render, estado de BD.
- No usa plantilla en `/health`; es JSON puro.

## 8.3. `dataset`

**Qué hace:** el corazón del catálogo.

- `BaseDataset`, `UVLDataset`, `DatasetVersion`.
- Subida UVL.
- Nueva versión.
- DOI y resolución.
- Descarga y contadores.
- Badge SVG.
- API REST.

Rutas principales:

| Ruta | Qué hace |
| --- | --- |
| `/dataset/upload` | Subir UVL |
| `/dataset/<id>/new-version` | Editor de versión |
| `/dataset/download/<id>` | Descargar |
| `/doi/<doi>/` | Ficha |
| `/doi/<doi>/badge.svg` | Badge |
| `/api/v1/datasets/` | API |

## 8.4. `hubfile`

**Qué hace:** archivos individuales.

- `Hubfile`.
- Descarga y visualización.
- Registros de vistas/descargas por archivo.

## 8.5. `featuremodel`

**Qué hace:** modelos UVL.

- `FeatureModel`, `FMMetaData`, `FMMetrics`.
- Listado y conteo.

## 8.6. `flamapy`

**Qué hace:** validación y exportación UVL.

- `/flamapy/check_uvl/<file_id>`
- `/flamapy/valid/<file_id>`
- `/flamapy/to_glencoe/<file_id>`
- `/flamapy/to_splot/<file_id>`
- `/flamapy/to_cnf/<file_id>`

Se mantiene para UVL; el workflow no lo usa.

## 8.7. `explore`

**Qué hace:** buscador.

- `ExploreRepository` consulta `BaseDataset`.
- Outer joins a autores, UVL y workflow.
- Solo datasets con DOI.
- Filtros comunes y registrados.
- `distinct()` para no duplicar.

## 8.8. `workflow`

**Qué hace:** dominio de workflows.

- `WorkflowDataset`, `WorkflowVersion`.
- `PackageValidator`.
- `L1Validator`, `L2Validator`, `L4SecurityEvaluator`.
- `WorkflowDatasetService`.
- `WorkflowPublicationService`.
- Rutas de subida, ficha, publicación y descarga.
- Seeders de ejemplo.

## 8.9. `zenodo`

**Qué hace:** cliente de Zenodo/fakenodo.

- `ZenodoService`.
- Crea depositions, sube archivos, publica, consulta, borra y crea versión.
- `ZENODO_API_URL` decide el destino.
- Si no hay token, fakenodo funciona igual.

## 8.10. `metrics`

**Qué hace:** contadores y panel.

- `DatasetCounterService`: counts y stats.
- `MetricsService`: resumen del propietario.
- `DatasetCounterRepository`: consultas agregadas.
- Rellena meses sin actividad con ceros.

## 8.11. `profile`

**Qué hace:** perfil y resumen.

- `/profile/edit`
- `/profile/summary`
- `UserProfile`.

## 8.12. `team`

**Qué hace:** página del equipo.

- `/team`.
- Plantilla estática.

## 8.13. `webhook`

**Qué hace:** despliegue opcional.

- `POST /webhook/deploy`.
- Requiere `WEBHOOK_TOKEN`.
- Compara con `hmac.compare_digest`.
- No se usa en staging; allí se usa el Deploy Hook de Render.

---

# 9. Flujos de extremo a extremo

## 9.1. Registro y login

1. `GET /signup/` muestra formulario.
2. `POST` valida email y contraseña.
3. `AuthenticationService.create_with_profile` crea `User` y `UserProfile`.
4. `login_user` inicia sesión.
5. `GET /login` y `POST /login` usan `check_password`.

## 9.2. Subida UVL

1. `GET /dataset/upload` muestra formulario.
2. `POST /dataset/file/upload` guarda el `.uvl` en la carpeta temporal.
3. `flamapy` comprueba sintaxis.
4. `POST /dataset/upload` crea metadatos, dataset, versión 1, feature models y
   hubfiles.
5. Se crea deposition en fakenodo.
6. Se suben archivos, se publica y se guarda DOI.
7. Si falla Zenodo, el dataset queda local y se devuelve `partial`.

## 9.3. Subida de workflow

1. `GET /workflow/upload` muestra formulario.
2. `POST` lee el ZIP.
3. `PackageValidator.validate_zip`:
   - tamaño;
   - ZIP válido;
   - rutas seguras;
   - archivos permitidos;
   - manifiesto;
   - L1;
   - L2.
4. `WorkflowDatasetService.upload_package`:
   - crea `DSMetaData`;
   - crea `WorkflowDataset`;
   - crea `DatasetVersion` v1;
   - crea `WorkflowVersion`;
   - calcula L4;
   - guarda `Hubfile` y archivos.
5. Redirige a `/workflow/<id>`.
6. El propietario pulsa **Publicar con DOI**.
7. `WorkflowPublicationService.publish` crea deposition, sube archivos, publica
   y guarda DOI.
8. El workflow pasa a `published`.

## 9.4. Nueva versión

1. `GET /dataset/<id>/new-version` comprueba propietario y publicación.
2. `NewVersionService.start` crea `DatasetVersion(n+1)` y copia archivos.
3. Añadir/reemplazar/quitar solo toca el borrador.
4. `publish`:
   - valida UVL o L1/L2;
   - comprueba que hay cambios;
   - llama a `newversion` de la deposition anterior;
   - espeja archivos;
   - publica;
   - guarda DOI nuevo.
5. La versión anterior no se toca.
6. El Concept DOI se mantiene.

## 9.5. Resolución de DOI

1. `DOIMappingService.get_new_doi` redirige si es un DOI antiguo.
2. `DOIResolutionService.resolve`:
   - busca `DatasetVersion.doi`;
   - busca `DSMetaData.concept_doi`;
   - busca `DSMetaData.dataset_doi`.
3. Devuelve `ResolvedDOI(dataset, version, is_concept)`.
4. La ficha muestra la versión y avisa si es antigua.

## 9.6. Descarga

1. `GET /dataset/download/<id>` o `/workflow/<id>/download`.
2. Se resuelve la versión (última publicada por defecto).
3. Se construye el ZIP.
4. Si es la última, se registra la descarga con cookie.
5. Si es una versión antigua, no cuenta como descarga de la última.

## 9.7. Badge

1. `GET /doi/<doi>/badge.svg`.
2. Se resuelve el DOI.
3. Se obtiene la nota de la versión.
4. `build_badge_svg` genera el SVG.
5. `Cache-Control: public, max-age=300`.
6. No registra visita.

## 9.8. Métricas

1. `DatasetCounterService.counts(dataset_id)`.
2. `DatasetCounterRepository.counts` agrupa por dataset.
3. `stats` añade serie mensual.
4. `MetricsService.owner_summary` agrega catálogo y actividad.
5. El panel y la API leen del mismo servicio.

## 9.9. API

1. Flask-RESTful registra `DataSetResource`.
2. `create_resource` serializa.
3. `DataSetResource.get` añade `counts` en lote.
4. `DataSetStatsResource.get` devuelve totales y meses.
5. 404 si no existe.

## 9.10. CD

1. Push a `trunk`.
2. `CD_staging` espera al `CI pipeline` del mismo SHA.
3. Llama al Deploy Hook de Render con `ref=<sha>`.
4. Espera a `/health` con ese commit.
5. Ejecuta `scripts/smoke_test.sh`.
6. Publica resumen en GitHub Actions.

## 9.11. Release y GHCR

1. Se publica una release en GitHub.
2. `CD_registry` comprueba CI y Security del commit.
3. Construye la imagen.
4. La sube a GHCR con el tag y `latest`.

---

# 10. Validación y seguridad

## 10.1. L1

`L1Validator` usa `ruamel.yaml` con `allow_duplicate_keys = False`.

Detecta:

- YAML mal formado;
- claves duplicadas;
- errores de lectura/UTF-8.

Devuelve `ValidationIssue(message, line, column, field)`.

## 10.2. L2

`L2Validator` usa el esquema oficial de GitHub Actions vendoreado.

- Valida tipos, campos obligatorios, enums y propiedades adicionales.
- Traduce los errores más comunes al español.
- Devuelve campo y mensaje.

## 10.3. L3

`actionlint` no está implementado. Queda fuera del alcance de M3. La columna
`actionlint_version` está preparada.

## 10.4. L4

`L4SecurityEvaluator`:

1. Lee el YAML.
2. Comprueba SEC-01, SEC-02, SEC-03 y SEC-04.
3. Suma penalizaciones.
4. Calcula `score = max(0, 100 - penalizaciones)`.
5. Mapea a letra.

### SEC-01

- Acciones externas deben estar fijadas por SHA de 40 caracteres.
- `docker://` debe llevar digest `sha256`.
- Acciones locales `./` exentas.
- `-15` por acción, máximo `-45`.

### SEC-02

- Debe haber `permissions` en la raíz o en todos los jobs.
- `-10` una vez.

### SEC-03

- No `permissions: write-all`.
- `-10` una vez.

### SEC-04

- No `pull_request_target` con `actions/checkout` y `with.ref` al head.
- `-25` por aparición.

## 10.5. Por qué L4 no bloquea

Porque el producto informa, no certifica. Un workflow con nota F puede ser
publicado con advertencia. El usuario decide.

## 10.6. Seguridad del proyecto

`CI_security.yml`:

- bandit;
- pip-audit;
- Trivy repositorio;
- Trivy imagen;
- CodeQL.

Excepciones documentadas en `docs/seguridad.md`.

## 10.7. Buenas prácticas aplicadas

- Contraseñas con hash.
- CSRF en formularios.
- Cookies `HttpOnly`/`SameSite` según Flask.
- Comprobación de propietario en publicación y nueva versión.
- Rutas de ZIP saneadas.
- Límites de tamaño y número de archivos.
- Token de webhook con comparación constante.
- Acciones del propio CI fijadas por SHA.

---

# 11. Testing

## 11.1. Pirámide

```text
        E2E (Selenium)         pocos, lentos
      Integración (HTTP)       medios
    Servicio (DB real)         medios
  Unitarios (sin DB)           muchos, rápidos
```

## 11.2. Markers

- `unit`: sin Flask, sin DB.
- `repository`: contra DB.
- `service`: orquestación contra DB.
- `integration`: HTTP con test client.
- `e2e`: Selenium.
- `load`: Locust.

## 11.3. Fixtures

- `test_app`: app de test.
- `clean_database`: base limpia.
- `test_client`: cliente HTTP.
- `tmp_path`: carpeta temporal.

## 11.4. Cobertura

- `source = ["app", "fakenodo"]`.
- `omit = ["*/tests/*", "*/test_*.py"]`.
- `fail_under = 90`.
- CI: `--cov-fail-under=90`.

## 11.5. Tests clave

| Área | Archivo |
| --- | --- |
| Paquete | `workflow/tests/test_package.py` |
| L1/L2 | `workflow/tests/test_validation.py` |
| L4 | `workflow/tests/test_security.py` |
| Publicación | `workflow/tests/test_lifecycle.py` |
| Nueva versión | `dataset/tests/test_new_version.py` |
| DOI | `dataset/tests/test_version_navigation.py` |
| Contadores | `metrics/tests/test_stats.py` |
| Badge | `dataset/tests/test_badge.py` |
| Fakenodo | `zenodo/tests/test_fakenodo_contract.py` |
| Health | `public/tests/test_health.py` |

## 11.6. E2E y carga

- `CI_e2e.yml`: stack completo + Selenium, lunes 03:00 y manual.
- `CI_load.yml`: stack completo + Locust 1 minuto, lunes 04:00 y manual.

No bloquean cada push porque necesitan el stack completo.

---

# 12. CI/CD

## 12.1. Workflows

| Workflow | Trigger | Función |
| --- | --- | --- |
| `CI_pipeline` | push | Commits, lint, tests, cobertura, fakenodo, build |
| `Security` | push y lunes | bandit, pip-audit, Trivy, CodeQL |
| `Branch Traceability` | push a ramas | Nombre y `(#issue)` |
| `CD staging` | push a trunk | Render + `/health` + smoke |
| `Publish image` | release | GHCR con gate CI/Security |
| `E2E (Selenium)` | manual/lunes | Navegador real |
| `Load (Locust)` | manual/lunes | Carga |

## 12.2. CI pipeline

Jobs:

1. `commits`: Conventional Commits.
2. `lint`: Ruff + Black.
3. `test`: Pytest + cobertura + MariaDB.
4. `fakenodo`: build, arranque, CRUD, publicación, nueva versión, borrado.
5. `build`: imagen Docker.

## 12.3. Security

- bandit: código Python.
- pip-audit: dependencias.
- Trivy: repositorio e imagen.
- CodeQL: Python y workflows.

## 12.4. CD staging

- Espera CI del mismo SHA.
- Deploy Hook con `ref=<sha>`.
- `/health` con commit.
- Smoke: `/`, `/explore`, `/login`, fakenodo.

## 12.5. Release

- `CD_registry` comprueba CI y Security.
- Construye y publica en GHCR.
- Tag y `latest`.

## 12.6. Por qué `push` y no `workflow_run`

Porque GitHub solo dispara `workflow_run` con workflows de la rama por defecto
(`main`). `push` ejecuta el workflow del commit y funciona en `trunk`.

---

# 13. EGCFlow y gestión

## 13.1. Ramas

- `main`: releases.
- `trunk`: integración.
- `feature/<issue>-<slug>`: tarea.
- `hotfix/<slug>`: urgente.

## 13.2. Commits

```text
tipo(ámbito): descripción (#issue)
```

Tipos: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`,
`ci`, `chore`, `revert`.

## 13.3. Sin PR

1. Rama desde `trunk`.
2. Issue a `In review`.
3. Revisor examina `git diff trunk...<rama>`.
4. Comentario en la issue.
5. Merge `--ff-only`.
6. Borrar rama y cerrar issue.

## 13.4. Tablero

Columnas: Backlog, Ready, In progress, In review, Done.

Etiquetas: tipo, área, prioridad, alcance, WI, blocked.

## 13.5. DoR y DoD

**DoR:** descripción, criterios, dependencias, estimación, owner, support,
milestone.

**DoD:** integrado, tests, CI, documentación, revisión, evidencia.

## 13.6. Trazabilidad

`CI_branch` comprueba:

- rama `feature/<issue>-<slug>`;
- commits terminan en `(#issue)`.

## 13.7. Hitos e issues

- M1: 4 issues.
- M2: 31 issues.
- M3: 41 issues.
- M4: #76.
- M5: #77.
- QA: #91, #111.

El catálogo completo está en [`docs/kanban/catalogo.md`](../kanban/catalogo.md).

---

# 14. Decisiones que debes saber defender

| Decisión | Por qué | Coste |
| --- | --- | --- |
| Fork de UVLHub | Reutilizar plataforma y llegar a tiempo | Código heredado |
| Monolito modular | Simple de desplegar y depurar | Menos aislamiento |
| `BaseDataset` STI | Catálogo y contador comunes | Tabla mezclada |
| `DatasetVersion` común | DOI e historial iguales para ambos tipos | Más tablas |
| Manifiesto | Paquete portable | Formato propio |
| L1/L2 bloqueantes | Evitar paquetes inválidos | Más fricción |
| L4 no bloqueante | Informar, no certificar | No garantiza seguridad |
| fakenodo | CI sin red ni credenciales | Otro servicio |
| GHCR | Sin secretos externos | Paquete privado por defecto |
| Cobertura 90 % | Evitar inflar el número | Ramas difíciles |
| EGCFlow 0 PR | Menos burocracia | Disciplina de revisión |

Los ADRs completos están en [`docs/adr/`](../adr/).

---

# 15. La defensa

## 15.1. Demo de 5 minutos

Sigue [`guion-demo.md`](guion-demo.md).

Idea:

1. Intro.
2. Explorador y ficha.
3. Nueva versión.
4. Historial y descarga.
5. Seguridad, badge y métricas.
6. Calidad y CD.
7. Cierre.

## 15.2. Cambio en vivo

Sigue [`cambio-en-vivo.md`](cambio-en-vivo.md).

Idea:

1. Texto de portada.
2. Editar.
3. Test rápido.
4. Commit y push.
5. CI.
6. Merge.
7. CD.
8. Verificar.

## 15.3. Preguntas

Sigue [`banco-preguntas.md`](banco-preguntas.md).

## 15.4. Reparto

| Persona | Parte |
| --- | --- |
| Marcos | Intro, producto, gestión, cierre |
| Rafael | Arquitectura, CD, GHCR |
| Jaime | Versionado, DOI, tests |
| José | Workflow, validación, seguridad |
| Paco | CI, Security, cobertura |
| Alejandro | Explorador, ficha, badge, métricas |

## 15.5. Consejos

- No leas diapositivas.
- Enseña la app, no solo texto.
- Si algo falla, no te disculpes: cambia al plan B.
- Reconoce las limitaciones.
- Cada persona debe saber explicar el conjunto, no solo su parte.
- Ten a mano los runs, la release y el README.

---

# 16. Plan de estudio y autoevaluación

## 16.1. Plan de 7 días

Ya está en la introducción. Añade:

- Día 1: 30 min de app, 30 min de pitch.
- Día 2: dibujar arquitectura y modelo sin mirar.
- Día 3: explicar cada feature a otra persona.
- Día 4: seguir un workflow desde el ZIP hasta el DOI.
- Día 5: ejecutar tests y mirar un run.
- Día 6: 20 preguntas al azar.
- Día 7: simulacro completo.

## 16.2. Autoevaluación

Marca lo que puedas explicar sin mirar:

- [ ] Qué es ActionHub en 30 segundos.
- [ ] Qué problema resuelve.
- [ ] Diferencia UVL / workflow.
- [ ] Qué es un DOI y un Concept DOI.
- [ ] Qué es una deposition.
- [ ] Qué capas tiene la arquitectura.
- [ ] Cómo se carga una feature.
- [ ] Qué es `BaseDataset`.
- [ ] Qué es `DatasetVersion`.
- [ ] Qué es `WorkflowVersion`.
- [ ] Qué es `Hubfile`.
- [ ] Qué hace L1.
- [ ] Qué hace L2.
- [ ] Qué hace L4.
- [ ] Por qué L4 no bloquea.
- [ ] Cómo se calcula la nota.
- [ ] Cómo se publica un workflow.
- [ ] Cómo se crea una versión nueva.
- [ ] Cómo se resuelve un DOI.
- [ ] Cómo se cuenta una descarga.
- [ ] Cómo se genera el badge.
- [ ] Qué hace el explorador.
- [ ] Qué hace el panel de métricas.
- [ ] Qué API existe.
- [ ] Qué hace el CI.
- [ ] Qué hace Security.
- [ ] Qué hace CD staging.
- [ ] Qué hace la release.
- [ ] Por qué GHCR.
- [ ] Qué es EGCFlow 0 PR.
- [ ] Qué es DoR/DoD.
- [ ] Qué limitaciones tiene el proyecto.
- [ ] Qué harías con más tiempo.

## 16.3. Examen sorpresa

1. ¿Qué pasa si subes un ZIP sin `LICENSE`?
2. ¿Qué pasa si un workflow tiene una acción en `@v4`?
3. ¿Qué pasa si publicas dos veces la misma versión?
4. ¿Qué pasa si descargas una versión antigua?
5. ¿Qué pasa si Render no responde?
6. ¿Qué pasa si GHCR es privado?
7. ¿Qué pasa si el CI de `trunk` falla?
8. ¿Qué pasa si el tutor pide cambiar un color?
9. ¿Qué pasa si fakenodo se reinicia?
10. ¿Qué pasa si un DOI antiguo ya no existe?

Respuestas:

1. L1/L2 no; `PackageValidator` lo rechaza antes de guardar.
2. L4 resta 15 puntos; puede bajar la nota.
3. No se puede: una versión publicada es inmutable.
4. Se descarga, pero no cuenta como descarga de la última.
5. El CD falla; el smoke reintenta; se revisa Render.
6. Hay que autenticar o cambiar visibilidad.
7. No se despliega; el CD espera al CI.
8. Se cambia la clase Bootstrap y se sigue el runbook.
9. Pierde las depositions; es un entorno de pruebas.
10. `DOIMapping` o resolución por versión; si no, 404.

---

# 17. Glosario

| Término | Significado |
| --- | --- |
| **Action** | Acción reutilizable de GitHub Actions |
| **ADR** | Registro de decisión de arquitectura |
| **Alembic** | Herramienta de migraciones |
| **Badge** | Imagen SVG con datos del dataset |
| **BluePrint** | Grupo de rutas Flask |
| **CI** | Integración continua |
| **CD** | Despliegue continuo |
| **Concept DOI** | DOI estable del dataset completo |
| **Dataset** | Publicación con metadatos y archivos |
| **Deposition** | Borrador de publicación en Zenodo |
| **DOI** | Identificador permanente |
| **EGCFlow** | Flujo de ramas y revisión del equipo |
| **fakenodo** | Zenodo simulado |
| **GHCR** | GitHub Container Registry |
| **Hubfile** | Archivo de un dataset |
| **L1/L2/L3/L4** | Capas de validación |
| **Manifiesto** | `actionhub.yaml` |
| **Migración** | Cambio versionado del esquema |
| **ORM** | Mapeo objeto-relacional |
| **Render** | Plataforma de despliegue |
| **Smoke test** | Prueba rápida de que lo desplegado funciona |
| **STI** | Herencia de tabla única |
| **UVL** | Universal Variability Language |
| **WI** | Work item |
| **Workflow** | Automatización de GitHub Actions |

---

# 18. Referencia rápida

## 18.1. URLs

| URL | Qué es |
| --- | --- |
| <http://localhost> | App local |
| <http://localhost/explore> | Explorador |
| <http://localhost/health> | Health |
| <http://localhost/api/v1/datasets/> | API |
| <https://actionhub-staging.onrender.com> | Staging |
| <https://github.com/Action-Hub-EGC/actionhub> | Repo |
| <https://github.com/orgs/Action-Hub-EGC/projects/1> | Tablero |

## 18.2. Comandos

```bash
# Arrancar
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up -d --build

# Sembrar
docker compose -f docker/docker-compose.dev.yml exec web rosemary db:seed --reset -y

# Tests
docker compose -f docker/docker-compose.dev.yml exec web \
  pytest app/features/ --ignore-glob='*selenium*'

# Lint
docker compose -f docker/docker-compose.dev.yml exec web \
  ruff check app rosemary fakenodo
docker compose -f docker/docker-compose.dev.yml exec web \
  black --check app rosemary fakenodo

# Logs
docker compose -f docker/docker-compose.dev.yml logs -f web

# Parar
docker compose -f docker/docker-compose.dev.yml down

# Reset
docker compose -f docker/docker-compose.dev.yml down -v
```

## 18.3. Credenciales de demo

- Usuario: `user1@example.com`
- Contraseña: `1234`
- Usuario 2: `user2@example.com` / `1234`

## 18.4. Datos sembrados

- 4 datasets UVL.
- 6 workflows:
  - `secure-node-ci` (A)
  - `python-test-matrix` (B)
  - `docker-image-publish` (C)
  - `nightly-dependency-update` (D)
  - `issue-label-bot` (E)
  - `pr-preview-deploy` (F)

## 18.5. Archivos clave

| Archivo | Qué explica |
| --- | --- |
| `README.md` | Estado y arranque |
| `docs/arquitectura.md` | Arquitectura |
| `docs/api.md` | API |
| `docs/seguridad.md` | Security |
| `docs/deployment/staging.md` | CD |
| `docs/deployment/registry.md` | GHCR |
| `docs/adr/` | Decisiones |
| `docs/kanban/` | Tablero |
| `docs/defensa/` | Defensa |
| `app/features/dataset/models.py` | Modelo común |
| `app/features/workflow/models.py` | Modelo workflow |
| `app/features/workflow/package.py` | Paquete |
| `app/features/workflow/validation.py` | L1/L2 |
| `app/features/workflow/security.py` | L4 |
| `app/features/dataset/versioning.py` | Nueva versión |
| `app/features/dataset/services.py` | DOI y descargas |
| `app/features/explore/repositories.py` | Explorador |
| `app/features/metrics/services.py` | Contadores |
| `app/features/dataset/api.py` | API |

---

# 19. Apéndice: evidencias de cierre

| Evidencia | Dónde |
| --- | --- |
| Release M3 | `v0.3.0-m3` |
| CI de `main` | run `46702500497` |
| Security de `main` | run `46702500900` |
| CD staging | run `46695560091` |
| GHCR | run `46696872602` |
| Acta M3 | `docs/diario/ACTA-2026-12.md` |
| Release M4 | `v0.4.1-m4` |
| Defensa | 16/12/2026, A4.33 |

> Esta guía se actualiza con cada release. Si algo no coincide con el
> repositorio, manda el repositorio.

---

# Anexo A. Lectura guiada del código

Este anexo es para el día antes de la defensa: abre los archivos y sigue el
código. No hace falta memorizar cada línea; sí saber qué hace cada bloque y por
qué está ahí.

## A.1. `app/__init__.py` · arranque

**Qué mirar:**

```python
def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)
    ConfigManager(app).load_config(config_name=config_name)
    _apply_database_port(app)
    _apply_engine_options(app)
    app.config["DOMAIN"] = os.getenv("DOMAIN", "localhost")
    db.init_app(app)
    migrate.init_app(app, db)
    register_features(app, env=env)
    LoggingManager(app).setup_logging()
    ErrorHandlerManager(app).register_error_handlers()
    _setup_jinja_globals(app)
    return app
```

**Qué explicar:**

1. Flask no sabe nada del proyecto hasta que se configura.
2. `ConfigManager` carga el entorno (`development`, `testing`, `production`).
3. `_apply_database_port` permite que filess.io use un puerto distinto de 3306.
4. `_apply_engine_options` configura `pool_pre_ping` y `pool_recycle` para que
   MariaDB no cierre conexiones inactivas.
5. `db` y `migrate` se inicializan una sola vez.
6. `register_features` carga las features declaradas.
7. Jinja recibe `DOMAIN`, `APP_VERSION` y `endpoint_registered`.

**Pregunta típica:** «¿Por qué reexportas `db`?» Porque `splent_framework` usa su
propio singleton; si hubiera dos `SQLAlchemy()`, las consultas fallarían con
«app not registered with this instance».

## A.2. `app/feature_loader.py` · registro de features

**Qué mirar:**

```python
def register_features(app: Flask, env: str = "dev") -> None:
    declared = declared_features(env)
    for _, name, ispkg in pkgutil.iter_modules(features_pkg.__path__):
        if not ispkg:
            continue
        if declared and name not in declared:
            continue
        _inject_config(name, app)
        feature_module = importlib.import_module(f"app.features.{name}")
        _import_submodules(name)
        _call_init(feature_module, app)
        _register_blueprints(name, feature_module, app)
```

**Qué explicar:**

- `declared_features` lee `pyproject.toml`.
- `pkgutil.iter_modules` descubre carpetas.
- `_inject_config` permite que una feature modifique la config antes de cargar.
- `_import_submodules` importa `routes`, `models`, `hooks`, `signals`.
- `_call_init` ejecuta `init_feature(app)`.
- `_register_blueprints` registra los `Blueprint` sin duplicados.

**Pregunta típica:** «¿Qué pasa si una feature no está en `pyproject.toml`?» No
se carga. Eso permite tests con menos features y producción con `webhook`.

## A.3. `app/features/dataset/models.py` · `BaseDataset`

**Qué mirar:**

```python
class BaseDataset(db.Model):
    __tablename__ = "data_set"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    ds_meta_data_id = db.Column(db.Integer, db.ForeignKey("ds_meta_data.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    type = db.Column(db.String(20), nullable=False, default="uvl", server_default="uvl")

    __mapper_args__ = {"polymorphic_on": type, "polymorphic_identity": "base"}
```

**Qué explicar:**

- `type` es el discriminador.
- SQLAlchemy devuelve `UVLDataset` o `WorkflowDataset` según el valor.
- La tabla se llama `data_set` por compatibilidad.
- `latest_published_dataset_version` filtra por `doi`.
- `current_dataset_version` devuelve la última publicada o, si no hay, la última
  borrador. Eso evita que un borrador se filtre al público.

**Pregunta típica:** «¿Por qué no una tabla por tipo?» Porque el catálogo, los
autores, las métricas y el contador son comunes. Una tabla por tipo obligaría a
UNION y duplicaría lógica.

## A.4. `DatasetVersion` · la versión

**Qué mirar:**

```python
class DatasetVersion(db.Model):
    __tablename__ = "dataset_version"
    __table_args__ = (db.UniqueConstraint("dataset_id", "number", name="uq_dataset_version_number"),)
    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey("data_set.id"), nullable=False)
    number = db.Column(db.Integer, nullable=False)
    deposition_id = db.Column(db.Integer)
    doi = db.Column(db.String(120))
    change_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    published_at = db.Column(db.DateTime)
```

**Qué explicar:**

- `number` es 1, 2, 3…
- `doi` nulo significa borrador.
- `is_published()` devuelve `doi is not None`.
- `files()` delega en `WorkflowVersion` o en los `FeatureModel`.
- `unique(dataset_id, number)` impide duplicar versiones.

**Pregunta típica:** «¿Cómo sabes si una versión es borrador?» Porque no tiene
DOI. No hace falta un campo extra.

## A.5. `WorkflowDatasetService.upload_package` · subida

**Qué mirar:**

```python
def upload_package(self, file_storage, current_user):
    data = file_storage.read() if file_storage else b""
    result = PackageValidator().validate_zip(data)
    if not result.valid:
        return None, result.issues
    try:
        dataset = self.store_package(result, current_user)
    except Exception as exc:
        logger.exception("Could not persist workflow package: %s", exc)
        return None, [PackageIssue("No se pudo guardar el paquete...")]
    return dataset, []
```

**Qué explicar:**

1. Lee el ZIP en memoria.
2. Valida **antes** de tocar la base de datos.
3. Si falla, devuelve issues y no crea nada.
4. Si pasa, `store_package` crea metadatos, dataset, versión, workflow version y
   hubfiles.
5. Si la persistencia falla, hace rollback y borra la carpeta.

**Pregunta típica:** «¿Qué pasa si falla a mitad?» No queda un dataset a medias:
la transacción se revierte y se borra el directorio de la versión.

## A.6. `PackageValidator.validate_zip` · el paquete

**Qué mirar:**

```python
REQUIRED_FILES = {"actionhub.yaml", "workflow.yml", "README.md", "LICENSE"}
MAX_PACKAGE_BYTES = 10 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 20 * 1024 * 1024
MAX_FILES = 100
```

**Qué explicar:**

- Límite de 10 MB comprimido y 20 MB descomprimido.
- Máximo 100 archivos.
- Rutas absolutas, `..`, enlaces simbólicos y duplicados se rechazan.
- Se permite una carpeta raíz común y se elimina.
- Se validan `README.md` y `LICENSE` como UTF-8 no vacíos.
- El manifiesto pasa L1 y JSON Schema.
- `workflow.yml` pasa L1 y L2.

**Pregunta típica:** «¿Por qué vendoreáis el esquema?» Para que la validación sea
determinista y no dependa de la red ni de la versión de SchemaStore.

## A.7. `L4SecurityEvaluator.evaluate` · la nota

**Qué mirar:**

```python
findings.extend(self._check_sec01(jobs))
findings.extend(self._check_sec02(document, jobs))
findings.extend(self._check_sec03(document, jobs))
findings.extend(self._check_sec04(document, jobs))
total_penalty = sum(finding.penalty for finding in findings)
score = max(0, 100 - total_penalty)
return SecurityReport(score=score, grade=grade_for_score(score), findings=findings)
```

**Qué explicar:**

- Cada regla devuelve una lista de hallazgos con penalización.
- SEC-01 tiene tope de 45.
- SEC-02 y SEC-03 se aplican una vez.
- SEC-04 se aplica por aparición.
- El score nunca baja de 0.
- La nota se mapea con `GRADE_BANDS`.

**Pregunta típica:** «¿Por qué SEC-01 tiene tope?» Para que un workflow con
muchas acciones sin fijar no baje automáticamente a F por acumulación; el resto
de reglas también influyen.

## A.8. `NewVersionService.start` · borrador

**Qué mirar:**

```python
previous = dataset.latest_published_dataset_version()
if previous is None:
    raise VersionError("Solo se puede crear una versión nueva de un dataset publicado.")
existing = self.draft_for(dataset)
if existing is not None:
    return existing
draft = DatasetVersion(
    dataset_id=dataset.id,
    number=dataset.latest_dataset_version().number + 1,
    change_note=change_note,
    created_at=datetime.utcnow(),
)
```

**Qué explicar:**

- Solo se versiona lo publicado.
- Solo puede haber un borrador.
- Se copian archivos y contenido específico.
- La copia se hace en `uploads/.../v<n>/`.
- Si falla, rollback y borrado de la carpeta.

**Pregunta típica:** «¿Se copia la deposition?» No. La deposition se crea al
publicar, llamando a `actions/newversion` de la anterior.

## A.9. `NewVersionService.publish` · publicación

**Qué mirar:**

```python
if sorted(file.checksum for file in files) == sorted(file.checksum for file in previous.files()):
    raise VersionError("La versión nueva no cambia ningún archivo respecto a la anterior.")
...
if not version.deposition_id:
    version.deposition_id = self.zenodo.new_version(previous.deposition_id)
    db.session.commit()
...
self.zenodo.publish_deposition(deposition_id)
published = self.zenodo.get_deposition(deposition_id)
doi = published.get("doi")
```

**Qué explicar:**

- Se exige un cambio real.
- Se guarda `deposition_id` antes de subir, para reintentar sin duplicar.
- Si la deposition ya está publicada, `_already_published` evita volver a subir.
- El DOI se guarda en `DatasetVersion` y en `DSMetaData`.
- El Concept DOI se conserva.

**Pregunta típica:** «¿Qué pasa si Zenodo publica y luego falla la respuesta?» El
reintento lee la deposition y ve `state == "done"`, así que no vuelve a subir
archivos.

## A.10. `DOIResolutionService.resolve` · resolver un DOI

**Qué mirar:**

```python
version = self.version_repository.get_by_doi(doi)
if version is not None:
    return ResolvedDOI(dataset=version.dataset, version=version)

metadata = self.dsmetadata_repository.filter_by_concept_doi(doi)
if metadata is not None:
    latest = metadata.data_set.latest_published_dataset_version()
    return ResolvedDOI(dataset=metadata.data_set, version=latest, is_concept=True)

metadata = self.dsmetadata_repository.filter_by_doi(doi)
...
```

**Qué explicar:**

1. DOI de versión → versión exacta.
2. Concept DOI → última publicada.
3. DOI de dataset sin versiones → dataset.
4. `DOIMapping` se consulta antes en la ruta y redirige.

**Pregunta típica:** «¿Por qué no guardas cada DOI antiguo en `DOIMapping`?» Porque
la versión ya tiene su DOI; `DOIMapping` solo es para enlaces históricos que
cambian.

## A.11. `DatasetCounterService.counts` · contadores

**Qué mirar:**

```python
def counts_for_many(self, dataset_ids):
    ids = list(dict.fromkeys(dataset_ids))
    found = self.repository.counts(ids) if ids else {}
    return {
        dataset_id: {
            "downloads": int(found.get(dataset_id, {}).get("downloads", 0)),
            "views": int(found.get(dataset_id, {}).get("views", 0)),
        }
        for dataset_id in ids
    }
```

**Qué explicar:**

- Una sola consulta para varios datasets.
- Todos los ids aparecen, con ceros si no hay actividad.
- La ficha, el explorador y la API usan el mismo servicio.
- La deduplicación está en la tabla, no en Python.

**Pregunta típica:** «¿Cómo evitas contar dos veces?» Índice único por
`(user_key, dataset_id, cookie)`. `user_key` usa `COALESCE(user_id, 0)` para
anónimos.

## A.12. `CD_staging.yml` · el despliegue

**Qué mirar:**

```yaml
on:
  push:
    branches: [trunk]
...
run_id=$(gh run list --workflow CI_pipeline.yml --branch "$GITHUB_REF_NAME" --commit "$SHA" ...)
gh run watch "$run_id" --interval 30 --exit-status
...
curl -fsS -X POST ... "${hook}${separator}ref=${SHA}"
...
commit=$(curl -sS "$url" | jq -r '.commit // empty')
if [ "$commit" = "$SHA" ]; then ...
```

**Qué explicar:**

1. El CD espera al CI del mismo commit.
2. Render recibe `ref=<sha>` para construir ese commit exacto.
3. `/health` devuelve el commit y el estado de la BD.
4. El smoke comprueba páginas públicas.
5. Si falta configuración, avisa y no falla.

**Pregunta típica:** «¿Por qué no despliegas en cada push a `main`?» Porque
`main` es release; staging sigue a `trunk`, que es integración.

## A.13. Tests · cómo se leen

**Qué mirar:**

```python
def test_api_includes_the_counts_of_each_dataset(test_client, monkeypatch, tmp_path):
    monkeypatch.setenv("WORKING_DIR", str(tmp_path))
    user_id = _signup(test_client)
    with test_client.application.app_context():
        downloaded = _make_dataset(user_id, title="Downloaded", doi="10.1234/downloaded").id
        untouched = _make_dataset(user_id, title="Untouched").id
    test_client.get(f"/dataset/download/{downloaded}")
    listing = test_client.get("/api/v1/datasets/").get_json()["items"]
    counts = {item["dataset_id"]: item["counts"] for item in listing}
    assert counts == {
        downloaded: {"downloads": 1, "views": 0},
        untouched: {"downloads": 0, "views": 0},
    }
```

**Qué explicar:**

- `test_client` simula el navegador.
- `app_context` permite usar la base de datos.
- `_signup` y `_make_dataset` son helpers.
- Se comprueba el efecto observable, no la implementación.
- `tmp_path` evita escribir en el repo.

**Pregunta típica:** «¿Por qué no mockeáis la base de datos?» Porque los tests de
integración deben probar la consulta real; los unitarios sí usan mocks.

## A.14. Ejercicio final: sigue una petición

Abre `app/features/workflow/routes.py` y sigue:

```text
GET /workflow/1
  → detail()
  → workflow_service.get_or_404(1)
  → view_record_service.create_cookie()
  → counter_service.counts(1)
  → render_template("workflow/detail.html")
```

Después abre `app/features/workflow/templates/workflow/detail.html` y localiza:

- título;
- nota;
- metadatos;
- historial;
- botón de publicación;
- descarga.

Si puedes explicar ese recorrido sin mirar, ya sabes defender la feature.

## A.15. Preguntas de código que pueden caer

1. ¿Dónde se registra una ruta?
2. ¿Dónde se valida el ZIP?
3. ¿Dónde se calcula la nota?
4. ¿Dónde se crea la versión?
5. ¿Dónde se resuelve el DOI?
6. ¿Dónde se cuenta una descarga?
7. ¿Dónde se genera el badge?
8. ¿Dónde se carga una feature?
9. ¿Dónde se configura el pool?
10. ¿Dónde se comprueba el commit de Render?

Respuestas:

1. `@bp.route` en `routes.py`.
2. `workflow/package.py`.
3. `workflow/security.py`.
4. `dataset/versioning.py`.
5. `dataset/services.py`.
6. `dataset/services.py` y `metrics/repositories.py`.
7. `dataset/badge.py`.
8. `feature_loader.py`.
9. `app/__init__.py`.
10. `public/routes.py` (`/health`) y `CD_staging.yml`.
