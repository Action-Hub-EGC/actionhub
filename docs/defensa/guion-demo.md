# Guion de demo · ActionHub M3

**Duración:** 5 minutos. **Formato:** demo en local con datos sembrados; staging solo para enseñar el CD.

## Antes de empezar

```bash
cp .env.docker.example .env
docker compose -f docker/docker-compose.dev.yml down -v
docker compose -f docker/docker-compose.dev.yml up -d --build
```

El entrypoint siembra si la base está vacía. No ejecutes `db:seed` después.

- Abrir <http://localhost>.
- Usuario: `user1@example.com` · contraseña: `1234`.
- Comprobar que existen `Sample dataset 1` y los workflows `secure-node-ci` y `pr-preview-deploy`.
- Tener abiertas estas pestañas: `/explore`, `/doi/10.1234/dataset1/`, `/doi/10.1234/workflow1/`, `/profile/summary`, `/api/v1/datasets/1/stats`, `/health`.
- Vídeo de respaldo preparado por si falla la red o Docker.

## Reparto sugerido

| Persona | Parte |
| --- | --- |
| Marcos | Intro, versionado y cierre |
| Alex | Explorador y ficha |
| Jaime | Workflow, seguridad y badge |
| José | Métricas y API |
| Rafael | CD, staging y GHCR |
| Paco | Calidad y CI |

## 0:00–0:20 · Intro

> “ActionHub es un registro abierto de workflows de GitHub Actions. Cada workflow se publica como un paquete versionado, se valida, recibe un DOI y una nota de seguridad A-F. En M3 hemos cerrado el producto, la calidad y el despliegue.”

## 0:20–1:10 · Explorador y ficha

1. Abrir `/explore`.
2. Filtrar por `dataset_type=workflow`, una etiqueta y una búsqueda.
3. Enseñar la URL compartible y los chips de filtros activos.
4. Abrir un workflow, por ejemplo `/doi/10.1234/workflow1/`.

> “Los filtros viven en la URL: el enlace reproduce la búsqueda. La ficha es común para UVL y workflow; el bloque de workflow añade seguridad y paquete.”

## 1:10–2:20 · Nueva versión desde la web

1. Abrir `/doi/10.1234/dataset1/`.
2. Pulsar **New version**.
3. Escribir una nota: “Demo de nueva versión”.
4. Añadir un archivo UVL pequeño, por ejemplo `demo.uvl`.
5. Pulsar **Publish and create DOI**.
6. Volver a la ficha: aparece **Version 2**, badge **Latest version** y el historial.

> “La versión 1 no se toca. Se crea un borrador, se valida, se publica contra fakenodo y se acuña un DOI nuevo. El Concept DOI se mantiene.”

## 2:20–3:10 · Historial, versión antigua y descarga

1. En el historial, abrir el DOI de la versión 1.
2. Enseñar el aviso **You are viewing version 1** y el enlace a la última.
3. Descargar la versión 1 y la última.
4. Enseñar que la descarga antigua no cuenta como descarga de la última.

> “Cada versión conserva su DOI y sus archivos. El aviso evita citar una versión antigua por error.”

## 3:10–3:50 · Seguridad, badge y métricas

1. Abrir `/doi/10.1234/workflow1/`: workflow `secure-node-ci`, nota **A**.
2. Abrir `/doi/10.1234/workflow6/`: workflow `pr-preview-deploy`, nota **F** y aviso.
3. Abrir `/doi/10.1234/workflow1/badge.svg` y enseñar el badge.
4. En la ficha, enseñar la caja **Embed badge** con Markdown/HTML.
5. Abrir `/profile/summary` y `/api/v1/datasets/1/stats`.

> “La nota A-F se calcula con L4 y se ve antes de descargar. El badge se puede pegar en un README. Las métricas y la API salen del mismo contador.”

## 3:50–4:30 · Calidad y CD

1. Enseñar GitHub Actions: `CI pipeline` y `Security`.
2. Enseñar la release `v0.3.0-m3`.
3. Enseñar el run de `CD staging` y el smoke test.
4. Enseñar `ghcr.io/action-hub-egc/actionhub`.

> “716 tests, 93,43 % de cobertura y suelo del 90 %. Security verde. Cada push a trunk con CI verde se despliega en Render y pasa smoke; cada release publica la imagen en GHCR solo si CI y Security están verdes.”

## 4:30–5:00 · Cierre

> “M3 deja un producto versionado, citable y con calidad visible. La release está publicada, staging funciona y no queda ninguna issue abierta de M3. Para M4 cerramos documentación y para M5 preparamos la defensa.”

## Frases de seguridad

- “No digo que Render esté caído siempre: el 30/11 no respondió en 20 s.”
- “El CD staging está verificado; el smoke pasó con `/login` 200.”
- “La imagen GHCR se publica en la release; si el paquete queda privado, el servidor necesita login.”
- “La demo usa datos sembrados en local; staging se usa para el CD.”

## Plan B

Si falla Docker o la red:

1. Abrir el vídeo de respaldo.
2. Enseñar las capturas de la ficha, el historial, el badge y el run de staging.
3. Seguir el mismo guion sin tocar la demo en vivo.
