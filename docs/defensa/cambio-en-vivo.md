# Cambio en vivo · runbook de 10 minutos

**ActionHub · defensa del 16/12/2026 · A4.33**

La asignatura pide que el tutor proponga un cambio pequeño y que el equipo lo
explique, lo implemente y lo despliegue en **10 minutos**. Este documento deja el
camino preparado y ensayado.

## 1. Regla de oro

No se toca la release de entrega. El cambio de defensa:

- se hace en una rama `feature/77-cambio-defensa`;
- se prueba en local;
- se integra en `trunk` con `--ff-only`;
- se despliega en staging;
- **no** se etiqueta ni se mueve `v0.4.0-m4`.

Si el tutor pide que el cambio quede en `main`, se hace después de la defensa y
se documenta. La release entregada no se mueve.

## 2. Cambio recomendado

**Texto de la portada.** Es el cambio más seguro: una línea, sin lógica, sin
migración y visible en segundos.

Archivo:

```text
app/features/public/templates/public/index.html
```

Texto actual:

```text
Workflows de GitHub Actions, versionados y citables.
```

Texto de ejemplo:

```text
Workflows de GitHub Actions, versionados, validados y citables.
```

Si el tutor pide otro texto, se sustituye el mismo bloque. Si pide un color o un
botón, se cambia la clase de Bootstrap o el `href`; el flujo es idéntico.

## 3. Preparación previa (día anterior)

- [ ] Stack local arrancado y sembrado.
- [ ] `trunk` limpio y actualizado.
- [ ] CI de `trunk` en verde.
- [ ] Staging despierto y `/health` con el commit de `trunk`.
- [ ] Rama de defensa **no** creada todavía (se crea en directo).
- [ ] Comandos copiados en `docs/defensa/chuleta-cambio.txt`.
- [ ] Cronómetro.
- [ ] Dos personas: una teclea, otra narra.
- [ ] Captura del estado inicial de la portada.
- [ ] Plan B: vídeo de 30 s con el cambio ya desplegado.

## 4. Minuto a minuto

| Minuto | Acción | Responsable |
| --- | --- | --- |
| 0:00 | El tutor propone el cambio; se repite en voz alta | Marcos |
| 0:20 | Se abre el archivo y se localiza la línea | Alejandro |
| 0:40 | Se edita el texto | Alejandro |
| 1:00 | Se recarga localhost y se enseña el cambio | Alejandro |
| 1:30 | Test rápido de la feature | Jaime |
| 2:00 | Commit y push de la rama | Rafael |
| 2:30 | Se enseña el CI en marcha | Paco |
| 6:00 | CI verde; merge `--ff-only` a `trunk` | Rafael |
| 6:30 | Push a `trunk`; se dispara CD staging | Rafael |
| 7:00 | Se explica `/health` y el smoke | Marcos |
| 9:00 | Staging sirve el cambio | Alejandro |
| 9:30 | Se enseña la URL y el commit | Marcos |
| 10:00 | Cierre | Marcos |

## 5. Comandos

### 5.1. Crear la rama

```bash
git switch trunk
git pull --ff-only origin trunk
git switch -c feature/77-cambio-defensa
```

### 5.2. Editar el texto

PowerShell:

```powershell
python -c "from pathlib import Path; p=Path('app/features/public/templates/public/index.html'); s=p.read_text(encoding='utf-8'); s=s.replace('Workflows de GitHub Actions, versionados y citables.', 'Workflows de GitHub Actions, versionados, validados y citables.'); p.write_text(s, encoding='utf-8')"
```

Git Bash / Linux:

```bash
python - <<'PY'
from pathlib import Path
p = Path('app/features/public/templates/public/index.html')
s = p.read_text(encoding='utf-8')
s = s.replace(
    'Workflows de GitHub Actions, versionados y citables.',
    'Workflows de GitHub Actions, versionados, validados y citables.',
)
p.write_text(s, encoding='utf-8')
PY
```

### 5.3. Ver el cambio en local

El contenedor de desarrollo monta el repositorio. Al guardar, Flask recarga solo.
Abrir <http://localhost> y recargar con `Ctrl+F5`.

Si no recarga:

```bash
docker compose -f docker/docker-compose.dev.yml restart web
```

### 5.4. Test rápido

```bash
docker compose -f docker/docker-compose.dev.yml exec -T web \
  pytest app/features/public/tests -q
```

Si el cambio toca una plantilla de dataset:

```bash
docker compose -f docker/docker-compose.dev.yml exec -T web \
  pytest app/features/dataset/tests -q
```

No se lanza toda la suite: el CI completo se encarga.

### 5.5. Commit y push

```bash
git add app/features/public/templates/public/index.html
git commit -m "feat(ui): actualizar mensaje de portada para la defensa (#77)"
git push -u origin feature/77-cambio-defensa
```

### 5.6. Ver el CI

```bash
gh run list --branch feature/77-cambio-defensa --limit 1
gh run watch $(gh run list --branch feature/77-cambio-defensa --limit 1 --json databaseId --jq '.[0].databaseId') --exit-status
```

En la web: `Actions → CI pipeline → run de la rama`.

### 5.7. Merge y despliegue

```bash
git switch trunk
git pull --ff-only origin trunk
git merge --ff-only feature/77-cambio-defensa
git push origin trunk
```

El push a `trunk` dispara `CD staging`. Verlo:

```bash
gh run list --workflow "CD staging" --branch trunk --limit 1
gh run watch $(gh run list --workflow "CD staging" --branch trunk --limit 1 --json databaseId --jq '.[0].databaseId') --exit-status
```

### 5.8. Verificar staging

```bash
curl -s https://actionhub-staging.onrender.com/health | jq
curl -s https://actionhub-staging.onrender.com/ | grep -o "Workflows de GitHub Actions[^<]*"
```

Abrir la portada en el navegador y recargar sin caché.

### 5.9. Limpiar

```bash
git push origin --delete feature/77-cambio-defensa
git branch -d feature/77-cambio-defensa
```

## 6. Si el tutor pide otro cambio

| Petición | Archivo | Cambio | Riesgo |
| --- | --- | --- | --- |
| Texto de portada | `app/features/public/templates/public/index.html` | `replace` de una frase | Muy bajo |
| Texto de un botón | misma plantilla | cambiar el label | Muy bajo |
| Color de un botón | misma plantilla | `btn-primary` → `btn-success` | Muy bajo |
| Texto de la ficha | `app/features/dataset/templates/dataset/view_dataset.html` | cambiar un `<h3>` | Bajo |
| Texto del badge | `app/features/dataset/badge.py` | cambiar el label | Bajo; ejecutar tests de badge |
| Nuevo filtro | `app/features/explore/filters.py` | registrar filtro | Medio; no hacerlo en 10 min |
| Nueva validación | `app/features/workflow/security.py` | nueva regla | Alto; explicarlo, no implementarlo |

Si el cambio es de riesgo medio o alto, la respuesta correcta es: «lo haríamos
así, pero no lo mergeamos en 10 minutos; necesitamos tests y revisión». El
tribunal valora más el criterio que un atajo.

## 7. Plan B

### Si el CI tarda más de 4 minutos

1. Enseñar el run en curso y el commit.
2. Enseñar el cambio en local.
3. Enseñar un run anterior de CD staging en verde.
4. Explicar que el CD es automático y que el commit ya está en la cola.

### Si Render no despliega

1. Enseñar `/health` actual y el commit anterior.
2. Enseñar el Deploy Hook en el run.
3. Enseñar el smoke test anterior.
4. Abrir el vídeo de respaldo del cambio desplegado.

### Si falla la red

1. Abrir el vídeo de respaldo.
2. Enseñar las capturas del cambio, CI y staging.
3. Explicar el flujo con el run grabado.

### Si falla el portátil

Otro miembro tiene el entorno y la rama. La demo no depende de una sola
máquina.

## 8. Frases para el tribunal

- «El cambio es una línea de plantilla; no toca lógica ni datos.»
- «Primero lo vemos en local porque el contenedor monta el repositorio.»
- «El CI completo tarda unos cuatro minutos; el test rápido es solo una
  comprobación local.»
- «El merge es `--ff-only` para mantener la historia lineal.»
- «El CD espera al CI del mismo SHA; no despliega si el CI no está verde.»
- «`/health` devuelve el commit desplegado; así sabemos que Render sirve
  exactamente lo que hemos fusionado.»
- «La release de entrega no se mueve; esto es un cambio de defensa en `trunk` y
  staging.»

## 9. Ensayo

Hacer al menos dos ensayos completos:

1. **Ensayo técnico:** cronómetro, sin público, con fallo simulado de Render.
2. **Ensayo con público:** una persona hace de tutor y pide un cambio distinto.

Anotar:

- tiempo de edición;
- tiempo de tests;
- tiempo de CI;
- tiempo de merge;
- tiempo de CD;
- tiempo de verificación;
- qué falló.

El objetivo es **terminar en 9:30**, no en 10:00.
