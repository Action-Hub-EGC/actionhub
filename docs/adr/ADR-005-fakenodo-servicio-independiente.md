# ADR-005 · fakenodo como servicio independiente

- **Estado:** Aceptada.
- **Fecha:** 6 de noviembre de 2026.
- **Decisores:** equipo ActionHub (Grupo 1).
- **Issues relacionados:** #3, #24–#34.

## Contexto

ActionHub publica datasets en Zenodo. En desarrollo y en CI no se puede depender
de Zenodo real: requiere token, red, cuotas y crea registros públicos. Un mock
dentro de los tests no permite probar el contrato HTTP completo, la persistencia
de depositions ni el flujo de nueva versión.

## Decisión

Se construye **fakenodo**, un servicio HTTP independiente que imita la API de
depositions de Zenodo:

- crea, consulta, lista y borra depositions;
- sube archivos;
- publica y devuelve un DOI de prueba (`10.5072/fakenodo.<id>`);
- implementa `newversion` con concept DOI compartido;
- persiste en SQLite y sobrevive a reinicios del contenedor.

La aplicación lo usa cambiando solo `ZENODO_API_URL`. El token es opcional.

## Alternativas consideradas

1. **Mock dentro de pytest.** Rápido, pero no prueba HTTP, estados ni
   persistencia.
2. **Zenodo Sandbox real.** Requiere red y credenciales; no es determinista.
3. **Grabar respuestas y reproducirlas.** Se queda obsoleto y no prueba subidas.

## Consecuencias

**Positivas**

- Desarrollo y CI sin red ni credenciales.
- Contrato HTTP realista.
- Se puede enseñar el flujo completo en la demo.
- Los tests de integración cubren publicación y nueva versión.

**Negativas / riesgos**

- Hay que mantener el servicio y su contrato.
- No es Zenodo real: algunas diferencias pueden aparecer en producción.
- En Render el disco es efímero; las depositions se pierden al reiniciar.

## Evidencia

- `fakenodo/`.
- `docker/images/Dockerfile.fakenodo`.
- `.github/workflows/CI_pipeline.yml` (job `Fakenodo image`).
- `app/features/zenodo/tests/`.
- `fakenodo/README.md`.
