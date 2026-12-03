# Seguridad

## Versiones soportadas

| Versión | Soporte |
| --- | --- |
| `0.4.x-m4` | Sí, release de entrega |
| `0.3.x-m3` | Sí, release de calidad |
| `< 0.3` | No |

## Cómo reportar

Este es un proyecto académico. Para un problema de seguridad:

1. No abras una issue pública con detalles explotables.
2. Escribe al responsable del equipo o al tutor de la asignatura.
3. Incluye versión, commit, pasos de reproducción e impacto.
4. Espera confirmación antes de publicar.

## Alcance

- Código de `app/`, `fakenodo/` y `rosemary/`.
- Workflows de `.github/workflows/`.
- Imágenes de `docker/images/`.

## Controles

- `CI_security.yml`: bandit, pip-audit, Trivy y CodeQL.
- Acciones de GitHub fijadas por SHA.
- Contraseñas con hash Werkzeug.
- CSRF en formularios.
- Validación de paquetes antes de persistir.
- Token de webhook con comparación constante.
- Dependencias auditadas y excepciones justificadas en
  [`docs/seguridad.md`](docs/seguridad.md).

## Limitaciones conocidas

- L3 (`actionlint`) no está implementado.
- L4 es una heurística, no una certificación.
- fakenodo no es Zenodo real.
- El plan gratuito de Render y filess.io limita recursos.
- El paquete GHCR puede requerir autenticación.

No se aceptan secretos en el repositorio. Si se filtra uno, se revoca y se
sustituye; no basta con borrar el commit.
