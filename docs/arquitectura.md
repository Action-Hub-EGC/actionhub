# Arquitectura de ActionHub

Este documento explica cómo está construido ActionHub y por qué. Está pensado
para que cualquier persona del equipo pueda defender una decisión técnica sin
haber escrito el código. La guía de estudio amplía cada apartado en
[`docs/defensa/guia-estudio-actionhub.md`](defensa/guia-estudio-actionhub.md).

## 1. Resumen

ActionHub es una aplicación **Flask monolítica modular** que publica datasets de
dos tipos:

- modelos de características **UVL**, heredados de UVLHub;
- **workflows de GitHub Actions**, empaquetados en ZIP y validados.

La aplicación usa **MariaDB**, **SQLAlchemy**, plantillas **Jinja**, **Docker
Compose** y **GitHub Actions**. Se despliega en **Render** y publica su imagen en
**GHCR**. **fakenodo** es el único servicio separado: simula la API de
depositions de Zenodo para desarrollo, tests y demo.

```mermaid
flowchart LR
    U[Usuario] -->|HTTPS| N[nginx / Render]
    N --> G[gunicorn]
    G --> F[Flask ActionHub]
    F --> DB[(MariaDB)]
    F --> FS[(uploads/)]
    F -->|ZENODO_API_URL| Z[fakenodo]
    F -->|GitHub API| GH[GitHub]
    C[GitHub Actions] -->|CI| F
    C -->|CD staging| R[Render]
    C -->|release| H[GHCR]
```

## 2. Restricciones y principios

| Restricción | Consecuencia |
| --- | --- |
| Proyecto de 3 meses, 6 personas, docencia | Priorizar claridad y reutilización sobre microservicios |
| Fork de UVLHub | Mantener compatibilidad con UVL y con el framework Splent |
| Zenodo real no disponible en CI | fakenodo como servicio HTTP independiente |
| Render gratuito | Un worker de gunicorn, pool de 2+1 conexiones, cold starts |
| EGCFlow 0 PR | Ramas cortas, revisión en issue y merge `--ff-only` |
| Cobertura mínima 90 % | Tests junto a la feature y omisión de tests en el cálculo |

Principios:

1. **Una feature, una carpeta.** Rutas, modelos, servicios, formularios,
   plantillas y tests viven juntos.
2. **El núcleo no conoce los tipos.** `view_dataset.html` incluye bloques
   registrados; el explorador aplica filtros registrados.
3. **La lógica no vive en la ruta.** Las rutas orquestan; los servicios deciden;
   los repositorios consultan.
4. **Nada se escribe antes de validar.** Un paquete de workflow se inspecciona
   entero antes de crear filas.
5. **Lo publicado es inmutable.** Una versión publicada no se modifica; se crea
   otra.
6. **La calidad se demuestra.** CI, Security, cobertura, smoke y trazabilidad.

## 3. Vista de contenedores

| Contenedor | Responsabilidad | Tecnología |
| --- | --- | --- |
| `web` | Aplicación Flask | Python 3.13, Flask, gunicorn |
| `nginx_web_server_container` | Proxy inverso y estáticos | nginx |
| `mariadb` | Base de datos | MariaDB 12 en CI, 11.6 en staging |
| `fakenodo` | API Zenodo simulada | Flask, SQLite |
| `selenium` | Navegador para E2E | Selenium Grid |
| `locust` | Carga | Locust |
| Render `actionhub-staging` | Web de staging | Docker `Dockerfile.render` |
| Render `actionhub-fakenodo-staging` | fakenodo de staging | Docker `Dockerfile.fakenodo` |
| GHCR | Imagen de producción | `Dockerfile.prod` |

En local, `docker/docker-compose.dev.yml` levanta web, nginx, MariaDB, fakenodo
y, según el perfil, Selenium/Locust. En producción, Render construye la imagen y
la base de datos está en filess.io.

## 4. Vista de código

```text
app/
  __init__.py            create_app, configuración, migraciones, Jinja
  feature_loader.py       carga declarativa de features y blueprints
  features/
    auth/                 registro, login, logout, User
    public/               portada y /health
    dataset/              BaseDataset, UVLDataset, DatasetVersion, DOI, badge,
                          nueva versión, descarga, API
    hubfile/              Hubfile, descarga y visualización de archivos
    featuremodel/         FeatureModel, FMMetaData, métricas UVL
    flamapy/              validación y exportación UVL
    explore/              buscador, filtros comunes y por tipo
    workflow/             WorkflowDataset, WorkflowVersion, paquete,
                          validación L1/L2/L4, publicación, descarga
    zenodo/               cliente de la API de Zenodo/fakenodo
    metrics/              contadores, panel de propietario, agregaciones
    profile/              perfil y resumen
    team/                 página del equipo
    webhook/              despliegue por webhook (opcional)
  templates/              layout y plantillas comunes
fakenodo/                 servicio Zenodo simulado
rosemary/                 CLI de features, seeders, tests y Locust
docker/                   compose, Dockerfiles y entrypoints
migrations/               Alembic 001–006
scripts/                  espera de BD, smoke, SSL, utilidades
tests/                    pruebas transversales
.github/workflows/        CI, Security, CD staging, GHCR, E2E, Load,
                          Branch Traceability
docs/                     documentación del equipo
```

### 4.1. Capas

```mermaid
flowchart TB
    R[Routes / Blueprints] --> S[Services]
    R --> F[Forms]
    R --> T[Templates]
    S --> Rep[Repositories]
    Rep --> M[Models / SQLAlchemy]
    S --> X[Servicios externos: Zenodo, fakenodo]
    M --> DB[(MariaDB)]
```

- **Routes** validan la petición, comprueban permisos y eligen plantilla o JSON.
- **Forms** validan entrada de usuario con WTForms.
- **Services** orquestan casos de uso y transacciones.
- **Repositories** encapsulan consultas y operaciones de persistencia.
- **Models** definen el esquema y las relaciones.
- **Templates** solo presentan; no consultan la base de datos.

No todas las features usan todas las capas: una feature pequeña puede tener solo
rutas y modelos. La regla es no meter lógica de negocio compleja en la ruta.

### 4.2. Arranque

1. `app/__init__.py` crea `Flask(__name__)`.
2. `ConfigManager` carga la configuración según `FLASK_ENV`.
3. Se corrige `MARIADB_PORT` y se configuran opciones de pool.
4. `db.init_app(app)` y `migrate.init_app(app, db)`.
5. `register_features(app, env)` carga las features declaradas.
6. Se instalan logging, manejadores de error y globales de Jinja.
7. `app` queda disponible para `flask run`, gunicorn y rosemary.

### 4.3. Carga de features

`app/feature_loader.py`:

1. lee `[tool.splent].features` y `features_<env>` de `pyproject.toml`;
2. para cada feature, importa `config` y ejecuta `inject_config(app)`;
3. importa `routes`, `models`, `hooks` y `signals`;
4. ejecuta `init_feature(app)` si existe;
5. registra todos los `Blueprint` encontrados, sin duplicados.

Esto permite que un test cargue solo las features necesarias y que producción
añada `webhook` sin cargarlo en desarrollo.

### 4.4. Registros de extensión

- **Bloques de dataset:** `register_dataset_block(type, template)`. La ficha
  común recorre `blocks_for(dataset.type)` y hace `{% include block %}`.
- **Filtros de explorador:** `register_explore_filter(type, filter)`. El
  repositorio aplica solo los filtros con valor y el formulario los pinta desde
  el mismo registro.
- **Navegación:** `get_nav_items` del framework; cada feature puede aportar
  entradas.

## 5. Modelo de datos

```mermaid
erDiagram
    USER ||--o{ DATA_SET : owns
    USER ||--|| USER_PROFILE : has
    DATA_SET ||--|| DS_META_DATA : has
    DS_META_DATA ||--o{ AUTHOR : has
    DS_META_DATA ||--o| DS_METRICS : has
    DATA_SET ||--o{ DATASET_VERSION : has
    DATASET_VERSION ||--o{ FEATURE_MODEL : contains
    DATASET_VERSION ||--o| WORKFLOW_VERSION : contains
    FEATURE_MODEL ||--o{ HUBFILE : has
    WORKFLOW_VERSION ||--o{ HUBFILE : has
    DATA_SET ||--o{ DS_DOWNLOAD_RECORD : counts
    DATA_SET ||--o{ DS_VIEW_RECORD : counts
    DS_META_DATA ||--o{ DOI_MAPPING : maps
```

Puntos clave:

- `data_set` es la tabla común; `type` distingue `uvl` y `workflow`.
- `DatasetVersion` guarda el DOI y la deposition de cada publicación.
- `DSMetaData` guarda el **último** DOI publicado y el Concept DOI.
- `DOIMapping` redirige DOI antiguos que hayan cambiado.
- `DSDownloadRecord` y `DSViewRecord` deduplican por usuario/anónimo, dataset y
  cookie.
- `Hubfile` guarda nombre, checksum MD5 (integridad, no seguridad) y tamaño.

El detalle de tablas, campos y migraciones está en
[`docs/dominio/versioning-design.md`](dominio/versioning-design.md) y en
[`docs/dominio/dataset-types.md`](dominio/dataset-types.md).

## 6. Flujos principales

### 6.1. Subida de un workflow

```mermaid
sequenceDiagram
    actor U as Usuario
    participant W as Flask /workflow/upload
    participant P as PackageValidator
    participant S as WorkflowDatasetService
    participant DB as MariaDB
    U->>W: POST ZIP
    W->>P: validate_zip(bytes)
    P-->>W: manifest + files + workflow.yml
    W->>S: upload_package(...)
    S->>S: L4SecurityEvaluator
    S->>DB: DSMetaData, WorkflowDataset, DatasetVersion v1,
    S->>DB: WorkflowVersion, Hubfile
    S-->>W: dataset
    W-->>U: 302 /workflow/<id>
```

Si algo falla antes de persistir, no queda nada. Si falla al escribir, se hace
rollback y se borra la carpeta de la versión.

### 6.2. Publicación con DOI

1. El propietario pulsa **Publicar con DOI**.
2. `WorkflowPublicationService.publish` comprueba estado `validated` y archivos.
3. Crea deposition en fakenodo/Zenodo.
4. Sube los archivos (las rutas con `/` se codifican como `__`).
5. Publica la deposition y lee el DOI.
6. Guarda DOI y deposition en `DSMetaData` y en `DatasetVersion`.
7. Pasa el workflow a `published`.

Si falla, el workflow sigue `validated` y se puede reintentar.

### 6.3. Nueva versión

1. El propietario abre `/dataset/<id>/new-version`.
2. `NewVersionService.start` crea `DatasetVersion(n+1)` y copia archivos.
3. Añadir, reemplazar o quitar archivos solo toca el borrador.
4. `publish` valida el borrador, llama a `newversion` de la deposition anterior,
   espeja archivos, publica y guarda el DOI nuevo.
5. La versión anterior no se toca.
6. El Concept DOI sigue apuntando a la última publicada.

### 6.4. Resolución de DOI

`DOIResolutionService.resolve` busca en este orden:

1. `DatasetVersion.doi` → versión exacta;
2. `DSMetaData.concept_doi` → última publicada;
3. `DSMetaData.dataset_doi` → datasets sin versiones.

`DOIMapping` se consulta antes y redirige si existe.

### 6.5. Descarga y contador

- La descarga sirve la última versión publicada o, si no hay, la última.
- `?version=<n>` o `/v/<n>` sirve una versión concreta.
- Una descarga de versión antigua **no** cuenta como descarga de la última.
- El contador es único por usuario/anónimo + dataset + cookie.
- La cookie `download_cookie` dura dos años.
- El contador se lee desde `DatasetCounterService`, la misma fuente para ficha,
  explorador, API y badge.

### 6.6. Explorador

- Consulta `BaseDataset`, no `UVLDataset`.
- Hace outer joins a autores, feature models, metadatos UVL y workflow versions.
- Solo muestra datasets con DOI (publicados).
- La búsqueda normaliza con `unidecode`, elimina puntuación y busca por palabras.
- Los filtros específicos se aplican solo si el parámetro tiene valor.
- Los resultados se deduplican con `distinct()`.

### 6.7. Badge

- `GET /doi/<doi>/badge.svg`.
- Genera SVG con la nota A–F del workflow o un badge neutro si no aplica.
- Cachea 300 segundos (`BADGE_MAX_AGE`).
- La caja **Embed badge** copia Markdown y HTML.

### 6.8. Métricas

- `DatasetCounterService` agrega descargas y visitas por dataset.
- `MetricsService` agrega catálogo y actividad por propietario.
- `owner_activity_by_month` rellena meses sin actividad con ceros.
- El panel `/profile/summary` muestra totales, tabla y gráfico.
- La API `/api/v1/datasets/<id>/stats` devuelve totales y serie mensual.

## 7. Validación y seguridad

| Capa | Archivo | Bloqueante | Salida |
| --- | --- | --- | --- |
| L1 | `workflow/validation.py` | Sí | `ValidationResult` con línea/columna |
| L2 | `workflow/validation.py` | Sí | Errores de esquema con campo |
| L3 | no implementada | No | Fuera de alcance |
| L4 | `workflow/security.py` | No | `SecurityReport` con score, grade y hallazgos |

Reglas L4:

- **SEC-01:** acciones externas fijadas por SHA completo; `-15` por acción, tope
  `-45`. Acciones locales `./` exentas.
- **SEC-02:** `permissions` explícitos; `-10` una vez.
- **SEC-03:** no `write-all`; `-10` una vez.
- **SEC-04:** no `pull_request_target` + checkout del head; `-25` por aparición.

Nota: `100 - penalizaciones`, con suelo 0. Bandas A 90–100, B 80–89, C 70–79,
D 60–69, E 50–59, F 0–49.

El análisis de seguridad del propio proyecto (bandit, pip-audit, Trivy, CodeQL)
está en [`docs/seguridad.md`](seguridad.md). Los workflows propios fijan las
acciones por SHA para predicar con el ejemplo.

## 8. Calidad y pruebas

| Nivel | Herramienta | Dónde | Cuándo |
| --- | --- | --- | --- |
| Unitario | pytest | `app/features/*/tests` | Cada push |
| Integración | pytest + Flask test client | `app/features/*/tests` | Cada push |
| Contrato fakenodo | pytest | `app/features/zenodo/tests` | Cada push |
| E2E | Selenium Grid | `app/features/**/*selenium*` | Semanal/manual |
| Carga | Locust | `explore/tests/locustfile.py` | Semanal/manual |
| Seguridad | bandit, pip-audit, Trivy, CodeQL | CI Security | Cada push y semanal |
| Smoke | `scripts/smoke_test.sh` | Staging | Cada CD |

Marcadores: `unit`, `repository`, `service`, `integration`, `e2e`, `load`.

La cobertura se calcula sobre `app` y `fakenodo`, omite tests y exige 90 %.

## 9. CI/CD

```mermaid
flowchart LR
    B[Push a feature] --> BT[Branch Traceability]
    B --> CI[CI pipeline]
    B --> SEC[Security]
    T[Push a trunk] --> CI2[CI pipeline]
    T --> CD[CD staging]
    CD -->|espera CI del SHA| R[Render]
    R --> H[/health/]
    H --> S[Smoke test]
    REL[Release publicada] --> G[GHCR]
    G -->|gate CI + Security| IMG[Imagen :tag y :latest]
```

| Workflow | Trigger | Qué hace |
| --- | --- | --- |
| `CI_pipeline.yml` | push a cualquier rama | Commits, lint, tests, cobertura, fakenodo, build |
| `CI_security.yml` | push y lunes 06:00 | bandit, pip-audit, Trivy repo/imagen, CodeQL |
| `CI_branch.yml` | push a ramas que no son trunk/main | Nombre `feature/<issue>-<slug>` y commits `(#issue)` |
| `CD_staging.yml` | push a trunk y manual | Espera CI, despliega Render con `ref=<sha>`, `/health`, smoke |
| `CD_registry.yml` | release publicada | Gate CI/Security y push a GHCR |
| `CI_e2e.yml` | manual y lunes 03:00 | Stack completo + Selenium |
| `CI_load.yml` | manual y lunes 04:00 | Stack completo + Locust 1 minuto |

El CD de staging escucha `push` y no `workflow_run` porque GitHub solo dispara
`workflow_run` con workflows de la rama por defecto (`main`).

## 10. Despliegue

### Local

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up --build
```

Abre `http://localhost`. El entrypoint espera la base de datos, aplica
migraciones y siembra datos si hace falta.

### Staging

- Render Web Service `actionhub-staging`.
- Base de datos MariaDB en filess.io (5 conexiones máximo).
- Un worker de gunicorn, pool 2+1, `pool_pre_ping`, reciclado 280 s.
- `/health` devuelve commit, estado de BD y `no-store`.
- fakenodo en otro servicio; su disco es efímero.

### Producción

- Imagen de GHCR `ghcr.io/action-hub-egc/actionhub:<tag>`.
- `Dockerfile.prod` multi-stage; usuario root por limitaciones de volúmenes
  (documentado como pendiente).
- La release solo publica si CI y Security están verdes para el mismo commit.

## 11. Decisiones y trade-offs

| Decisión | Ventaja | Coste |
| --- | --- | --- |
| Monolito modular | Simple de desplegar y depurar | Menos aislamiento que microservicios |
| Herencia de tabla única | Catálogo y contador comunes | Tabla con columnas de dos dominios |
| fakenodo separado | Contrato HTTP realista | Otro servicio que mantener |
| L4 no bloqueante | No impide publicar | No garantiza seguridad |
| Render gratuito | Coste cero | Cold starts, 5 conexiones, disco efímero |
| GHCR | Sin secretos externos | Paquete privado por defecto |
| EGCFlow 0 PR | Menos burocracia | La revisión depende de la disciplina |

## 12. Limitaciones conocidas

1. **L3 no implementada.** `actionlint` queda fuera de M3.
2. **L4 es heurística.** No detecta todos los patrones inseguros; SEC-04 solo
   mira `actions/checkout`, no comandos `run`.
3. **fakenodo no es Zenodo.** El contrato es compatible, pero no idéntico.
4. **Render gratuito.** Cold start y disco efímero.
5. **GHCR puede estar privado.** Hay que autenticar o cambiar visibilidad.
6. **Dependencias de test en producción.** `selenium-wire` entra en la imagen;
   está documentado como pendiente.
7. **Usuario root en producción.** Documentado en `.trivyignore`.
8. **E2E/Load no bloquean cada push.** Se ejecutan semanalmente/manualmente.

Estas limitaciones no se ocultan: se documentan y se justifican. Un tribunal
premia más una limitación conocida que una promesa imposible.

## 13. Mapa de archivos clave

| Si quieres entender… | Lee… |
| --- | --- |
| Arranque y configuración | `app/__init__.py` |
| Carga de features | `app/feature_loader.py` |
| Modelo común | `app/features/dataset/models.py` |
| Modelo workflow | `app/features/workflow/models.py` |
| Validación L1/L2 | `app/features/workflow/validation.py` |
| Seguridad L4 | `app/features/workflow/security.py` |
| Paquete ZIP | `app/features/workflow/package.py` |
| Publicación | `app/features/workflow/lifecycle.py` |
| Nueva versión | `app/features/dataset/versioning.py` |
| DOI | `app/features/dataset/services.py` |
| Explorador | `app/features/explore/repositories.py` |
| Contadores | `app/features/metrics/services.py` |
| API | `app/features/dataset/api.py` |
| CI | `.github/workflows/CI_pipeline.yml` |
| CD staging | `.github/workflows/CD_staging.yml` |
| Release/GHCR | `.github/workflows/CD_registry.yml` |
| Seguridad del proyecto | `docs/seguridad.md` |
| Despliegue | `docs/deployment/staging.md` |
