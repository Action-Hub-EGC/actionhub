# ADR-009 · GHCR en lugar de Docker Hub para la imagen de producción

- **Estado:** Aceptada.
- **Fecha:** 30 de noviembre de 2026.
- **Decisores:** Rafael de la Rosa, Francisco Casasola, Marcos Á. Ayala.
- **Issues relacionados:** #74, #111.

## Contexto

El pipeline de release intentaba publicar la imagen en Docker Hub, pero el
repositorio no tenía `DOCKER_USER` ni `DOCKER_PASSWORD`. Cada release fallaba en
ese paso. El proyecto ya usa GitHub para código, Actions, issues y releases.

## Decisión

La imagen de producción se publica en **GitHub Container Registry (GHCR)**:

- `ghcr.io/action-hub-egc/actionhub:<tag>`;
- `ghcr.io/action-hub-egc/actionhub:latest`;
- autenticación con `GITHUB_TOKEN`, sin secretos externos;
- gate: solo se publica si el mismo commit tiene `CI pipeline` y `Security` en
  verde.

## Alternativas consideradas

1. **Docker Hub con secretos.** Habría funcionado, pero exige crear cuenta,
   token y configurar secretos que no existían.
2. **No publicar imagen.** El despliegue en Render construye desde el repo, pero
   se pierde un artefacto reproducible.
3. **Otro registro (Quay, ECR).** Más configuración y menos integración con
   GitHub.

## Consecuencias

**Positivas**

- Un solo proveedor y un solo token.
- La release y la imagen quedan vinculadas al mismo commit.
- El gate de CI/Security se cumple antes de publicar.

**Negativas / riesgos**

- El paquete puede crearse privado por defecto; entonces el servidor necesita
  `docker login ghcr.io` o cambiar la visibilidad a pública.
- GHCR tiene cuotas y políticas propias.
- El `latest` puede apuntar a una release antigua si se publica fuera de orden.

## Evidencia

- `.github/workflows/CD_registry.yml`.
- `docs/deployment/registry.md`.
- Release `v0.3.0-m3`.
- Run `46696872602`.
