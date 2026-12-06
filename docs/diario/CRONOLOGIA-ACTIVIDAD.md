# Cronología de actividad

**ActionHub · EGC 2026/2027 · Grupo 1**

> Este documento **no es un acta de reunión**. Es un registro de actividad
> reconstruido con evidencia del repositorio, GitHub, las releases y los runs.
> No incluye asistentes, acuerdos ni reuniones que no estén documentados.

## 1. Cómo se ha reconstruido

Fuentes utilizadas:

- `git log --all` para commits y fechas.
- GitHub Issues para creación, cierre, hitos y etiquetas.
- GitHub Releases para versiones publicadas.
- GitHub Actions para CI, Security, CD, E2E y Load.
- `docs/diario/ACTA-2026-*.md` para decisiones y sesiones.
- Calendario oficial de `egc.us.es` para seguimientos, entrega y defensa.

Criterio:

- Cada fila tiene una fecha y una evidencia enlazable.
- Si no hay evidencia, no se incluye.
- Las sesiones asíncronas se etiquetan como tales; no se convierten en reuniones presenciales.
- Las fechas de entrega y defensa se marcan como **previstas** hasta que ocurran.

## 2. Hitos oficiales

| Fecha | Hito | Tipo | Evidencia |
| --- | --- | --- | --- |
| 14/10/2026 | Formación de equipos en la clase de teoría | Hito del curso | Web oficial de EGC |
| 7/11/2026 | Acta fundacional AH-ACT-001 | Documento | [Acta pública](../acta-fundacional/acta-fundacional-publica.md) |
| 9/11/2026 | Primer seguimiento: entrega del acta | Hito del curso | Web oficial de EGC |
| 17–18/11/2026 | Auditorías de Zenodo, UVL y métricas | Sesión asíncrona | [ACTA-2026-02](ACTA-2026-02.md), [ACTA-2026-03](ACTA-2026-03.md) |
| 18/11/2026 | Cierre de M1 · Dominio | Hito interno | [ACTA-2026-04](ACTA-2026-04.md) |
| 23/11/2026 | Seguimiento de gestión del código e incidencias | Hito del curso | Web oficial de EGC |
| 23/11/2026 | Release `v0.2.0-m2` y `v0.2.1-m2` | Release | [Releases](https://github.com/Action-Hub-EGC/actionhub/releases) |
| 30/11/2026 | Seguimiento de pruebas y CI/CD; revisión externa | Hito del curso | [ACTA-2026-11](ACTA-2026-11.md) |
| 1/12/2026 | Release `v0.3.0-m3` | Release | [Release M3](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.3.0-m3) |
| 4/12/2026 | Release `v0.4.0-m4` | Release | [Release M4](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.0-m4) |
| 5/12/2026 | Release `v0.4.1-m4` con fix de versionado | Release | [Release 0.4.1](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4) |
| 6/12/2026 | Índice del diario y cronología | Documento | [Diario](README.md) |
| 11/12/2026 | Entrega del proyecto, 15:00 | Previsto | Web oficial de EGC |
| 16/12/2026 | Defensa, 12:50, A4.33, tutor DRO | Previsto | Web oficial de EGC |

## 3. Actividad por fecha

| Fecha | Actividad | Evidencia |
| --- | --- | --- |
| 15/11/2026 | Se cierra la issue madre #1 y se abren los enablers E-00…E-06 | #1, #72–#78 |
| 17/11/2026 | Se cierran repo setup y CI pipeline | #72, #73 |
| 18/11/2026 | Cierre de M1 y primer corte de M2: 10 issues cerradas | #10, #11, #12, #13, #15, #24, #25, #26, #61, #62 |
| 19/11/2026 | Primeras piezas de fakenodo y URL configurable | #27, #56 |
| 20/11/2026 | Formato de paquete de workflow y flujo de subida | #14 |
| 22/11/2026 | L2, metadatos, fakenodo, filtros de autor/fecha y decisión del contador | #16, #17, #28, #29, #30, #34, #49, #50, #66 |
| 23/11/2026 | Cierre de M2: 11 issues, release `v0.2.0-m2` y `v0.2.1-m2` | #3, #19, #31, #32, #33, #35, #36, #37, #48, #51, #67 |
| 24/11/2026 | Decisiones de arquitectura de tipos y documentación | [ACTA-2026-10](ACTA-2026-10.md) |
| 26/11/2026 | Contador expuesto en la API | #69 |
| 29/11/2026 | Agrupación opcional de ediciones menores | #46 |
| 30/11/2026 | Revisión externa de M3 y correcciones | #111, [ACTA-2026-11](ACTA-2026-11.md) |
| 1/12/2026 | Cierre de M3: 40 issues y release `v0.3.0-m3` | #2, #4–#9, #18, #20–#23, #38–#45, #47, #52–#55, #57–#60, #63–#65, #68, #70, #71, #74, #75, #78, #91, #111 |
| 4/12/2026 | Cierre de M4: documentación, UI, ADRs y release `v0.4.0-m4` | #76, [ACTA-2026-12](ACTA-2026-12.md) |
| 5/12/2026 | Fix de versionado sobre datasets sembrados y release `v0.4.1-m4` | `e074a19`, [Release 0.4.1](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4) |
| 6/12/2026 | Índice del diario, cronología y documentación de release | `a0310f9`, `c10b7c9` |

## 4. Issues cerradas por fecha

| Fecha | Nº | Issues |
| --- | ---: | --- |
| 15/11/2026 | 1 | #1 |
| 17/11/2026 | 2 | #72, #73 |
| 18/11/2026 | 10 | #10, #11, #12, #13, #15, #24, #25, #26, #61, #62 |
| 19/11/2026 | 2 | #27, #56 |
| 20/11/2026 | 1 | #14 |
| 22/11/2026 | 9 | #16, #17, #28, #29, #30, #34, #49, #50, #66 |
| 23/11/2026 | 11 | #3, #19, #31, #32, #33, #35, #36, #37, #48, #51, #67 |
| 26/11/2026 | 1 | #69 |
| 29/11/2026 | 1 | #46 |
| 1/12/2026 | 40 | #2, #4–#9, #18, #20–#23, #38–#45, #47, #52–#55, #57–#60, #63–#65, #68, #70, #71, #74, #75, #78, #91, #111 |
| 4/12/2026 | 1 | #76 |
| **Total** | **79** | **#77 sigue abierta: defensa** |

## 5. Commits clave

| Fecha | Commit | Cambio |
| --- | --- | --- |
| 20/11/2026 | `6ce901e` | Subida de paquetes ZIP con manifiesto validado |
| 23/11/2026 | `be95eea` | Auditoría de almacenamiento, Zenodo y DOIMapping |
| 26/11/2026 | `cf23d08` | Servicio de nueva versión con cambios de archivos |
| 26/11/2026 | `1af21a5` | Descarga del paquete de workflow como ZIP |
| 28/11/2026 | `a538bc4` | Reglas L4, calificación A–F y aviso en UI |
| 28/11/2026 | `9685366` | Formulario de facetas con estado en URL |
| 29/11/2026 | `789c601` | Resolución de DOI de versión y Concept DOI |
| 29/11/2026 | `5da6e6f` | API de stats con totales y meses |
| 30/11/2026 | `a8603f1` | `/health` con commit y estado de BD |
| 30/11/2026 | `b3fb9e5` | CD a staging con smoke test |
| 1/12/2026 | `2950519` | Flujo web de nueva versión |
| 1/12/2026 | `751a8a3` | Resolución de datasets de cualquier tipo |
| 4/12/2026 | `87e193d` | Marca ActionHub, portada y API de solo lectura |
| 4/12/2026 | `990f704` | ADRs, API, arquitectura y kanban |
| 5/12/2026 | `e074a19` | Versiones nuevas sobre datasets sembrados |
| 6/12/2026 | `a0310f9` | Portada e índice del diario |

## 6. CI/CD y evidencia de ejecución

| Fecha | Workflow | Run | Resultado |
| --- | --- | ---: | --- |
| 3/12/2026 | Load (Locust) | `47220758683` | Verde |
| 4/12/2026 | E2E (Selenium) | `47317887499` | Verde, 48 tests, 1 skip |
| 4/12/2026 | CI pipeline | `47320132544` | Verde, 716 tests, 93,43 % |
| 4/12/2026 | Security | `47320132543` | Verde |
| 4/12/2026 | CD staging | `47318971065` | Verde |
| 4/12/2026 | Publish image | `47323338114` | Verde, GHCR |
| 5/12/2026 | Publish image | `47561007544` | Verde, `v0.4.1-m4` |
| 6/12/2026 | CI pipeline | `47648181075` | Verde |
| 6/12/2026 | Security | `47648181076` | Verde |
| 6/12/2026 | CD staging | `47648174851` | Verde |

## 7. Cobertura por hito

| Hito | Issues | Estado | Evidencia |
| --- | ---: | --- | --- |
| M0 · Constitución | 0 | Cerrado | Acta fundacional |
| M1 · Dominio | 4 + PR #79 | Cerrado | #10, #24, #72, #73; PR #79 |
| M2 · Producto | 31 | Cerrado | Release `v0.2.1-m2` |
| M3 · Calidad | 41 | Cerrado | Release `v0.3.0-m3` |
| M4 · Cierre | 1 | Cerrado | Release `v0.4.0-m4` y `v0.4.1-m4` |
| M5 · Defensa | 1 | Abierto | #77 |

## 8. Lo que este documento no hace

- No inventa reuniones.
- No inventa asistentes.
- No atribuye acuerdos a personas que no estén en el acta.
- No sustituye a las actas: las complementa con actividad verificable.
- No convierte una sesión asíncrona en una reunión presencial.

## 9. Enlaces

- [Diario del equipo](README.md)
- [Acta fundacional](../acta-fundacional/README.md)
- [ADRs](../adr/README.md)
- [Kanban](../kanban/README.md)
- [Releases](https://github.com/Action-Hub-EGC/actionhub/releases)
- [Tablero](https://github.com/orgs/Action-Hub-EGC/projects/1)
