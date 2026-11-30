# Publicación de la imagen de producción

La imagen de producción se publica en **GitHub Container Registry (GHCR)** desde
`.github/workflows/CD_dockerhub.yml` al publicar una release.

- Imagen: `ghcr.io/action-hub-egc/actionhub:<tag>` y `:latest`.
- Autenticación: `GITHUB_TOKEN`; no hacen falta secretos de Docker Hub.
- Gate: la release solo se publica si el mismo commit tiene `CI pipeline` y
  `Security` en verde.
- El compose de producción (`docker/docker-compose.prod*.yml`) ya apunta a
  `ghcr.io/action-hub-egc/actionhub:latest`.

Si el paquete se crea como privado, el servidor que descarga la imagen necesita
`docker login ghcr.io` con un token con `read:packages`, o hay que cambiar la
visibilidad del paquete a pública en GitHub → Packages.
