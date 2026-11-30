# Despliegue a staging

Staging es un entorno accesible que siempre ejecuta lo último de `trunk`. Cada push a `trunk` con el CI en verde se despliega solo y pasa un smoke test. Work item: [#74](https://github.com/Action-Hub-EGC/actionhub/issues/74).

**URL:** <https://actionhub-staging.onrender.com> · fakenodo: <https://actionhub-fakenodo-staging.onrender.com>

| Pieza | Dónde | Qué es |
| --- | --- | --- |
| Aplicación | Render, Web Service `actionhub-staging` | Imagen [`docker/images/Dockerfile.render`](../../docker/images/Dockerfile.render) |
| fakenodo | Render, Web Service `actionhub-fakenodo-staging` | Imagen [`docker/images/Dockerfile.fakenodo`](../../docker/images/Dockerfile.fakenodo): Zenodo simulado |
| Base de datos | filess.io | MariaDB 11.6, plan gratuito, como mucho 5 conexiones (`max_user_connections`) |
| CD | GitHub Actions | [`.github/workflows/CD_staging.yml`](../../.github/workflows/CD_staging.yml) |
| Smoke test | Repositorio | [`scripts/smoke_test.sh`](../../scripts/smoke_test.sh) |

Render no ofrece MariaDB, así que la base de datos va aparte en filess.io. Los nombres de los servicios son los que se usan en staging. Si un servicio se recrea con otro nombre, cambia su URL y hay que actualizarla aquí, en el README y en GitHub.

## Cómo funciona el CD

1. Un push a `trunk` lanza `CD staging`. El workflow espera a que el `CI pipeline` del mismo commit termine. Si el CI no acaba en verde, no se despliega.
2. Llama al Deploy Hook de Render de la aplicación con `ref=<sha>`, de modo que Render construye ese commit exacto. Si existe el secreto de fakenodo, también llama a su hook.
3. Espera hasta 15 minutos a que `GET /health` de staging devuelva ese commit. Render lo expone en `RENDER_GIT_COMMIT`.
4. Ejecuta `scripts/smoke_test.sh` contra staging.
5. Deja en el resumen de la ejecución (pestaña *Summary*) la URL, el commit y la salida del smoke. Ese es el enlace de evidencia que se pega en la issue.

Si falta `RENDER_DEPLOY_HOOK_STAGING` o `STAGING_URL`, el job termina con un aviso «Staging not configured» y no falla.

El workflow escucha `push` y no `workflow_run` porque GitHub solo dispara `workflow_run` con ficheros de la rama por defecto del repositorio, que es `main`. Un push, en cambio, ejecuta el fichero del propio commit, así que el CD funciona en cuanto llega a `trunk`.

`CD_staging.yml` es el único CD que despliega en Render. El antiguo `CD_webhook.yml` se eliminó porque escuchaba un workflow llamado «Pytest» que ya no existe y dependía de secretos que nunca se configuraron.

### `/health`

```json
{"commit": "9685366…", "db": "ok", "status": "ok"}
```

- `commit`: el commit desplegado (`RENDER_GIT_COMMIT`), o `null` fuera de Render.
- `db`: resultado de un `SELECT 1`. Si la base de datos no responde, la ruta devuelve **503** con `"db": "error"` y `"status": "error"`.

Es pública, no usa plantillas ni sesión y no se cachea. La usan el CD, el smoke test y el health check de Render.

## 1. Base de datos en filess.io

1. Crea una cuenta en [filess.io](https://filess.io) y una base de datos **MariaDB** (11.6), en la región más cercana a la de Render (por ejemplo, Frankfurt).
2. En el panel de la base de datos, apunta los datos de conexión: host (`xxxxxx.h.filess.io`), puerto, nombre de la base de datos, usuario y contraseña. El puerto **no** es el 3306: usa el que indique el panel.
3. Déjala vacía. En el primer arranque, `render_entrypoint.sh` espera a la base de datos y aplica todas las migraciones.

Límite de conexiones: el plan gratuito admite 5 a la vez. La aplicación usa un worker de gunicorn con un pool de 2 conexiones más 1 de desborde (`DB_POOL_SIZE=2`, `DB_MAX_OVERFLOW=1`), es decir, 3 como mucho. Durante un despliegue, la instancia nueva aplica las migraciones mientras la antigua sigue sirviendo, y el total se queda en 5. No dejes un cliente SQL conectado mientras se despliega. Además, filess.io corta las conexiones inactivas, y por eso la aplicación hace `pool_pre_ping` y recicla las conexiones cada 280 s.

## 2. fakenodo en Render

En [dashboard.render.com](https://dashboard.render.com): **New → Web Service**.

| Campo | Valor |
| --- | --- |
| Source | Repositorio `Action-Hub-EGC/actionhub` |
| Name | `actionhub-fakenodo-staging` |
| Branch | `trunk` |
| Language | `Docker` |
| Root Directory | vacío |
| Dockerfile Path | `./docker/images/Dockerfile.fakenodo` |
| Docker Build Context Directory | `.` |
| Instance Type | Free |
| Health Check Path | `/health` (en *Advanced*). fakenodo ya tiene esta ruta, así que se puede poner desde el principio. |
| Auto-Deploy | **Off** (en *Advanced*, o luego en *Settings → Build & Deploy*) |

Variables de entorno: ninguna. `PORT` no hace falta: Render inyecta `PORT=10000` y fakenodo escucha en él. Fuera de Render, sin `PORT`, escucha en el 8000.

fakenodo guarda las depositions en `/data/fakenodo.sqlite3`. En Render el disco es efímero, así que las depositions se pierden en cada despliegue o reinicio, y también cuando el servicio se duerme. Para staging basta.

Al terminar, apunta su URL pública (`https://actionhub-fakenodo-staging.onrender.com`) y comprueba que `/health` devuelve `{"status":"ok"}`.

## 3. Aplicación en Render

**New → Web Service** de nuevo:

| Campo | Valor |
| --- | --- |
| Source | Repositorio `Action-Hub-EGC/actionhub` |
| Name | `actionhub-staging` |
| Branch | `trunk` |
| Language | `Docker` |
| Root Directory | vacío |
| Dockerfile Path | `./docker/images/Dockerfile.render` |
| Docker Build Context Directory | `.` |
| Instance Type | Free |
| Health Check Path | `/health`, **solo cuando `/health` esté en `trunk`** (ver la nota de abajo) |
| Auto-Deploy | **Off**: el CD despliega con el Deploy Hook |

**Health Check Path y `/health`.** Render no da por bueno un despliegue hasta que el health check contesta 2xx. Si se configura `/health` mientras `trunk` todavía no tiene esa ruta, la aplicación devuelve 404 y todos los despliegues fallan. Deja el campo vacío hasta que el cambio de `/health` esté integrado en `trunk` y desplegado, y ponlo después en *Settings → Health Check Path*.

Variables de entorno. Las de [`.env.docker.production.example`](../../.env.docker.production.example) más las de Render:

| Variable | Valor de ejemplo | Notas |
| --- | --- | --- |
| `FLASK_APP_NAME` | `ActionHub` | |
| `FLASK_ENV` | `production` | |
| `DOMAIN` | `actionhub-staging.onrender.com` | Sin `https://`. Se usa para los enlaces absolutos (DOI, badges). |
| `PREFERRED_URL_SCHEME` | `https` | Render sirve con TLS |
| `SECRET_KEY` | 64 caracteres hexadecimales | Obligatoria: sin ella la aplicación no arranca. Usa *Generate* en Render o `python -c "import secrets; print(secrets.token_hex(32))"`. |
| `MARIADB_HOSTNAME` | `xxxxxx.h.filess.io` | De filess.io |
| `MARIADB_PORT` | el del panel de filess.io | No es el 3306 |
| `MARIADB_DATABASE` | el nombre de la BD en filess.io | |
| `MARIADB_USER` | el usuario de filess.io | |
| `MARIADB_PASSWORD` | la contraseña de filess.io | |
| `WORKING_DIR` | `/workspace/` | |
| `ZENODO_API_URL` | `https://actionhub-fakenodo-staging.onrender.com/api/deposit/depositions` | La aplicación publica en fakenodo. Los enlaces del navegador salen de esta misma URL. |
| `PORT` | `80` | El entrypoint hace bind de gunicorn a `PORT`. Vale `80` (lo que tiene staging) o `10000` (lo que inyecta Render si no se define); Render envía el tráfico a ese puerto. |
| `DB_POOL_SIZE` | `2` | Ver límite de conexiones |
| `DB_MAX_OVERFLOW` | `1` | Ver límite de conexiones |
| `GUNICORN_WORKERS` | `1` | Opcional: 1 es el valor por defecto. No lo subas sin bajar el pool. |

No hacen falta en Render:
- `MARIADB_ROOT_PASSWORD`: filess.io no da usuario root y la imagen no lo usa.
- `WEBHOOK_TOKEN`: sin él, `/webhook/deploy` rechaza toda petición, y aquí se despliega con el hook de Render.
- `ZENODO_ACCESS_TOKEN`: fakenodo no lo pide.
- `RENDER_GIT_COMMIT`: la pone Render.

Al crearlo, Render hace un primer despliegue de `trunk`. Cuando termine, la portada (<https://actionhub-staging.onrender.com>) debe responder. Con `/health` ya en `trunk`, <https://actionhub-staging.onrender.com/health> debe devolver `"db": "ok"` y el commit de `trunk`.

## 4. Deploy Hooks y configuración en GitHub

1. En Render, en cada servicio: **Settings → Deploy Hook**. Copia la URL (`https://api.render.com/deploy/srv-…?key=…`). Es una credencial: quien la tiene puede desplegar.
2. En GitHub: **Settings → Secrets and variables → Actions**.

| Tipo | Nombre | Valor de ejemplo | |
| --- | --- | --- | --- |
| Secret | `RENDER_DEPLOY_HOOK_STAGING` | `https://api.render.com/deploy/srv-xxxx?key=yyyy` | Obligatorio. Hook de `actionhub-staging`. |
| Variable | `STAGING_URL` | `https://actionhub-staging.onrender.com` | Obligatoria. Sin barra final. |
| Secret | `RENDER_DEPLOY_HOOK_FAKENODO_STAGING` | `https://api.render.com/deploy/srv-zzzz?key=wwww` | Opcional. Redespliega fakenodo en cada CD. Sin él, fakenodo solo cambia si se despliega a mano desde Render. |
| Variable | `STAGING_FAKENODO_URL` | `https://actionhub-fakenodo-staging.onrender.com` | Opcional. El smoke comprueba también su `/health`. |

Con la CLI de GitHub:

```bash
gh secret set RENDER_DEPLOY_HOOK_STAGING            # pide el valor
gh secret set RENDER_DEPLOY_HOOK_FAKENODO_STAGING   # opcional
gh variable set STAGING_URL --body https://actionhub-staging.onrender.com
gh variable set STAGING_FAKENODO_URL --body https://actionhub-fakenodo-staging.onrender.com
```

Llamar a un Deploy Hook con `ref` también apaga el Auto-Deploy del servicio en Render. Con esta configuración ya está apagado.

## 5. Lanzar el CD o el smoke a mano

**CD a mano.** *Actions → CD staging → Run workflow* sobre `trunk`. Ese botón (`workflow_dispatch`) solo aparece cuando `CD_staging.yml` está en `main`, la rama por defecto. Hasta entonces hay dos alternativas: relanzar una ejecución anterior con *Re-run all jobs*, o hacer un push a `trunk`.

**Smoke a mano.** Solo necesita `bash` y `curl`. En Windows, desde Git Bash:

```bash
# Comprueba que staging responde (espera hasta 5 min si el servicio está dormido)
scripts/smoke_test.sh https://actionhub-staging.onrender.com

# Además, que sirve un commit concreto (vale un SHA corto)
scripts/smoke_test.sh https://actionhub-staging.onrender.com "$(git rev-parse origin/trunk)"

# Con fakenodo y más margen de arranque
FAKENODO_URL=https://actionhub-fakenodo-staging.onrender.com SMOKE_TIMEOUT=600 \
  scripts/smoke_test.sh https://actionhub-staging.onrender.com
```

El script espera a que `/health` conteste 200 con `"db": "ok"` y, si se le pasa, con el commit esperado. Reintenta cada `SMOKE_INTERVAL` segundos (10 por defecto) durante `SMOKE_TIMEOUT` (300). Después pide `/`, `/explore` y `/login`, que se renderizan sin datos sembrados. Sale con 0 si todo pasa y con 1 si algo falla.

También sirve en local contra el entorno de desarrollo: `scripts/smoke_test.sh http://localhost`.

## Problemas habituales

| Síntoma | Causa probable |
| --- | --- |
| El CD acaba en verde con el aviso «Staging not configured» | Falta `RENDER_DEPLOY_HOOK_STAGING` o `STAGING_URL` en GitHub |
| «No CI pipeline run found» | El `CI pipeline` no se lanzó para ese commit |
| La espera a `/health` agota los 15 minutos | El despliegue falló en Render: mira sus *Logs*. Lo más común: `SECRET_KEY` sin definir, o datos de filess.io o `MARIADB_PORT` incorrectos. |
| Render marca todos los despliegues como fallidos y el log muestra que la aplicación arrancó | El Health Check Path es `/health`, pero esa versión de `trunk` aún no tiene la ruta. Vacía el campo hasta integrarla. |
| `/health` devuelve 503 | La aplicación no llega a la base de datos. Revisa filess.io, y que no haya otros clientes ocupando las 5 conexiones (`max_user_connections`). |
| La primera petición tarda cerca de un minuto | El plan gratuito duerme el servicio tras 15 minutos sin tráfico. El smoke lo tiene en cuenta. |
| Un dataset publicado enlaza a una deposition que ya no existe | fakenodo se ha reiniciado y perdió sus datos. Es normal en staging. |
