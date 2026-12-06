# Kanban de ActionHub

El tablero oficial es
[Action-Hub-EGC/projects/1](https://github.com/orgs/Action-Hub-EGC/projects/1).
Este documento explica cómo se usa y qué significa cada tarjeta. El catálogo
completo de issues está en [`catalogo.md`](catalogo.md).

## 1. Columnas

| Columna | Qué significa | Regla |
| --- | --- | --- |
| **Backlog** | Idea o trabajo sin definir | No se empieza hasta cumplir DoR |
| **Ready** | Definida, estimada y sin bloqueos | Puede asignarse |
| **In progress** | Alguien trabaja en ella | WIP máximo: 1 por persona |
| **In review** | Rama terminada, pendiente de revisión | Revisor distinto del autor |
| **Done** | Integrada, verificada y con evidencia | No se reabre sin motivo |

No se usa **Blocked** como columna permanente: si una tarjeta espera a otra, se
queda en `Ready` con la etiqueta `blocked` y la línea `Depends on`.

## 2. Tipos de tarjeta

- **WI:** work item del curso (`WI-newdataset`, `WI-fakenodo`, `WI-196`,
  `WI-197`, `WI-194`, `WI-213`, `WI-192`, `WI-214`).
- **Enabler:** trabajo transversal necesario para entregar (`E-00`…`E-06`).
- **QA:** revisión, corrección o deuda de calidad.
- **Documentación:** ADR, API, guía, acta o diario.

## 3. Etiquetas

| Etiqueta | Uso |
| --- | --- |
| `type:feature`, `type:bug`, `type:docs`, `type:infra`, `type:test`, `type:chore` | Tipo |
| `area:model`, `area:ui`, `area:validation`, `area:ci`, `area:docs`, `area:testing`, `area:setup` | Área |
| `priority:p0`, `priority:p1`, `priority:p2` | Urgencia |
| `scope:minimum`, `scope:extra` | Compromiso del acta |
| `wi:177`, `wi:178`, `wi:192`, `wi:194`, `wi:196`, `wi:197`, `wi:213`, `wi:214` | Work item |
| `blocked` | Espera una dependencia |

## 4. Definición de listo (DoR)

Una tarjeta puede pasar a `Ready` solo si tiene:

- descripción y contexto;
- criterios de aceptación verificables;
- dependencias identificadas;
- estimación de tres días o menos;
- responsable y persona de apoyo;
- hito asignado.

## 5. Definición de terminado (DoD)

Una tarjeta pasa a `Done` solo si:

- el cambio está integrado en `trunk`;
- los tests pasan y la cobertura no baja;
- el CI está verde;
- la documentación o el changelog se actualizan;
- otra persona ha revisado la rama y lo ha dejado en la issue;
- la issue se cierra con evidencia: commit, run, URL o documento.

## 6. EGCFlow 0 PR

El equipo no usa pull requests. El flujo es:

1. Rama `feature/<issue>-<slug>` desde `trunk`.
2. Commits `tipo(ámbito): descripción (#issue)`.
3. La issue pasa a `In review` y se asigna a otra persona.
4. El revisor examina `git diff trunk...<rama>` y comenta en la issue.
5. Si se aprueba, el autor rebasa sobre `trunk`, espera CI verde y hace
   `git merge --ff-only`.
6. Borra la rama, cierra la issue con el commit y actualiza el tablero.

Los 28 pull requests que aparecen en el tablero son **históricos** de M1/M2,
antes de adoptar EGCFlow 0 PR. No se borran porque son evidencia de la etapa
anterior; el flujo vigente está en [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

## 7. Evidencia

Cada tarjeta cerrada debe enlazar al menos una de estas pruebas:

- commit de integración;
- run de `CI pipeline`, `Security` o `CD staging`;
- release;
- documento del repositorio;
- captura o URL de staging.

El catálogo muestra el estado y el hito. La evidencia concreta vive en la issue
y en el [diario del equipo](../diario/).

## 8. Instantánea del tablero

A 3 de diciembre de 2026:

| Métrica | Valor |
| --- | --- |
| Elementos totales | 108 |
| Issues reales | 80 |
| Pull requests históricos | 28 |
| Done | 107 |
| In progress | 1 (#77) |
| Issues M3 abiertas | 0 |
| Issues M4 abiertas | 1 (#76) |
| Issues M5 abiertas | 1 (#77) |

El hito M3 se cierra con la release `v0.3.0-m3`. M4 se cierra con la release
`v0.4.1-m4` y M5 con la defensa del 16/12/2026.

## 9. Cómo leer una tarjeta

```text
[WI-196] UI: new version flow (add, replace, remove files)
├── Descripción: qué necesita el usuario
├── Criterios: qué debe cumplirse
├── Parent: issue padre
├── Depends on: issues que deben cerrarse antes
├── Branch: rama de trabajo
├── Estimate: días
├── Owner / Support: quién y quién revisa
└── Milestone: M3 · Calidad
```

## 10. Enlaces

- [Tablero](https://github.com/orgs/Action-Hub-EGC/projects/1)
- [Issues](https://github.com/Action-Hub-EGC/actionhub/issues)
- [Milestones](https://github.com/Action-Hub-EGC/actionhub/milestones)
- [Catálogo completo](catalogo.md)
- [Contribución](../../CONTRIBUTING.md)
