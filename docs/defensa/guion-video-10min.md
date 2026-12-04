# Guion del vídeo de entrega · 10 minutos

**ActionHub · EGC 2026/2027 · Grupo 1**

Este guion cumple los requisitos oficiales: **máximo 10 minutos**, aparecen
**los seis miembros** y se muestran las **funcionalidades principales de los WIs**
y la **dinámica de trabajo**. Está pensado para grabarse en una sola sesión, con
cortes limpios y sin depender de la red.

## 1. Reglas de producción

| Elemento | Regla |
| --- | --- |
| Duración | 9:20–9:50; nunca más de 10:00 |
| Resolución | 1920×1080, 30 fps |
| Audio | Micrófono cercano, sin eco; comprobar nivel antes |
| Navegador | Zoom 100–110 %, sin marcadores ni pestañas personales |
| Datos | Usuario de demo y datos sembrados; nunca datos reales |
| Secretos | Cerrar GitHub Settings, Render y cualquier token |
| Cortes | Un corte por bloque; evitar transiciones llamativas |
| Rótulos | Nombre y rol de quien habla, abajo a la izquierda |
| Idioma | Español; términos técnicos en su forma original |
| Música | Ninguna o muy baja; no debe tapar la voz |
| Accesibilidad | Subtítulos en español si la herramienta lo permite |

## 2. Preparación del entorno

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml up -d --build
docker compose -f docker/docker-compose.dev.yml exec web flask db upgrade
docker compose -f docker/docker-compose.dev.yml exec web rosemary db:seed -y
```

Comprobar:

- <http://localhost> responde.
- `user1@example.com` / `1234` funciona.
- `/explore` muestra datasets UVL y workflows.
- `/doi/10.1234/workflow1/` muestra `secure-node-ci`.
- `/doi/10.1234/workflow6/` muestra `pr-preview-deploy` con nota F.
- `/profile/summary` tiene datos.
- `/api/v1/datasets/1/stats` responde JSON.
- `/health` responde `db: ok`.

Pestañas preparadas, en este orden:

1. `/` (portada).
2. `/explore`.
3. `/doi/10.1234/dataset1/`.
4. `/workflow/upload`.
5. `/doi/10.1234/workflow1/`.
6. `/doi/10.1234/workflow6/`.
7. `/profile/summary`.
8. `/api/v1/datasets/1/stats`.
9. GitHub: tablero, Actions, release.

## 3. Reparto y minutaje

| Minuto | Persona | Bloque |
| --- | --- | --- |
| 0:00–0:35 | Marcos | Intro y problema |
| 0:35–1:20 | Rafael | Arquitectura, repo y EGCFlow |
| 1:20–2:20 | Alejandro | Explorador y ficha |
| 2:20–3:20 | José | Paquete, validación y seguridad |
| 3:20–4:30 | Jaime | Versionado, DOI e historial |
| 4:30–5:25 | Paco | CI, Security y cobertura |
| 5:25–6:15 | Rafael | CD staging, release y GHCR |
| 6:15–7:05 | Alejandro | Badge, métricas y API |
| 7:05–7:55 | Marcos | Gestión, tablero y revisión |
| 7:55–8:45 | Todos | Una frase por persona |
| 8:45–9:30 | Marcos | Cierre y entrega |

## 4. Guion literal

### 0:00–0:35 · Marcos · Intro

**Pantalla:** portada de ActionHub.

> «Hola, somos el Grupo 1 y esto es ActionHub, un registro abierto de workflows
> de GitHub Actions. Hoy los workflows viven dispersos, sin una versión citable y
> sin una señal de calidad antes de usarlos. ActionHub los empaqueta, los valida,
> les asigna un DOI y muestra una calificación de seguridad de A a F. En este
> vídeo enseñamos el producto, la arquitectura y cómo trabajamos.»

### 0:35–1:20 · Rafael · Arquitectura y EGCFlow

**Pantalla:** diagrama de arquitectura en `docs/arquitectura.md` o pestaña del
repositorio.

> «ActionHub es una aplicación Flask modular con MariaDB, plantillas Jinja y
> Docker. Cada funcionalidad vive en `app/features`: dataset, workflow, explore,
> metrics, zenodo y el resto. fakenodo es el único servicio separado: simula la
> API de Zenodo para desarrollo y CI.
>
> El flujo de trabajo es EGCFlow sin pull requests: una rama por issue, commits
> con `(#issue)`, revisión de otra persona en la issue y merge `--ff-only` a
> `trunk`. `main` solo recibe releases. El CI comprueba el nombre de la rama y la
> referencia de cada commit.»

**Pantalla:** tablero y una issue con revisión.

### 1:20–2:20 · Alejandro · Explorador y ficha

**Pantalla:** `/explore`.

> «El explorador consulta la tabla común de datasets, no solo los UVL. Permite
> buscar por texto, autor, fechas, etiquetas, tipo, nota de seguridad, trigger,
> runner y acción. Los filtros viven en la URL, así que el enlace reproduce la
> búsqueda.
>
> La ficha es común para los dos tipos. El bloque específico se registra por
> tipo: UVL muestra sus modelos; workflow muestra el paquete, los metadatos, la
> nota y el historial. Así se añade un tipo sin tocar la ficha común.»

**Acciones:**

1. Filtrar `dataset_type=workflow`.
2. Escribir `secure` en búsqueda.
3. Seleccionar nota `A`.
4. Copiar la URL y abrirla en una pestaña nueva.
5. Abrir la ficha de `secure-node-ci`.

### 2:20–3:20 · José · Paquete, validación y seguridad

**Pantalla:** `/workflow/upload` y luego la ficha de `pr-preview-deploy`.

> «Un workflow se sube como un ZIP con `actionhub.yaml`, `workflow.yml`,
> README y licencia. Antes de escribir nada en la base de datos, el validador
> comprueba la estructura, el manifiesto, la sintaxis YAML y el esquema oficial
> de GitHub Actions. L1 y L2 son bloqueantes.
>
> Después se calcula la nota L4: acciones fijadas por SHA, permisos explícitos,
> nada de `write-all` y nada de `pull_request_target` con checkout del head. La
> nota no bloquea la publicación: un workflow con F se publica con una advertencia
> visible. Eso es deliberado: ActionHub informa, no sustituye al usuario.»

**Acciones:**

1. Enseñar el ZIP de ejemplo (`seed_examples/secure-node-ci`).
2. Enseñar la ficha con nota A.
3. Abrir `pr-preview-deploy` con nota F y el aviso.

### 3:20–4:30 · Jaime · Versionado, DOI e historial

**Pantalla:** ficha de `dataset1`, editor de nueva versión e historial.

> «Cada dataset tiene una identidad estable y una o más versiones. Cada versión
> publicada tiene su propio DOI y sus propios archivos; la versión anterior no se
> toca. El Concept DOI apunta siempre a la última versión publicada.
>
> El propietario abre un borrador, añade, reemplaza o quita archivos y publica.
> Al publicar se crea una nueva deposition en fakenodo, se espejan los archivos y
> se guarda el DOI nuevo. Si falla, el borrador se puede reintentar.
>
> El historial permite abrir y descargar versiones antiguas. Si estás viendo una
> versión antigua, la ficha te avisa y te enlaza a la última.»

**Acciones:**

1. Abrir `/doi/10.1234/dataset1/`.
2. Pulsar **New version**.
3. Añadir un archivo UVL pequeño.
4. Publicar y enseñar la versión 2.
5. Abrir la versión 1 y enseñar el aviso.
6. Descargar la versión 1.

### 4:30–5:25 · Paco · CI, Security y cobertura

**Pantalla:** GitHub Actions, run de `CI pipeline` y `Security`.

> «Cada push ejecuta cuatro controles: Conventional Commits, Ruff y Black,
> Pytest con cobertura y build de la imagen. La cobertura se calcula solo sobre
> código de producción, omite los tests y tiene un suelo del 90 %. Hoy estamos en
> 716 tests y 93,43 %.
>
> Security ejecuta bandit, pip-audit, Trivy sobre el repositorio y la imagen, y
> CodeQL. Falla si aparece una vulnerabilidad alta o crítica sin justificar. Las
> excepciones están documentadas en `docs/seguridad.md`.
>
> E2E con Selenium y carga con Locust tienen workflows semanales y manuales,
> porque necesitan el stack completo y no deben bloquear cada push.»

### 5:25–6:15 · Rafael · CD staging, release y GHCR

**Pantalla:** run de `CD staging`, `/health` y release.

> «Cada push a `trunk` lanza el CD. Espera al CI del mismo commit, llama al
> Deploy Hook de Render con `ref=<sha>`, espera a que `/health` devuelva ese
> commit y ejecuta el smoke test. Así sabemos que lo desplegado es exactamente lo
> que pasó el CI.
>
> Al publicar una release, `Publish image` comprueba que CI y Security están
> verdes para ese commit y publica la imagen en GHCR con el tag de la release y
> `latest`. La release `v0.4.0-m4` es la de cierre; `v0.3.0-m3` fue la de
> calidad.»

### 6:15–7:05 · Alejandro · Badge, métricas y API

**Pantalla:** badge SVG, caja Embed badge, `/profile/summary` y API.

> «Cada dataset publicado puede llevar un badge SVG con su nota. La caja de la
> ficha copia Markdown y HTML para pegarlo en un README. El badge cachea cinco
> minutos y no cuenta como visita.
>
> Las métricas salen de un único servicio de contadores. La ficha, el explorador,
> el panel y la API leen el mismo número. La API expone `/api/v1/datasets`,
> `/api/v1/datasets/<id>` y `/api/v1/datasets/<id>/stats`, con totales y serie
> mensual. Los contadores son únicos por usuario o navegador: no cuentan cada
> clic.»

### 7:05–7:55 · Marcos · Gestión, tablero y revisión

**Pantalla:** tablero, milestones y release.

> «El proyecto se gestiona con issues y un tablero. Cada tarjeta tiene
> descripción, criterios, dependencias, rama, estimación, responsable y apoyo.
> Los hitos son M1 Dominio, M2 Producto, M3 Calidad, M4 Cierre y M5 Defensa.
>
> No usamos pull requests: la revisión se registra en la issue. Cada rama se
> rebasa sobre `trunk`, se espera el CI y se fusiona con `--ff-only`. Las issues
> de un hito no se cierran hasta publicar su release. Hoy el tablero tiene 107
> tarjetas Done y una In progress, la defensa.»

### 7:55–8:45 · Todos · Una frase por persona

**Pantalla:** mosaico o cámara de cada persona.

- **Marcos:** «Coordiné el alcance, el tablero y el cierre. Lo más difícil fue
  decidir qué dejábamos fuera: L3 y los PRs.»
- **Rafael:** «Monté el CD y GHCR. Lo más difícil fue que Render desplegara
  exactamente el SHA que había pasado el CI.»
- **Jaime:** «Implementé el versionado y los tests. Lo más difícil fue que una
  versión publicada fuera realmente inmutable.»
- **José:** «Trabajé en el paquete y la validación. Lo más difícil fue separar
  L1, L2 y L4 sin bloquear workflows legítimos.»
- **Paco:** «Monté Security y la cobertura. Lo más difícil fue distinguir una
  vulnerabilidad real de un falso positivo.»
- **Alejandro:** «Hice el explorador, la ficha y el badge. Lo más difícil fue
  que un tipo nuevo no obligara a tocar el núcleo.»

### 8:45–9:30 · Marcos · Cierre

**Pantalla:** release y README.

> «ActionHub queda con una release de cierre, staging verificado, imagen en GHCR,
> 716 tests, 93,43 % de cobertura y cero issues de M3. La documentación incluye
> arquitectura, API, ADRs, kanban y una guía de estudio desde cero.
>
> El repositorio queda congelado después de la entrega. Gracias.»

## 5. Tomas de respaldo

Grabar también, sin voz o con voz:

1. Portada y explorador.
2. Ficha de workflow con nota A.
3. Ficha con nota F y aviso.
4. Editor de nueva versión y publicación.
5. Historial y descarga de versión antigua.
6. Badge y caja Embed.
7. Panel de métricas y API.
8. Run de CI.
9. Run de Security.
10. Run de CD staging y `/health`.
11. Release y GHCR.
12. Tablero.

## 6. Comprobación final del vídeo

- [ ] Duración ≤ 10:00.
- [ ] Se ve y se oye a los seis.
- [ ] Se entienden las funcionalidades principales.
- [ ] Se explica la dinámica de trabajo.
- [ ] No hay secretos, tokens ni datos personales.
- [ ] No hay notificaciones ni pestañas privadas.
- [ ] El audio no satura ni tiene eco.
- [ ] El vídeo se reproduce en otro dispositivo.
- [ ] El enlace funciona en ventana privada.
- [ ] El archivo está descargado en local como respaldo.

## 7. Plan B de grabación

Si una persona no puede grabar en directo:

1. Grabar su bloque por separado con la misma resolución y audio.
2. Montarlo con un rótulo de nombre.
3. Evitar que se note un cambio brusco de luz o sonido.
4. Si no puede aparecer, que al menos se oiga su voz y se vea su nombre; el
   requisito oficial es que participen todos, no que estén en el mismo plano.
