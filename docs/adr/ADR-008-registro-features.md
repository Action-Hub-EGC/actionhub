# ADR-008 · Registro declarativo de features, bloques y filtros

- **Estado:** Aceptada.
- **Fecha:** 24 de noviembre de 2026.
- **Decisores:** Alejandro Ramos, José Fernando Gutiérrez, equipo ActionHub.
- **Issues relacionados:** #13, #20, #52, #72.

## Contexto

La aplicación heredada de UVLHub carga features con el integrador de
`splent_framework`, pero ActionHub necesita:

- que el orden de carga sea explícito;
- que un entorno de test pueda cargar solo algunas features;
- que la ficha de dataset sea común y cada tipo añada su bloque;
- que el explorador tenga filtros específicos sin editar el formulario central.

## Decisión

Se implementa un cargador propio (`app/feature_loader.py`) y dos registros:

1. **Features.** `pyproject.toml` declara `[tool.splent].features` y
   `features_<env>`. El cargador importa `routes`, `models`, `hooks` y `signals`,
   llama a `init_feature(app)` y registra los blueprints.
2. **Bloques de dataset.** `register_dataset_block(type, template)` permite que
   `dataset/view_dataset.html` incluya el bloque del tipo sin conocerlo.
3. **Filtros de explorador.** `register_explore_filter(type, filter)` permite que
   cada feature añada campos y que el repositorio los aplique solo si el
   parámetro tiene valor.

## Alternativas consideradas

1. **Importar todas las features a mano en `app/__init__.py`.** Funciona, pero
   acopla el núcleo a cada feature y complica los tests.
2. **Un `if type == "workflow"` en la ficha y en el explorador.** Rápido, pero
   cada tipo nuevo obliga a tocar el núcleo.
3. **Microservicios por tipo.** Desproporcionado para el tamaño del proyecto.

## Consecuencias

**Positivas**

- Añadir un tipo no obliga a editar la ficha común.
- Los tests pueden cargar solo las features necesarias.
- Los filtros y bloques tienen un contrato claro.
- El código de cada feature vive junto a su dominio.

**Negativas / riesgos**

- El orden de registro importa y hay que documentarlo.
- Los registros son globales en memoria; en tests hay que limpiarlos.
- Un error de importación de una feature puede afectar al arranque.

## Evidencia

- `app/feature_loader.py`.
- `pyproject.toml`.
- `app/features/dataset/blocks.py`.
- `app/features/explore/filters.py`.
- `app/features/dataset/templates/dataset/view_dataset.html`.
- `app/features/workflow/__init__.py`.
