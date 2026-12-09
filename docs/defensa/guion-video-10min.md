# Guion del vídeo de entrega · 10 minutos

**ActionHub · EGC 2026/2027 · Equipo ActionHub**

Vídeo de **9:10–9:30**, **solo pantalla + voz**, sin cámara. Todos participan con
su voz y un rótulo con nombre y rol. La guía oficial solo exige: máximo 10
minutos, funcionalidades principales de los WIs, dinámica de trabajo y
participación de todos.

## 1. Reglas

| Elemento | Regla |
| --- | --- |
| Duración | 9:10–9:30; nunca más de 10:00 |
| Resolución | 1920×1080, 30 fps |
| Audio | Micrófono cercano, sin eco; mismo nivel en todos los clips |
| Navegador | Zoom 100–110 %, sin marcadores ni pestañas personales |
| Datos | Entrypoint siembra si la BD está vacía; usuario `user1@example.com` / `1234` |
| Cámara | **No**; solo pantalla y voz |
| Rótulos | Nombre y rol al inicio de cada bloque |
| Cortes | Simples; sin transiciones llamativas |
| Música | Ninguna o muy baja |
| Subtítulos | Español, revisados |

## 2. Preparación

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml down -v   # datos limpios
docker compose -f docker/docker-compose.dev.yml up -d --build
```

El entrypoint aplica migraciones y siembra si la base está vacía. **No ejecutes
`db:seed` después**: duplicarías datos.

Comprobar:

- <http://localhost> responde.
- `user1@example.com` / `1234` funciona.
- `/explore` muestra UVL y workflows.
- `/doi/10.1234/workflow1/` muestra `secure-node-ci`.
- `/doi/10.1234/workflow6/` muestra `pr-preview-deploy` con nota F.
- `/doi/10.1234/dataset1/` tiene historial.
- `/profile/summary` tiene datos.
- `/api/v1/datasets/1/stats` responde JSON.
- `/health` responde `db: ok`.

Pestañas:

1. `/`.
2. `/explore`.
3. `/workflow/upload`.
4. `/doi/10.1234/workflow1/`.
5. `/doi/10.1234/workflow6/`.
6. `/doi/10.1234/dataset1/`.
7. `/profile/summary`.
8. `/api/v1/datasets/1/stats`.
9. GitHub: tablero, Actions, release, GHCR.

## 3. Reparto y minutaje

| Minuto | Persona | Bloque | Archivo |
| --- | --- | --- | --- |
| 0:00–0:35 | Marcos | Intro y problema | `01_marcos_intro.mp4` |
| 0:35–1:55 | José | Paquete, L1/L2/L4 y notas A/F | `02_jose_workflow.mp4` |
| 1:55–3:20 | Jaime | Versionado, DOI e historial | `03_jaime_versionado.mp4` |
| 3:20–4:45 | Alejandro | Explorador, ficha, badge, métricas y API | `04_alejandro_explore.mp4` |
| 4:45–5:45 | Paco | CI, Security, cobertura, E2E y Load | `05_paco_calidad.mp4` |
| 5:45–7:05 | Rafael | Arquitectura, CD, `/health`, release y GHCR | `06_rafael_cd.mp4` |
| 7:05–8:20 | Marcos | EGCFlow, tablero, revisión y release | `07_marcos_gestion.mp4` |
| 8:20–9:10 | Marcos | Cierre y créditos | `08_cierre.mp4` |

Total: **9:10**. El editor puede llegar a 9:30 con rótulos y créditos.

## 4. Guion literal

### 0:00–0:35 · Marcos · Intro

**Pantalla:** portada de ActionHub.

> «ActionHub es un registro abierto de workflows de GitHub Actions. Cada workflow
> se publica como un paquete versionado, se valida, recibe un DOI y muestra una
> nota de seguridad A–F. En este vídeo enseñamos el producto, la calidad y cómo
> trabajamos.»

**Acción:** scroll lento por la portada.

---

### 0:35–1:55 · José · Workflow y validación

**Pantalla:** carpeta `seed_examples/secure-node-ci`, `/workflow/upload`,
ficha A y ficha F.

> «Un workflow se sube como ZIP. Antes de guardar nada, se valida la estructura,
> el manifiesto, L1 de sintaxis y L2 de esquema. Después se calcula L4: acciones
> fijadas por SHA, permisos explícitos, sin `write-all` y sin
> `pull_request_target` con checkout del head. La nota no bloquea: un workflow
> con F se publica con advertencia. Eso es deliberado: ActionHub informa, no
> certifica.»

**Acciones:**

1. Enseñar `actionhub.yaml`, `workflow.yml`, `README.md` y `LICENSE`.
2. Abrir `/workflow/upload`.
3. Ficha `secure-node-ci`: nota A.
4. Ficha `pr-preview-deploy`: nota F y aviso.

**Cierre:**
> «Lo más difícil fue separar L1, L2 y L4 sin bloquear workflows legítimos.»

---

### 1:55–3:20 · Jaime · Versionado y DOI

**Antes de grabar:** deja un borrador de v2 preparado o crea el borrador durante
la grabación.

**Pantalla:** ficha de `dataset1`, editor, v2 y v1.

> «Cada versión publicada tiene su propio DOI y sus archivos. La versión anterior
> no se toca. El propietario abre un borrador, añade o reemplaza archivos y
> publica. Al publicar se crea una deposition nueva en fakenodo, se espejan los
> archivos y se guarda el DOI. Este enlace abre fakenodo, el Zenodo simulado que
> usamos en desarrollo y CI. El Concept DOI sigue apuntando a la última versión.
> Si abres una versión antigua, la ficha te avisa y te enlaza a la última.»

**Acciones:**

1. `/doi/10.1234/dataset1/`: historial y DOI.
2. **New version**.
3. Añadir un `.uvl` pequeño.
4. **Publish and create DOI**.
5. Enseñar v2, badge **Latest version** e historial.
6. Abrir el enlace **Zenodo record** y enseñar fakenodo con la deposition y el DOI.
7. Abrir v1 y enseñar el aviso.
8. Descargar v1.

**Cierre:**
> «Lo más difícil fue que una versión publicada fuera realmente inmutable.»

---

### 3:20–4:45 · Alejandro · Explorador, ficha, badge, métricas y API

**Pantalla:** `/explore`, ficha, badge, panel y API.

> «El explorador consulta la tabla común de datasets, no solo UVL. Los filtros
> viven en la URL, así que el enlace reproduce la búsqueda. La ficha es común; el
> bloque de workflow añade seguridad y paquete. El badge se puede pegar en un
> README. Las métricas y la API salen del mismo contador: ficha, explorador,
> panel y API dan el mismo número.»

**Acciones:**

1. `/explore`: `dataset_type=workflow`, búsqueda `secure`, nota `A`.
2. Copiar URL y abrir en pestaña nueva.
3. Ficha `secure-node-ci`.
4. `/doi/10.1234/workflow1/badge.svg`.
5. Caja **Embed badge**.
6. `/profile/summary`.
7. `/api/v1/datasets/1/stats`.

**Cierre:**
> «Lo más difícil fue que un tipo nuevo no obligara a tocar el núcleo.»

---

### 4:45–5:45 · Paco · Calidad

**Pantalla:** GitHub Actions.

> «Cada push ejecuta Conventional Commits, Ruff, Black, Pytest con cobertura y
> build. La cobertura se calcula solo sobre producción, omite tests y tiene suelo
> del 90 %. Security ejecuta bandit, pip-audit, Trivy y CodeQL. E2E y Load van
> semanales o manuales porque necesitan el stack completo.»

**Acciones:**

1. `CI pipeline` del commit de cierre.
2. Job `Pytest + coverage`: **720 tests, 93,48 %**.
3. `Security`: bandit, pip-audit, Trivy, CodeQL.
4. `E2E (Selenium)` y `Load (Locust)`.

**Cierre:**
> «Lo más difícil fue distinguir una vulnerabilidad real de un falso positivo.»

---

### 5:45–7:05 · Rafael · Arquitectura y CD

**Pantalla:** `docs/arquitectura.md`, run CD, `/health`, release y GHCR.

> «ActionHub es un monolito modular Flask con MariaDB, Jinja y Docker; fakenodo
> es el único servicio aparte. Cada push a trunk espera al CI del mismo SHA,
> Render construye ese commit con `ref=<sha>`, `/health` confirma el commit y el
> smoke prueba las páginas públicas. La release solo publica imagen en GHCR si CI
> y Security están verdes.»

**Acciones:**

1. Diagrama de arquitectura.
2. Run `CD staging`: jobs y smoke.
3. `/health`: commit y `db: ok`.
4. Release `v0.4.1-m4`.
5. Paquete GHCR.

**Cierre:**
> «Lo más difícil fue que Render desplegara exactamente el SHA que había pasado el CI.»

---

### 7:05–8:20 · Marcos · Gestión

**Pantalla:** tablero, issue con revisión, commits y release.

> «Trabajamos con EGCFlow sin pull requests: rama por issue, commits con
> `(#issue)`, revisión de otra persona en la issue y merge `--ff-only`. El
> tablero tiene descripción, criterios, dependencias, rama, estimación,
> responsable y apoyo. Las issues de un hito no se cierran hasta publicar su
> release. Ahora mismo hay 107 tarjetas Done y una In progress: la defensa.»

**Acciones:**

1. Tablero: columnas y tarjeta.
2. Issue con comentario de revisión.
3. Commits con `(#issue)`.
4. Release.

**Cierre:**
> «Lo más difícil fue decidir qué dejábamos fuera: L3 y los PRs.»

---

### 8:20–9:10 · Marcos · Cierre

**Pantalla:** release y README.

> «ActionHub queda con release de cierre, staging verificado, imagen en GHCR,
> 720 tests, 93,48 % de cobertura y cero issues de M3. La documentación incluye
> arquitectura, API, ADRs, kanban y una guía de estudio desde cero. El
> repositorio queda congelado después de la entrega. Gracias.»

**Créditos:** los añade el editor con los seis nombres y roles.

## 5. Tomas de respaldo

Grabar también, sin voz o con voz:

1. Portada.
2. Explorador.
3. Ficha A.
4. Ficha F.
5. Editor de nueva versión.
6. Historial y descarga.
7. Badge y Embed.
8. Panel y API.
9. CI.
10. Security.
11. CD y `/health`.
12. Release y GHCR.
13. Tablero.

## 6. Checklist final

- [ ] Duración ≤ 10:00.
- [ ] Todos los miembros hablan.
- [ ] Se entienden las funcionalidades principales.
- [ ] Se explica la dinámica de trabajo.
- [ ] No hay secretos, tokens ni datos personales.
- [ ] No hay notificaciones ni pestañas privadas.
- [ ] Audio sin saturación ni eco.
- [ ] Se reproduce en otro dispositivo.
- [ ] Enlace probado en ventana privada.
- [ ] Archivo descargado en local.

## 7. Plan B

1. Repetir solo el clip afectado.
2. Si falla la app, usar capturas de respaldo.
3. Si falla el audio, grabar voz con el móvil y sincronizar.
4. Si falta alguien, grabar su bloque por separado.
5. Si el vídeo se pasa, cortar silencios, no contenido.
