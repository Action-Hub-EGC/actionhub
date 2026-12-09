# Banco de preguntas para la defensa

**ActionHub · EGC 2026/2027**

Respuestas cortas, con la idea y el archivo donde se demuestra. Si el tribunal
pide más detalle, se amplía. No memorizar palabra por palabra: entender la idea.

## Producto y dominio

### 1. ¿Qué es ActionHub?

Un registro abierto de workflows de GitHub Actions. Cada workflow se publica como
un paquete ZIP versionado, se valida, recibe un DOI y muestra una calificación de
seguridad A–F.

### 2. ¿Por qué no es solo un repositorio de Git?

Porque añade catálogo, búsqueda, validación, versionado con DOI, métricas,
badge y una ficha citable. Git guarda código; ActionHub publica paquetes
reproducibles con metadatos.

### 3. ¿Qué problema resuelve?

La dispersión de workflows, la falta de una versión citable y la ausencia de una
señal de calidad antes de reutilizarlos.

### 4. ¿Quién es el usuario?

Un desarrollador o equipo que quiere publicar un workflow reutilizable, y otro
que quiere encontrarlo, evaluarlo y citarlo.

### 5. ¿Qué diferencia hay entre UVL y workflow?

UVL es un modelo de características; workflow es un paquete de GitHub Actions.
Comparten `BaseDataset`, catálogo, autores, DOI, versiones, métricas y
explorador; cada tipo añade su contenido y su bloque de ficha.

### 6. ¿Por qué mantener UVL?

Porque el fork de UVLHub ya lo soportaba y permite demostrar que el diseño es
extensible. No se reescribió lo que funcionaba.

### 7. ¿Qué es el Concept DOI?

El DOI estable que identifica el dataset completo y apunta siempre a su última
versión publicada. Cada versión tiene además su propio DOI.

### 8. ¿Qué pasa si publico una versión nueva?

Se crea una `DatasetVersion` nueva, se copian los archivos, se publica una
deposition nueva y se guarda su DOI. La versión anterior no se modifica.

### 9. ¿Se puede borrar una versión publicada?

No. Una versión publicada es inmutable. Se puede descartar un borrador, pero no
una publicación.

### 10. ¿Qué pasa con los enlaces antiguos?

Siguen funcionando. `DOIResolutionService` busca el DOI de la versión y
`DOIMapping` redirige los enlaces históricos que lo necesiten.

## Arquitectura y código

### 11. ¿Por qué un monolito modular?

Porque el equipo es pequeño y el despliegue es sencillo. Cada feature vive en su
carpeta y se registra de forma declarativa; no hace falta coordinar servicios.

### 12. ¿Cómo se cargan las features?

`feature_loader.py` lee `pyproject.toml`, importa `routes`, `models`, `hooks` y
`signals`, ejecuta `init_feature(app)` y registra los blueprints.

### 13. ¿Qué es `app/features`?

La unidad de módulo del producto: rutas, modelos, servicios, formularios,
plantillas y tests de una funcionalidad.

### 14. ¿Dónde está la lógica de negocio?

En los servicios (`dataset/services.py`, `workflow/services.py`,
`dataset/versioning.py`, `metrics/services.py`). Las rutas orquestan y las
plantillas presentan.

### 15. ¿Qué es un repositorio en este proyecto?

La capa que encapsula consultas SQLAlchemy. Los servicios no escriben SQL a mano
salvo casos concretos.

### 16. ¿Cómo se añade un tipo de dataset nuevo?

Se crea el modelo con su discriminador, su contenido de versión, su método
`files()`, su plantilla de bloque, se registra con `register_dataset_block` y se
añade a `DATASET_TYPES` si debe filtrarse.

### 17. ¿Por qué `data_set` tiene columnas de workflow?

Porque se usa herencia de tabla única. Se evita duplicar catálogo, autores,
métricas y DOI. El coste es una tabla con columnas de dos dominios.

### 18. ¿Por qué `DatasetVersion` es común?

Porque el DOI, la deposition, el número de versión y la fecha de publicación son
iguales para UVL y workflow. El contenido específico cuelga de la versión.

### 19. ¿Qué es `Hubfile`?

La fila que representa un archivo. Tiene nombre, checksum, tamaño y una FK
exclusiva a `FeatureModel` o `WorkflowVersion`.

### 20. ¿Por qué MD5?

Es un checksum de integridad compatible con Zenodo, no un control de seguridad.
Se declara `usedforsecurity=False`.

## Paquete y validación

### 21. ¿Qué contiene un paquete de workflow?

`actionhub.yaml` (manifiesto), `workflow.yml` (GitHub Actions), `README.md`,
`LICENSE`, y opcionalmente `CHANGELOG.md` y `fixtures/`.

### 22. ¿Qué valida L1?

Sintaxis YAML, claves duplicadas y codificación. Devuelve línea y columna cuando
puede. Es bloqueante.

### 23. ¿Qué valida L2?

El esquema oficial de GitHub Actions vendoreado en
`github-workflow.schema.json`. Es bloqueante.

### 24. ¿Qué es L3 y por qué no está?

`actionlint`, análisis estático de expresiones y dependencias. Quedó fuera del
alcance acordado en #2; la columna `actionlint_version` está preparada.

### 25. ¿Qué valida L4?

Cuatro reglas de seguridad: acciones fijadas por SHA, permisos explícitos, no
`write-all` y no `pull_request_target` con checkout del head.

### 26. ¿Cómo se calcula la nota?

`max(0, 100 - penalizaciones)`. A 90–100, B 80–89, C 70–79, D 60–69, E 50–59,
F 0–49.

### 27. ¿Por qué L4 no bloquea?

Porque ActionHub informa, no certifica. Un workflow con nota F puede ser útil si
el usuario acepta el riesgo; se publica con advertencia visible.

### 28. ¿Qué limitación tiene SEC-04?

Solo detecta `actions/checkout` con `with.ref` apuntando al head. No analiza
comandos `gh pr checkout` o `git checkout` dentro de `run`.

### 29. ¿Qué pasa si el ZIP tiene `../` o un enlace simbólico?

Se rechaza antes de escribir. `PackageValidator` comprueba rutas, tamaño, número
de archivos, duplicados y enlaces simbólicos.

### 30. ¿Qué pasa si falla la publicación en fakenodo?

El workflow sigue en `validated`, sin DOI. El borrador conserva su
`deposition_id` y se puede reintentar sin duplicar.

## Testing y calidad

### 31. ¿Cuántos tests hay?

720 tests y 93,48 % de cobertura en el cierre de M4; M3 cerró con 715 y 93,40 %. El suelo es 90 %.

### 32. ¿Qué se cuenta en la cobertura?

Solo `app` y `fakenodo`; se omiten `*/tests/*` y `test_*.py`.

### 33. ¿Qué no cubre el CI de cada push?

Selenium y Locust. Necesitan el stack completo y se ejecutan semanalmente o a
mano.

### 34. ¿Cómo se prueba fakenodo?

Con tests unitarios y un job de CI que construye la imagen, la arranca, crea una
deposition, sube un archivo, publica, crea una versión nueva y borra.

### 35. ¿Qué es un test de integración aquí?

Un test que usa el cliente de Flask y la base de datos para recorrer una ruta
HTTP completa.

### 36. ¿Qué es un test de servicio?

Un test que ejercita la orquestación de un servicio con repositorios reales,
sin pasar por HTTP.

### 37. ¿Cómo se evita que un test dependa de otro?

Cada test usa una base de datos limpia y fixtures; no se comparte estado global.

### 38. ¿Qué pasa si baja la cobertura?

El build falla por `fail_under = 90` y `--cov-fail-under=90`.

## CI/CD y seguridad

### 39. ¿Qué hace el CI pipeline?

Conventional Commits, Ruff, Black, Pytest con cobertura, job de fakenodo y build
de la imagen Docker.

### 40. ¿Qué hace Security?

bandit, pip-audit, Trivy sobre repositorio e imagen, y CodeQL. Falla con HIGH o
CRITICAL sin justificar.

### 41. ¿Cómo se despliega staging?

`CD_staging` espera al CI del mismo SHA, llama al Deploy Hook de Render con
`ref=<sha>`, espera a `/health` y ejecuta el smoke test.

### 42. ¿Por qué `push` y no `workflow_run`?

Porque GitHub solo dispara `workflow_run` con workflows de la rama por defecto
(`main`). `push` ejecuta el workflow del propio commit y funciona en `trunk`.

### 43. ¿Cómo se publica la imagen?

Al publicar una release, `CD_registry` comprueba CI y Security del mismo commit y
empuja a GHCR con el tag y `latest`.

### 44. ¿Por qué GHCR y no Docker Hub?

Porque Docker Hub no tenía credenciales y GHCR usa `GITHUB_TOKEN`. Se eliminó un
secreto externo y se integró con GitHub.

### 45. ¿Qué pasa si el paquete GHCR es privado?

El servidor necesita `docker login ghcr.io` con `read:packages` o cambiar la
visibilidad a pública. Está documentado como riesgo.

### 46. ¿Cómo se comprueba que staging sirve el commit correcto?

`/health` devuelve `RENDER_GIT_COMMIT`; el CD espera a que coincida con el SHA.

### 47. ¿Qué es el smoke test?

Un script que comprueba `/health`, `/`, `/explore`, `/login` y, si se configura,
fakenodo. No necesita datos sembrados.

### 48. ¿Qué pasa si Render duerme el servicio?

El smoke espera hasta 5 minutos y reintenta. El plan gratuito duerme tras 15
minutos sin tráfico.

## EGCFlow y gestión

### 49. ¿Por qué no usáis pull requests?

Porque el equipo adoptó EGCFlow 0 PR: rama por issue, revisión en la issue,
commits con `(#issue)` y merge `--ff-only`. Los 28 PRs del tablero son históricos
de M1/M2.

### 50. ¿Cómo se revisa sin PR?

El autor mueve la issue a `In review`, asigna a otra persona y el revisor examina
`git diff trunk...<rama>` y comenta en la issue. Si aprueba, se fusiona.

### 51. ¿Cómo se comprueba la trazabilidad?

`CI_branch` valida el nombre `feature/<issue>-<slug>` y que cada commit no-merge
termine en `(#issue)`.

### 52. ¿Qué pasa si una issue no cumple la definición de listo?

Se queda en Backlog. No se empieza a trabajar en ella.

### 53. ¿Cuándo se cierra una issue?

Cuando está integrada, con tests, CI verde, documentación, revisión y evidencia.
Las issues de un hito no se cierran hasta publicar su release.

### 54. ¿Qué es un enabler?

Trabajo transversal que no es un WI del curso pero es necesario: repo, CI,
staging, seguridad, documentación, demo y QA.

### 55. ¿Qué es un work item?

Un bloque de funcionalidad del curso: newdataset, fakenodo, versionado,
historial, explorador, badge, métricas y contador.

## Límites y mejoras

### 56. ¿Qué haríais con más tiempo?

Implementar L3 con `actionlint`, separar dependencias de test de producción,
usuario no root en producción, más pruebas de carga y un preview environment por
rama.

### 57. ¿Qué es lo más débil del proyecto?

La validación L3 no existe y L4 es heurística. También hay dependencias de test
en la imagen de producción. Todo está documentado.

### 58. ¿Por qué no usáis microservicios?

Porque el tamaño y el calendario no lo justifican. fakenodo sí es un servicio
aparte porque simula un tercero.

### 59. ¿Qué pasa si Zenodo cambia su API?

El cliente está aislado en `app/features/zenodo/`; fakenodo reproduce el
contrato. Habría que actualizar el cliente y los tests de contrato.

### 60. ¿Por qué la demo usa datos sembrados?

Porque staging puede estar dormido o vacío. Los datos sembrados son
reproducibles y permiten enseñar notas A–F, versiones y métricas sin depender de
la red.

## Preguntas trampa

### 61. «¿Entonces ActionHub es seguro?»

ActionHub **informa** de seguridad, no certifica. La nota A–F es una heurística
basada en cuatro reglas; no sustituye a una auditoría.

### 62. «¿El DOI es real?»

En producción se usa Zenodo; en local y staging se usa fakenodo, que devuelve un
DOI de prueba `10.5072/fakenodo.<id>`. El flujo es el mismo.

### 63. «¿Por qué el workflow con nota F se publica?»

Porque L4 es no bloqueante por diseño: el usuario decide. La ficha muestra una
advertencia visible antes de descargar.

### 64. «¿Por qué no hay pull requests?»

Porque el equipo adoptó EGCFlow 0 PR. La revisión queda en la issue y el CI
bloquea. Es una decisión organizativa documentada, no un olvido.

### 65. «¿Qué pasa si el tutor pide un cambio que rompe tests?»

Se explica el impacto, se implementa en local si es posible y se dice que no se
mergea sin tests y revisión. El criterio profesional también cuenta.
