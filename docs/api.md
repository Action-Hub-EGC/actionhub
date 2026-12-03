# API de ActionHub

ActionHub expone una API REST de solo lectura para datasets y varias rutas de
salud. La API no requiere autenticación: solo publica datos que ya son visibles
en el catálogo. `POST`, `PUT` y `DELETE` sobre `/api/v1/datasets` responden
**405**: las rutas de escritura (`/dataset/upload`, `/workflow/upload`,
`/dataset/<id>/new-version`, `/workflow/<id>/publish`) son **HTML con sesión y
CSRF**, no forman parte de esta API.

Base local: `http://localhost`. Base staging:
`https://actionhub-staging.onrender.com`.

## 1. `GET /api/v1/datasets/`

Devuelve los datasets UVL y los workflows, con sus archivos y sus contadores.
El serializer es el mismo para ambos tipos.

**Ejemplo**

```bash
curl -s http://localhost/api/v1/datasets/ | jq
```

**Respuesta 200**

```json
{
  "items": [
    {
      "dataset_id": 1,
      "created": "2026-11-20T10:15:00",
      "name": "secure-node-ci",
      "doi": "http://localhost/doi/10.1234/workflow1",
      "files": [
        {
          "file_id": 7,
          "file_name": "actionhub.yaml",
          "size": "1.2 KB"
        }
      ],
      "counts": {
        "downloads": 3,
        "views": 12
      }
    }
  ]
}
```

| Campo | Tipo | Significado |
| --- | --- | --- |
| `dataset_id` | entero | Identificador interno |
| `created` | ISO 8601 | Fecha de creación |
| `name` | texto | Título del dataset |
| `doi` | URL | DOI público, o URL del dataset sin publicar |
| `files` | lista | Archivos de la versión actual |
| `files[].file_id` | entero | ID del `Hubfile` |
| `files[].file_name` | texto | Nombre original |
| `files[].size` | texto | Tamaño legible (`2.0 KB`) |
| `counts.downloads` | entero | Descargas únicas contadas |
| `counts.views` | entero | Visitas únicas contadas |

`counts` se calcula en lote para toda la lista: no hay una consulta por dataset.

## 2. `GET /api/v1/datasets/<id>`

Devuelve un dataset concreto.

```bash
curl -s http://localhost/api/v1/datasets/1 | jq
```

**Respuesta 200**

```json
{
  "dataset_id": 1,
  "created": "2026-11-20T10:15:00",
  "name": "secure-node-ci",
  "doi": "http://localhost/doi/10.1234/workflow1",
  "files": [],
  "counts": {
    "downloads": 3,
    "views": 12
  }
}
```

**Respuesta 404**

```json
{"message": "DataSet not found"}
```

El nombre `DataSet` se conserva por compatibilidad con UVLHub. El recurso sirve
tanto datasets UVL como workflows.

**Nota:** la API es de catálogo y no exige sesión. Incluye datasets publicados y
borradores; no es una API de «solo publicados». Si se necesita una API pública
estricta, hay que filtrar por `DSMetaData.dataset_doi` y decidir qué hacer con
los borradores.

## 3. `GET /api/v1/datasets/<id>/stats`

Devuelve totales y serie mensual de descargas y visitas. Es el endpoint del
panel de métricas y del trabajo opcional #70.

```bash
curl -s http://localhost/api/v1/datasets/1/stats | jq
```

**Respuesta 200**

```json
{
  "dataset_id": 1,
  "total": {
    "downloads": 3,
    "views": 12
  },
  "monthly": [
    {"month": "2026-11", "downloads": 1, "views": 4},
    {"month": "2026-12", "downloads": 2, "views": 8}
  ]
}
```

- `monthly` empieza en el mes de creación del dataset y termina en el mes actual.
- Los meses sin actividad aparecen con ceros.
- `total` es exactamente el mismo contador que `counts` en los otros endpoints.
- Funciona para UVL y workflow.

**Respuesta 404**

```json
{"message": "Dataset not found"}
```

## 4. `GET /health`

Sonda de salud para Render, el CD y el smoke test. Es pública, no usa sesión y
no se cachea.

```bash
curl -s http://localhost/health | jq
```

**Respuesta 200**

```json
{
  "status": "ok",
  "commit": null,
  "db": "ok"
}
```

**Respuesta 503** si la base de datos no responde:

```json
{
  "status": "error",
  "commit": null,
  "db": "error"
}
```

En Render, `commit` es el SHA desplegado (`RENDER_GIT_COMMIT`). En local es
`null`. La cabecera `Cache-Control: no-store` evita respuestas cacheadas.

## 5. `GET /workflow/health`

Sonda interna de la feature de workflows.

```json
{"status": "ok", "feature": "workflow"}
```

No se usa para el CD; el health real es `/health`.

## 6. `POST /webhook/deploy`

Webhook opcional de despliegue. No se usa en staging (allí se usa el Deploy Hook
de Render), pero está disponible si se configura `WEBHOOK_TOKEN`.

```bash
curl -X POST http://localhost/webhook/deploy \
  -H "Authorization: Bearer $WEBHOOK_TOKEN"
```

| Situación | Código | Cuerpo |
| --- | --- | --- |
| Token correcto | 200 | `Deployment successful` |
| Token incorrecto | 403 | `Unauthorized` |
| `WEBHOOK_TOKEN` no configurado | 503 | `{"error": "Webhook token is not configured"}` |

La comparación usa `hmac.compare_digest` para evitar ataques de tiempo.

## 7. Rutas HTML relevantes

Aunque no son API JSON, el tribunal puede pedir explicarlas:

| Ruta | Método | Qué hace |
| --- | --- | --- |
| `/` | GET | Portada con últimos datasets y totales |
| `/explore` | GET/POST | Buscador con filtros y URL compartible |
| `/doi/<doi>/` | GET | Ficha pública; resuelve Concept DOI y DOI de versión |
| `/doi/<doi>/badge.svg` | GET | Badge SVG con nota A–F |
| `/dataset/upload` | GET/POST | Subida de dataset UVL |
| `/dataset/<id>/new-version` | GET | Editor de nueva versión |
| `/dataset/download/<id>` | GET | ZIP de la última versión |
| `/dataset/download/<id>/v/<n>` | GET | ZIP de una versión concreta |
| `/workflow/upload` | GET/POST | Subida de paquete de workflow |
| `/workflow/<id>` | GET | Ficha del workflow |
| `/workflow/<id>/publish` | POST | Publicar con DOI |
| `/workflow/<id>/download` | GET | ZIP del workflow |
| `/workflow/<id>/v/<n>/download` | GET | ZIP de una versión |
| `/profile/summary` | GET | Panel de métricas del propietario |
| `/login`, `/signup/`, `/logout` | GET/POST | Autenticación |

## 8. Códigos de error y convenciones

- `200`: correcto.
- `302`: redirección (login, publicación, DOI mapeado).
- `400`: formulario inválido o petición mal formada.
- `403`: el usuario no es propietario o el token no es válido.
- `404`: dataset, DOI, versión o archivo inexistente.
- `503`: base de datos caída o webhook sin configurar.

La API no devuelve detalles internos de excepciones. Los errores de validación
de paquetes se muestran en la web con archivo, campo y línea cuando están
disponibles.

## 9. Ejemplos con `jq`

```bash
# Nombres y descargas de todos los datasets
curl -s http://localhost/api/v1/datasets/ \
  | jq -r '.items[] | "\(.name)\t\(.counts.downloads) descargas"'

# Totales de un dataset
curl -s http://localhost/api/v1/datasets/1/stats | jq '.total'

# Último mes de la serie
curl -s http://localhost/api/v1/datasets/1/stats | jq '.monthly[-1]'

# Comprobar staging y su commit
curl -s https://actionhub-staging.onrender.com/health | jq
```

## 10. Referencias

- `app/features/dataset/api.py`.
- `app/features/dataset/tests/test_integration.py`.
- `app/features/metrics/tests/test_stats.py`.
- `app/features/public/routes.py`.
- `app/features/public/tests/test_health.py`.
- `app/features/webhook/routes.py`.
