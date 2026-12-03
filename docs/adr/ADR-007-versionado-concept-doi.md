# ADR-007 · Versionado mayor con DOI por versión y Concept DOI estable

- **Estado:** Aceptada e implementada.
- **Fecha:** 20 de noviembre de 2026.
- **Decisores:** José Fernando Gutiérrez, Francisco Casasola, equipo ActionHub.
- **Issues relacionados:** #35–#47.

## Contexto

Un dataset publicado no puede ser una fila mutable: si se sobrescriben sus
archivos, se invalida la cita y se rompe la reproducibilidad. Zenodo resuelve
esto con un **Concept DOI** estable y un **DOI de versión** por cada publicación.

ActionHub necesitaba lo mismo para UVL y para workflows, sin duplicar lógica.

## Decisión

Cada dataset tiene:

- una identidad estable (`BaseDataset`);
- una o más `DatasetVersion`, numeradas `1..n`;
- un `doi` por versión publicada;
- un `concept_doi` y `conceptrecid` en `DSMetaData`;
- un `deposition_id` por versión.

Reglas:

1. Una versión publicada es **inmutable**.
2. Solo puede existir **un borrador** de la siguiente versión.
3. El borrador copia archivos y contenido de la última versión publicada.
4. Al publicar se llama a `actions/newversion` de la deposition anterior, se
   espejan los archivos, se publica y se guarda el DOI nuevo.
5. El Concept DOI sigue apuntando a la última versión publicada.
6. Los DOI antiguos siguen resolviendo a su versión, aunque exista una más nueva.
7. `DOIMapping` se mantiene para enlaces históricos que deban redirigirse.

## Alternativas consideradas

1. **Sobrescribir la fila.** Simple, pero destruye la cita y los archivos
   anteriores.
2. **Una fila `DataSet` por versión.** Duplica catálogo, autores y métricas;
   complica el contador y el explorador.
3. **Guardar solo el DOI nuevo.** Los enlaces antiguos dejarían de funcionar.

## Consecuencias

**Positivas**

- Cada publicación es citable y reproducible.
- Los DOI antiguos no se rompen.
- La ficha puede avisar de que se está viendo una versión antigua.
- El mismo diseño sirve para UVL y workflow.

**Negativas / riesgos**

- Más tablas y más estados.
- La publicación con Zenodo/fakenodo puede fallar a medias; hay que poder
  reintentar sin duplicar depositions.
- La copia de archivos consume disco.

## Evidencia

- `app/features/dataset/models.py` (`DatasetVersion`, `DOIMapping`).
- `app/features/dataset/versioning.py` (`NewVersionService`).
- `app/features/dataset/services.py` (`DOIResolutionService`).
- Migración `006`.
- `docs/dominio/versioning-design.md`.
- `app/features/dataset/tests/test_new_version.py`.
