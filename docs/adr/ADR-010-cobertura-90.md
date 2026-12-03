# ADR-010 · Cobertura mínima del 90 % sobre código de producción

- **Estado:** Aceptada.
- **Fecha:** 30 de noviembre de 2026.
- **Decisores:** Francisco Casasola, Jaime García-Castillejo, equipo ActionHub.
- **Issues relacionados:** #73, #75, #78, #111.

## Contexto

La cobertura inicial incluía los propios tests en el cálculo. Eso inflaba el
porcentaje y permitía que código de producción sin probar quedara oculto. La
revisión externa de M3 lo señaló como un fallo de calidad.

## Decisión

- La cobertura se calcula solo sobre `app` y `fakenodo`.
- Se omiten `*/tests/*` y `*/test_*.py`.
- El suelo es **90 %** (`fail_under = 90` y `--cov-fail-under=90`).
- El CI publica `coverage.xml` como artefacto.
- Los tests de Selenium y Locust no forman parte del push CI, pero tienen
  workflows semanales/manuales.

## Alternativas consideradas

1. **Mantener la cobertura con tests.** Fácil de subir, pero engañosa.
2. **Exigir 100 %.** Habría obligado a tests artificiales en ramas imposibles.
3. **No fijar suelo.** La cobertura habría bajado sin que nadie lo notara.

## Consecuencias

**Positivas**

- El número refleja código real.
- Una bajada de cobertura rompe el build.
- El equipo puede enseñar el informe y el artefacto.

**Negativas / riesgos**

- Algunas ramas de error son difíciles de cubrir.
- El 90 % no garantiza que los tests sean buenos.
- Selenium/Locust no bloquean cada push; se compensa con ejecución semanal.

## Evidencia

- `pyproject.toml`.
- `.github/workflows/CI_pipeline.yml`.
- `coverage.xml` (artefacto del CI).
- `docs/diario/ACTA-2026-11.md`.
