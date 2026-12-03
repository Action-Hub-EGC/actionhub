# ADR-003 · Validación en cuatro capas desacopladas

- **Estado:** Aceptada; L3 queda fuera del alcance de M3.
- **Fecha:** 6 de noviembre de 2026.
- **Decisores:** equipo ActionHub (Grupo 1).
- **Issues relacionados:** #2, #15, #16, #18.

## Contexto

Un workflow puede fallar por motivos muy distintos: YAML mal formado, esquema
inválido, expresiones incorrectas o prácticas inseguras. Mezclar todas las
comprobaciones en un único validador produce mensajes pobres y hace imposible
decidir qué errores bloquean la publicación.

## Decisión

Se separan cuatro capas:

| Capa | Qué comprueba | ¿Bloquea? | Implementación |
| --- | --- | --- | --- |
| **L1** | Sintaxis YAML, claves duplicadas, codificación | Sí | `ruamel.yaml`, `L1Validator` |
| **L2** | Esquema oficial de GitHub Actions | Sí | `jsonschema` + esquema vendoreado |
| **L3** | Análisis estático con `actionlint` | No en M3 | Fuera de alcance por #2 |
| **L4** | Reglas de seguridad SEC-01…SEC-04 y nota A–F | No | `L4SecurityEvaluator` |

El paquete solo pasa a `validated` si L1 y L2 son correctas. L4 se calcula
siempre y se muestra, pero no impide publicar: un workflow con nota F se publica
con una advertencia visible.

## Alternativas consideradas

1. **Un solo validador monolítico.** Menos código, pero mensajes mezclados y
   difícil de probar.
2. **Validar solo con el esquema oficial.** No detecta claves duplicadas ni
   problemas de seguridad.
3. **Bloquear por L4.** Habría impedido publicar workflows legítimos con notas
   bajas y habría convertido a ActionHub en un gate de seguridad, no en un
   registro.

## Consecuencias

**Positivas**

- Cada capa tiene pruebas y mensajes propios.
- Se puede añadir L3 más adelante sin tocar L1, L2 ni L4.
- La nota A–F es transparente y no impide la publicación.

**Negativas / riesgos**

- L3 no está implementada: hay workflows sintácticamente válidos que podrían
  fallar en GitHub Actions.
- L4 es heurística; no sustituye a un análisis de seguridad profesional.
- El esquema oficial se vendorea y hay que actualizarlo a mano.

## Evidencia

- `app/features/workflow/validation.py`.
- `app/features/workflow/security.py`.
- `app/features/workflow/package.py`.
- `app/features/workflow/tests/test_validation.py`.
- `app/features/workflow/tests/test_security.py`.
- `docs/dominio/workflow-package.md`.
