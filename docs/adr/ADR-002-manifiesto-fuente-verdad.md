# ADR-002 · El manifiesto `actionhub.yaml` es la fuente de verdad

- **Estado:** Aceptada.
- **Fecha:** 6 de noviembre de 2026.
- **Decisores:** equipo ActionHub (Grupo 1).
- **Issues relacionados:** #14, #15, #16, #17.

## Contexto

Un workflow de GitHub Actions no contiene metadatos suficientes para un catálogo:
no declara autores, licencia, descripción editorial ni etiquetas. Si ActionHub
los pidiera en un formulario web, el paquete dejaría de ser portable y el mismo
workflow no podría reproducirse fuera de la plataforma.

## Decisión

Cada paquete `.zip` incluye un manifiesto `actionhub.yaml` en la raíz. Ese
manifiesto es la fuente de verdad de:

- `name` (slug), `version` SemVer, `description` y `license`;
- `authors` con nombre, afiliación, correo o URL;
- `tags`, `repository` y `homepage`.

El formulario web solo sube el ZIP. `PackageValidator` lee el manifiesto, lo
valida contra `actionhub.schema.json` y persiste los metadatos. No se acepta un
manifiesto incompleto ni se inventan campos que no estén en el archivo.

## Alternativas consideradas

1. **Formulario web con campos manuales.** Cómodo para la demo, pero rompe la
   portabilidad y obliga a duplicar datos.
2. **Inferir metadatos de `workflow.yml`.** GitHub Actions no tiene autores,
   licencia ni descripción editorial.
3. **Guardar solo JSON en base de datos.** El paquete dejaría de ser
   autoexplicativo y no se podría volver a subir tal cual.

## Consecuencias

**Positivas**

- El ZIP es portable y reproducible.
- El validador puede rechazar el paquete antes de escribir en la base de datos.
- Los metadatos se pueden versionar en Git junto al workflow.

**Negativas / riesgos**

- El formato es propio y hay que documentarlo.
- Un cambio de esquema exige versionar el manifiesto.
- El usuario debe aprender a crear el ZIP correcto.

## Evidencia

- `app/features/workflow/schemas/actionhub.schema.json`.
- `app/features/workflow/package.py`.
- `docs/dominio/workflow-package.md`.
- `app/features/workflow/seed_examples/*/actionhub.yaml`.
