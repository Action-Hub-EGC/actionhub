# Diario del equipo

**ActionHub · EGC 2026/2027 · Grupo 1**

Este diario recoge las **sesiones de trabajo** y las **decisiones importantes**
del equipo desde la constitución hasta el cierre. La web oficial pide dos
contenidos:

1. **Actas de reuniones:** resumen de lo tratado en cada encuentro.
2. **Decisiones importantes:** justificación y registro de los cambios o
   acuerdos técnicos y de organización.

El diario se lleva en el repositorio, en Markdown, para que el profesorado pueda
consultarlo sin pedir acceso a ninguna herramienta externa.

## Equipo

| Persona | GitHub | Rol |
| --- | --- | --- |
| Marcos Á. Ayala Blanco | `@GBK4935` | Jefe de Proyecto |
| Rafael de la Rosa Regaña | `@delarosa05` | DevOps |
| Jaime García-Castillejo Carmona | `@JaimeGarcia2005` | Desarrollador |
| José Fernando Gutiérrez Montero | `@Jfgm299` | Desarrollador |
| Francisco Casasola Calzadilla | `@Pacocc9` | DevOps |
| Alejandro Ramos Rivera | `@Alexr-z` | Desarrollador |

Acta de constitución: [Acta fundacional AH-ACT-001](../acta-fundacional/acta-fundacional-publica.md).

## Cómo leer una entrada

Cada `ACTA-2026-NN.md` sigue la misma estructura:

| Sección | Qué contiene |
| --- | --- |
| **Fecha y tipo** | Día, sesión presencial o trabajo asíncrono |
| **Participantes** | Quién intervino y con qué rol |
| **Contexto** | Qué problema o hito se trataba |
| **Acuerdos** | Decisiones numeradas, con justificación |
| **Acciones** | Responsable, issue y resultado esperado |
| **Riesgos** | Lo que podía fallar y cómo se mitigaba |
| **Evidencia** | Commit, issue, documento o run cuando existe |

No todas las entradas son reuniones presenciales: muchas son **sesiones de
trabajo asíncronas** en las que se tomaron decisiones. Se distinguen en la tabla.

## Índice de actas

| Acta | Fecha | Tipo | Tema | Hito |
| --- | --- | --- | --- | --- |
| [ACTA-2026-01](ACTA-2026-01.md) | 6/11/2026 | Presencial | Constitución, dominio, EGCFlow, roles y canales | M0/M1 |
| [ACTA-2026-02](ACTA-2026-02.md) | 17–18/11/2026 | Asíncrona | Auditoría de Zenodo y decisión de fakenodo | M1/M2 |
| [ACTA-2026-03](ACTA-2026-03.md) | 18/11/2026 | Asíncrona | Auditoría UVL, `BaseDataset` y separación común/específico | M1/M2 |
| [ACTA-2026-04](ACTA-2026-04.md) | 18/11/2026 | Asíncrona | Cierre de M1 y primer corte de M2 | M1/M2 |
| [ACTA-2026-05](ACTA-2026-05.md) | 18/11/2026 | Asíncrona | Formato de paquete de workflow y flujo de subida | M2 |
| [ACTA-2026-06](ACTA-2026-06.md) | 20/11/2026 | Asíncrona | Diseño del versionado y Concept DOI | M2 |
| [ACTA-2026-07](ACTA-2026-07.md) | 21/11/2026 | Asíncrona | Explorador y parámetros de URL | M2 |
| [ACTA-2026-08](ACTA-2026-08.md) | 22/11/2026 | Asíncrona | Semántica del contador de descargas | M2 |
| [ACTA-2026-09](ACTA-2026-09.md) | 23/11/2026 | Asíncrona | EGCFlow sin PRs y limpieza de historia | M2/M3 |
| [ACTA-2026-10](ACTA-2026-10.md) | 24/11/2026 | Asíncrona | Arquitectura de tipos, L1/L2/L4 y documentación | M2/M3 |
| [ACTA-2026-11](ACTA-2026-11.md) | 30/11/2026 | Asíncrona + revisión externa | Correcciones de la revisión de M3 | M3 |
| [ACTA-2026-12](ACTA-2026-12.md) | 1–5/12/2026 | Asíncrona | Cierre de M3, M4 y release `v0.4.1-m4` | M3/M4 |

**Resumen:** 1 sesión presencial y 11 sesiones de trabajo asíncronas con
decisiones registradas. El equipo no rellena actas de reuniones que no hayan
ocurrido; cuando una decisión se toma en GitHub, se registra la fecha y la
evidencia.

**Cronología detallada:** [CRONOLOGIA-ACTIVIDAD.md](CRONOLOGIA-ACTIVIDAD.md). Reconstruida con issues, commits, releases y runs; no es un acta de reunión.

## Cobertura de los requisitos oficiales

| Requisito de `egc.us.es` | Dónde está |
| --- | --- |
| Actas de reuniones | 12 actas en esta carpeta, con fecha, participantes y contexto |
| Decisiones importantes | Acuerdos numerados `2026-NN-NN` en cada acta |
| Justificación técnica | Alternativas, riesgos y enlaces a ADRs/documentos |
| Justificación organizativa | Roles, EGCFlow, revisión, ramas y releases |
| Trazabilidad | Issues, commits, runs, releases y documentos enlazados |
| Accesible para el profesorado | Repositorio público, Markdown, sin login |
| Actualizado según avanza el proyecto | Desde la constitución hasta la release `v0.4.1-m4` |

## Cronología del proyecto

| Fecha | Hito | Evidencia |
| --- | --- | --- |
| 14/10/2026 | Formación de equipos en clase de teoría | Web oficial del curso |
| 6/11/2026 | Sesión fundacional y acuerdos iniciales | [ACTA-2026-01](ACTA-2026-01.md) |
| 7/11/2026 | Acta fundacional AH-ACT-001 | [Acta pública](../acta-fundacional/acta-fundacional-publica.md) |
| 9/11/2026 | Primer seguimiento: entrega del acta | Web oficial del curso |
| 18/11/2026 | Cierre de M1 y primer corte de M2 | [ACTA-2026-04](ACTA-2026-04.md) |
| 23/11/2026 | Seguimiento de gestión del código e incidencias | [ACTA-2026-09](ACTA-2026-09.md) |
| 30/11/2026 | Seguimiento de pruebas y CI/CD; revisión externa | [ACTA-2026-11](ACTA-2026-11.md) |
| 1/12/2026 | Release `v0.3.0-m3` | [ACTA-2026-12](ACTA-2026-12.md) |
| 4/12/2026 | Release `v0.4.0-m4` | [ACTA-2026-12](ACTA-2026-12.md) |
| 5/12/2026 | Release `v0.4.1-m4` con fix de versionado | [ACTA-2026-12](ACTA-2026-12.md) |
| 11/12/2026 | Entrega del proyecto | Formulario oficial |
| 16/12/2026 | Defensa | Aula A4.33, tutor DRO |

## Decisiones que no pueden faltar

| Decisión | Acta | Documento |
| --- | --- | --- |
| ActionHub como dominio y no un hub YAML genérico | 01 | [Acta fundacional](../acta-fundacional/acta-fundacional-publica.md) |
| EGCFlow y revisión en issues | 01, 09 | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| fakenodo como servicio independiente | 02 | [ADR-005](../adr/ADR-005-fakenodo-servicio-independiente.md) |
| `BaseDataset` y separación UVL/workflow | 03, 04 | [ADR-006](../adr/ADR-006-base-dataset-version.md) |
| Paquete ZIP y validación L1/L2/L4 | 05, 10 | [Workflow package](../dominio/workflow-package.md) |
| `DatasetVersion` y Concept DOI | 06 | [ADR-007](../adr/ADR-007-versionado-concept-doi.md) |
| Explorador type-aware y filtros | 07, 10 | [Análisis explorer](../dominio/analisis_explorer.md) |
| Contador único por navegador | 08 | [Métricas](../dominio/metrics-audit.md) |
| EGCFlow sin PRs | 09 | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Cierre M3/M4 y releases | 11, 12 | [Release v0.4.1-m4](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4) |

## Cómo añadir una entrada

1. Copia el formato de un acta existente.
2. Usa `ACTA-2026-NN.md`, con el número siguiente.
3. Incluye fecha, tipo, participantes, contexto, acuerdos, acciones, riesgos y
   evidencia.
4. Numera los acuerdos como `2026-NN-NN`.
5. Enlaza issues, commits, documentos o runs; no dejes afirmaciones sin prueba.
6. Añádela a la tabla de este índice.
7. Si la decisión cambia una decisión anterior, enlaza ambas.

## Enlaces

- [Acta fundacional](../acta-fundacional/README.md)
- [Documentación del equipo](../README.md)
- [ADRs](../adr/README.md)
- [Kanban](../kanban/README.md)
- [Release de cierre](https://github.com/Action-Hub-EGC/actionhub/releases/tag/v0.4.1-m4)
- [Tablero](https://github.com/orgs/Action-Hub-EGC/projects/1)

## Estado

- **12 actas** registradas.
- **Cronología de actividad** con issues, commits, releases y runs.
- Contenido desde la constitución hasta la release `v0.4.1-m4`.
- Última actualización: 6 de diciembre de 2026.
- No hay actas inventadas ni reuniones sin evidencia.
- Pendiente: mantener el diario congelado después de la entrega.
