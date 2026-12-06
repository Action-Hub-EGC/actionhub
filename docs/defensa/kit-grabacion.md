# Kit de grabación · vídeo de entrega

**ActionHub · EGC 2026/2027 · Equipo ActionHub**

Vídeo de **9:10–9:30**, solo **pantalla + voz**, sin cámara. Todos participan con
su voz y un rótulo con nombre y rol. La guía oficial no exige cámara: exige que
todas las personas participen y que se vean las funcionalidades principales de
los WIs y la dinámica de trabajo.

## 1. Formato común

| Elemento | Valor |
| --- | --- |
| Resolución | 1920×1080 |
| FPS | 30 |
| Formato | MP4 / H.264 |
| Audio | Micrófono, una pista, sin música o música muy baja |
| Navegador | Chrome o Edge, zoom 100–110 % |
| Ventana | Solo pestañas necesarias |
| Cursor | Visible, movimiento lento |
| Inicio/fin de clip | 2 segundos de silencio |
| Duración total | 9:10–9:30 |

**No grabar:** cámara, escritorio personal, correo, tokens, Render Settings,
GitHub Settings, pestañas privadas, notificaciones.

## 2. Clips y nombres

| Clip | Persona | Tiempo | Archivo |
| --- | --- | ---: | --- |
| 01 | Marcos | 0:35 | `01_marcos_intro.mp4` |
| 02 | José | 1:20 | `02_jose_workflow.mp4` |
| 03 | Jaime | 1:25 | `03_jaime_versionado.mp4` |
| 04 | Alejandro | 1:25 | `04_alejandro_explore.mp4` |
| 05 | Paco | 1:00 | `05_paco_calidad.mp4` |
| 06 | Rafael | 1:20 | `06_rafael_cd.mp4` |
| 07 | Marcos | 1:15 | `07_marcos_gestion.mp4` |
| 08 | Marcos | 0:50 | `08_cierre.mp4` |

Total: **9:10**. El editor puede alargar hasta 9:30 con rótulos y créditos.

## 3. Antes de grabar

### 3.1. Reset de datos

```bash
docker compose -f docker/docker-compose.dev.yml down -v
docker compose -f docker/docker-compose.dev.yml up -d --build
```

El entrypoint aplica migraciones y siembra solo si la base está vacía. **No
ejecutes `db:seed` después**: duplicarías datos. Espera a que <http://localhost>
responda. No grabar mientras la app esté arrancando o sembrando.

Si necesitas resetear sin borrar el volumen:

```bash
docker compose -f docker/docker-compose.dev.yml exec web rosemary db:seed --reset -y
```

### 3.2. Navegador

- Ventana maximizada.
- Zoom 100–110 %.
- Barra de marcadores oculta (`Ctrl+Shift+B`).
- Notificaciones del sistema y del navegador desactivadas.
- Cerrar WhatsApp, Slack, correo y pestañas personales.
- Usar un perfil limpio o una ventana de incógnito solo si no cierra sesión.
- Tener las pestañas en el orden del clip.

### 3.3. Audio

- Grabar 10 segundos de prueba y escucharlos.
- Micrófono a un palmo, sin ventilador ni eco.
- Mismo tono y volumen en todos los clips.
- Si usáis cascos, que no se oiga el cable ni la respiración.

### 3.4. Grabador

**OBS Studio:**

- Fuente: *Display Capture* (pantalla completa).
- Salida: 1920×1080, 30 fps.
- Audio: micrófono, sin cámara.
- Formato: MP4 o MKV.
- Grabar con 2 segundos de silencio al principio y al final.

**Alternativa:** ShareX o Xbox Game Bar (`Win+G`). ShareX permite recortar la
región exacta y guardar MP4.

## 4. Qué graba cada uno

### 01 · Marcos · Intro — 35 s

**Pestañas:** `/`.

**Acciones:** scroll lento por la portada, sin entrar en el board.

**Voz:**
> «ActionHub es un registro abierto de workflows de GitHub Actions. Cada workflow se publica como un paquete versionado, se valida, recibe un DOI y muestra una nota de seguridad A–F. En este vídeo enseñamos el producto, la calidad y cómo trabajamos.»

**Cierre:** ninguno; el editor corta y pasa al bloque 02.

---

### 02 · José · Workflow y validación — 1:20

**Pestañas:**

1. VS Code o Explorer con `app/features/workflow/seed_examples/secure-node-ci`.
2. `/workflow/upload`.
3. `/doi/10.1234/workflow1/`.
4. `/doi/10.1234/workflow6/`.

**Acciones:**

1. Enseñar los cuatro archivos del paquete.
2. Abrir el formulario de subida.
3. Ficha A: señalar la nota y el bloque de workflow.
4. Ficha F: señalar el aviso.

**Voz:**
> «Un workflow se sube como ZIP. Antes de guardar nada, se valida la estructura, el manifiesto, L1 de sintaxis y L2 de esquema. Después se calcula L4: acciones fijadas por SHA, permisos explícitos, sin `write-all` y sin `pull_request_target` con checkout del head. La nota no bloquea: un workflow con F se publica con advertencia. Eso es deliberado: ActionHub informa, no certifica.»

**Cierre:**
> «Lo más difícil fue separar L1, L2 y L4 sin bloquear workflows legítimos.»

---

### 03 · Jaime · Versionado y DOI — 1:25

**Antes de grabar:** resetea la base y deja `Sample dataset 1` con un borrador de v2 preparado, o crea el borrador durante la grabación.

**Pestañas:**

1. `/doi/10.1234/dataset1/`.
2. Editor de nueva versión.
3. Ficha con v2.
4. Registro de fakenodo (enlace **Zenodo record**).
5. DOI de v1.

**Acciones:**

1. Enseñar historial y DOI actual.
2. **New version**.
3. Añadir un `.uvl` pequeño.
4. **Publish and create DOI**.
5. Enseñar v2, badge **Latest version** e historial.
6. Abrir el enlace **Zenodo record** y enseñar fakenodo con la deposition y el DOI.
7. Abrir v1 y enseñar el aviso.
8. Descargar v1.

**Voz:**
> «Cada versión publicada tiene su propio DOI y sus archivos. La versión anterior no se toca. El propietario abre un borrador, añade o reemplaza archivos y publica. Al publicar se crea una deposition nueva en fakenodo, se espejan los archivos y se guarda el DOI. Este enlace abre fakenodo, el Zenodo simulado que usamos en desarrollo y CI. El Concept DOI sigue apuntando a la última versión. Si abres una versión antigua, la ficha te avisa y te enlaza a la última.»

**Cierre:**
> «Lo más difícil fue que una versión publicada fuera realmente inmutable.»

---

### 04 · Alejandro · Explorador, ficha, badge, métricas y API — 1:25

**Pestañas:**

1. `/explore`.
2. `/doi/10.1234/workflow1/`.
3. `/doi/10.1234/workflow1/badge.svg`.
4. `/profile/summary`.
5. `/api/v1/datasets/1/stats`.

**Acciones:**

1. Filtrar `dataset_type=workflow`.
2. Buscar `secure`.
3. Nota `A`.
4. Copiar la URL y abrirla en pestaña nueva.
5. Ficha: bloque de workflow y badge.
6. Badge SVG y caja **Embed badge**.
7. Panel de métricas.
8. API de stats.

**Voz:**
> «El explorador consulta la tabla común de datasets, no solo UVL. Los filtros viven en la URL, así que el enlace reproduce la búsqueda. La ficha es común; el bloque de workflow añade seguridad y paquete. El badge se puede pegar en un README. Las métricas y la API salen del mismo contador: ficha, explorador, panel y API dan el mismo número.»

**Cierre:**
> «Lo más difícil fue que un tipo nuevo no obligara a tocar el núcleo.»

---

### 05 · Paco · Calidad — 1:00

**Pestañas:**

1. Actions → `CI pipeline` del commit de cierre.
2. Job `Pytest + coverage`.
3. `Security`.
4. `E2E (Selenium)` y `Load (Locust)`.

**Acciones:**

1. Enseñar el run verde.
2. Bajar al resumen de coverage: **716 tests, 93,43 %**.
3. Enseñar los jobs de Security.
4. Enseñar E2E y Load.

**Voz:**
> «Cada push ejecuta Conventional Commits, Ruff, Black, Pytest con cobertura y build. La cobertura se calcula solo sobre producción, omite tests y tiene suelo del 90 %. Security ejecuta bandit, pip-audit, Trivy y CodeQL. E2E y Load van semanales o manuales porque necesitan el stack completo.»

**Cierre:**
> «Lo más difícil fue distinguir una vulnerabilidad real de un falso positivo.»

---

### 06 · Rafael · Arquitectura y CD — 1:20

**Pestañas:**

1. `docs/arquitectura.md` en GitHub, diagrama.
2. Run `CD staging`.
3. `/health`.
4. Release `v0.4.1-m4`.
5. Paquete GHCR.

**Acciones:**

1. Enseñar el diagrama y la frase “monolito modular”.
2. Run CD: jobs y smoke.
3. `/health` con commit y `db: ok`.
4. Release.
5. GHCR.

**Voz:**
> «ActionHub es un monolito modular Flask con MariaDB, Jinja y Docker; fakenodo es el único servicio aparte. Cada push a trunk espera al CI del mismo SHA, Render construye ese commit con `ref=<sha>`, `/health` confirma el commit y el smoke prueba las páginas públicas. La release solo publica imagen en GHCR si CI y Security están verdes.»

**Cierre:**
> «Lo más difícil fue que Render desplegara exactamente el SHA que había pasado el CI.»

---

### 07 · Marcos · Gestión — 1:15

**Pestañas:**

1. Tablero.
2. Issue con revisión.
3. Lista de ramas/commits.
4. Release.

**Acciones:**

1. Enseñar columnas y una tarjeta con descripción/criterios.
2. Issue con comentario de revisión.
3. `git log --oneline` o GitHub commits con `(#issue)`.
4. Release.

**Voz:**
> «Trabajamos con EGCFlow sin pull requests: rama por issue, commits con `(#issue)`, revisión de otra persona en la issue y merge `--ff-only`. El tablero tiene descripción, criterios, dependencias, rama, estimación, responsable y apoyo. Las issues de un hito no se cierran hasta publicar su release. Ahora mismo hay 107 tarjetas Done y una In progress: la defensa.»

**Cierre:**
> «Lo más difícil fue decidir qué dejábamos fuera: L3 y los PRs.»

---

### 08 · Marcos · Cierre — 50 s

**Pantalla:** release y README.

**Voz:**
> «ActionHub queda con release de cierre, staging verificado, imagen en GHCR, 716 tests, 93,43 % de cobertura y cero issues de M3. La documentación incluye arquitectura, API, ADRs, kanban y una guía de estudio desde cero. El repositorio queda congelado después de la entrega. Gracias.»

**Créditos:** los pone el editor. No hace falta grabar cámara.

## 4.1. Si tu parte es intro, gestión y cierre (Marcos)

Graba **tres clips**, no uno largo:

| Clip | Qué grabas | Pestañas | Duración |
| --- | --- | --- | ---: |
| 01 | Intro y problema | `/` | 35 s |
| 07 | EGCFlow, tablero y release | board, issue, commits, release | 1:15 |
| 08 | Cierre | release y README | 50 s |

**Orden recomendado:** graba primero 07, luego 08 y deja 01 para el final. Así
ya sabes qué ha dicho el resto y puedes cerrar con los números reales.

**Pestañas para tu parte:**

1. `/` (portada).
2. Tablero: `https://github.com/orgs/Action-Hub-EGC/projects/1`.
3. Issue #76 o #77 con revisión/comentario.
4. Commits de `main` con `(#issue)`.
5. Release `v0.4.1-m4`.
6. README.

**Tu frase de cierre:**
> «Lo más difícil fue decidir qué dejábamos fuera: L3 y los PRs.»

**Truco:** no leas el guion. Ten delante solo 3 bullets: problema, qué enseñas,
frase final. Si te trabas, para 2 segundos y repite la frase; el editor corta.

## 5. Montaje

### 5.1. Estructura de carpetas

```text
video-actionhub/
  clips/
    01_marcos_intro.mp4
    02_jose_workflow.mp4
    03_jaime_versionado.mp4
    04_alejandro_explore.mp4
    05_paco_calidad.mp4
    06_rafael_cd.mp4
    07_marcos_gestion.mp4
    08_cierre.mp4
  capturas/
  proyecto-edicion/
  export/
```

### 5.2. Orden de montaje

1. Crear proyecto 1920×1080, 30 fps.
2. Importar clips en orden.
3. Cortar silencios y errores.
4. Añadir rótulo con nombre y rol al inicio de cada bloque.
5. Añadir título inicial: **ActionHub · EGC 2026/2027**.
6. Añadir créditos finales con los seis nombres y roles.
7. Subtítulos en español; revisar nombres propios.
8. Música opcional a −25 dB; mejor sin música.
9. Exportar MP4 H.264, 1080p, AAC.

### 5.3. Reparto de montaje

| Tarea | Persona |
| --- | --- |
| Dirección y guion | Marcos |
| Montaje | Rafael |
| Revisión técnica | José y Paco |
| Subtítulos | Alejandro |
| Revisión final | Todos |

## 6. Checklist antes de dar al REC

- [ ] Datos reseteados y sembrados.
- [ ] `user1@example.com` / `1234` funciona.
- [ ] Pestañas en orden.
- [ ] Zoom 100–110 %.
- [ ] Barra de marcadores oculta.
- [ ] Notificaciones cerradas.
- [ ] Micrófono probado.
- [ ] OBS/ShareX configurado a 1080p/30fps.
- [ ] 2 segundos de silencio al empezar.
- [ ] Ningún token, correo o dato personal en pantalla.
- [ ] Guion a mano, no leído literalmente.

## 7. Checklist después de grabar

- [ ] Clip reproducido y audio comprobado.
- [ ] Nombre de archivo correcto.
- [ ] Subido a la carpeta compartida.
- [ ] Duración anotada.
- [ ] Tomas de respaldo guardadas.
- [ ] El editor confirma que se puede importar.

## 8. Plan B

- Si un clip sale mal: repetir solo ese clip.
- Si no hay micrófono: grabar voz con el móvil y sincronizar; el editor lo monta.
- Si falla la app: usar capturas de respaldo y el vídeo de una toma anterior.
- Si falta alguien: su bloque se graba por separado; el requisito es que participe, no que esté en el mismo plano.
- Si el vídeo se pasa de 10:00: cortar silencios y repeticiones, nunca contenido de WIs.

## 9. Enlaces

- [Guion completo](guion-video-10min.md)
- [Checklist oficial](checklist-entrega-oficial.md)
- [Demo de 5 minutos](guion-demo.md)
- [Cambio en vivo](cambio-en-vivo.md)
