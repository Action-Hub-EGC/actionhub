# Checklist oficial de entrega y defensa

**ActionHub · EGC 2026/2027 · Equipo ActionHub**

Este documento resume las reglas publicadas por la asignatura y las convierte en
una lista accionable. No sustituye a la web oficial: si hay contradicción, manda
[egc.us.es](https://egc.us.es/).

## 1. Fechas y datos oficiales

| Elemento | Dato |
| --- | --- |
| Entrega del proyecto | **Viernes 11 de diciembre de 2026, 15:00** |
| Forma de entrega | Formulario online de la asignatura |
| Vídeo | **Máximo 10 minutos**, con **todos los miembros** |
| Contenido del vídeo | Funcionalidades principales de los WIs y dinámica de trabajo |
| Congelación | A partir de la entrega no se pueden hacer cambios en el repositorio |
| Defensa | **Miércoles 16 de diciembre de 2026, 12:50** |
| Aula | **A4.33** |
| Tutor | **DRO** |
| Formato de defensa | 5 min de sistema en local + 5 min de resultados + 10 min de cambio en vivo + 15 min de preguntas |
| Asistencia | Obligatoria; no asistir supone 0 puntos en el proyecto |

Fuentes:

- <https://egc.us.es/cursos/egc-20262027/documento/proyecto-en-equipo>
- <https://egc.us.es/static/uploads/Defensas.pdf>
- <https://egc.us.es/static/uploads/HojaEvaluacion.pdf>

## 2. Antes del 11/12 a las 15:00

### 2.1. Repositorio

- [ ] `main` y `trunk` apuntan al mismo commit de cierre.
- [ ] La release `v0.4.1-m4` está publicada.
- [ ] CI y Security del commit de cierre están en verde.
- [ ] CD staging está en verde y `/health` devuelve ese commit.
- [ ] La imagen GHCR está publicada y es accesible (pública o con login).
- [ ] No hay issues abiertas de M3.
- [ ] #76 está cerrada; #77 queda con el vídeo y el ensayo como únicas tareas.
- [ ] El tablero está actualizado.
- [ ] No hay secretos, tokens ni datos personales en el repositorio.
- [ ] `git status` está limpio.

### 2.2. Documentación

- [ ] README con estado, release, staging, GHCR y enlaces.
- [ ] `docs/README.md` es un índice completo.
- [ ] ADRs 001–010 escritos y enlazados.
- [ ] `docs/arquitectura.md` revisado.
- [ ] `docs/api.md` revisado.
- [ ] `docs/kanban/README.md` y `docs/kanban/catalogo.md` revisados.
- [ ] `docs/defensa/guia-estudio-actionhub.md` revisado.
- [ ] `docs/defensa/guion-video-10min.md` revisado.
- [ ] `docs/defensa/cambio-en-vivo.md` revisado.
- [ ] `docs/defensa/banco-preguntas.md` revisado.
- [ ] `ACTA-2026-12` actualizada con la release M4.
- [ ] La documentación se puede leer sin conexión.

### 2.3. Vídeo

- [ ] Guion de 10 minutos cerrado.
- [ ] Reparto de los seis miembros confirmado.
- [ ] Grabado en 1080p, audio limpio y sin datos personales.
- [ ] Se ven las funcionalidades principales: explorador, ficha, workflow,
      validación, versionado, DOI, badge, métricas, API, CI/CD y tablero.
- [ ] Se explica la dinámica EGCFlow: ramas, issues, revisión y merge.
- [ ] Todos los miembros participan con su voz y un rótulo con nombre/rol; no se exige cámara.
- [ ] Duración menor o igual a 10:00.
- [ ] Vídeo subido a una URL accesible para el profesorado.
- [ ] Enlace comprobado en una ventana privada.
- [ ] Enlace incluido en el formulario y en el README.

### 2.4. Formulario

- [ ] Formulario abierto y campos revisados.
- [ ] Nombre del proyecto: ActionHub.
- [ ] Equipo y miembros correctos.
- [ ] URL del repositorio.
- [ ] URL del vídeo.
- [ ] URL de la release.
- [ ] URL de staging.
- [ ] Confirmación de envío guardada (captura o correo).
- [ ] Enviado **antes** de las 15:00 del 11/12.

### 2.5. Congelación

- [ ] Tag `v0.4.1-m4` creado.
- [ ] Release publicada.
- [ ] Rama de cierre fusionada en `trunk` y `main`.
- [ ] No quedan ramas de tarea abiertas con cambios sin integrar.
- [ ] Se ha hecho una copia local del repositorio y de los artefactos.
- [ ] Se ha anotado el SHA de cierre.

## 3. Defensa del 16/12

### 3.1. Material impreso

- [ ] Hoja de evaluación impresa.
- [ ] Nombre del proyecto: ActionHub.
- [ ] Fecha: 16/12/2026.
- [ ] Tutor/a: DRO.
- [ ] Miembros y firmas de los seis.
- [ ] Valoración del esfuerzo personal de cada miembro.
- [ ] Valoración del equipo.
- [ ] Comentarios y observaciones.
- [ ] Varias copias por si se pierde una.

### 3.2. Equipos

- [ ] Cada miembro tiene ActionHub funcionando en local o contenedor.
- [ ] Cada miembro sabe arrancarlo sin depender de otro.
- [ ] Docker Desktop actualizado.
- [ ] Repositorio clonado y dependencias descargadas antes del día.
- [ ] Base de datos sembrada.
- [ ] Usuario de demo probado.
- [ ] Navegador con las pestañas preparadas.
- [ ] Portátil cargado y cargador.
- [ ] Adaptador HDMI/USB-C si hace falta.
- [ ] Móvil con datos como hotspot de respaldo.

### 3.3. Demo de 5 minutos

- [ ] Guion [`guion-demo.md`](guion-demo.md) ensayado.
- [ ] Reparto confirmado.
- [ ] Cronómetro.
- [ ] Datos sembrados y URLs comprobadas.
- [ ] Staging abierto para enseñar el CD.
- [ ] Vídeo de respaldo descargado en local.
- [ ] Capturas de respaldo en una carpeta.
- [ ] Plan B si falla la red, Docker o Render.

### 3.4. Cambio en vivo

- [ ] Runbook [`cambio-en-vivo.md`](cambio-en-vivo.md) ensayado.
- [ ] Cambio preparado y probado en local.
- [ ] Rama de defensa creada.
- [ ] Comandos copiados en un archivo de texto.
- [ ] CI y CD cronometrados.
- [ ] Plan B si el cambio no se despliega en 10 minutos.

### 3.5. Preguntas

- [ ] [`banco-preguntas.md`](banco-preguntas.md) estudiado.
- [ ] Cada miembro puede explicar su parte y el conjunto.
- [ ] Se conocen las limitaciones y no se ocultan.
- [ ] Se tienen a mano los runs, releases y documentos.

## 4. Reparto de la defensa

| Persona | Rol | Parte |
| --- | --- | --- |
| Marcos Á. Ayala | Jefe de proyecto | Intro, producto, cierre y preguntas de gestión |
| Rafael de la Rosa | DevOps | Arquitectura, staging, GHCR y CD |
| Jaime García-Castillejo | Desarrollador | Versionado, DOI, descargas y tests |
| José Fernando Gutiérrez | Desarrollador | Workflow, validación L1/L2/L4 y seguridad |
| Francisco Casasola | DevOps | CI, Security, cobertura y calidad |
| Alejandro Ramos | Desarrollador | Explorador, ficha, badge, métricas y API |

## 5. Minuto a minuto del día 16

| Hora | Acción |
| --- | --- |
| 11:30 | Llegar al aula, comprobar enchufes, proyector y red |
| 11:45 | Arrancar Docker y sembrar datos |
| 12:00 | Abrir pestañas y probar la demo completa |
| 12:20 | Repasar el cambio en vivo y el plan B |
| 12:40 | Silenciar móviles, cerrar notificaciones |
| 12:50 | Defensa |
| 13:10 | Cambio en vivo |
| 13:20 | Preguntas |
| 13:35 | Fin y entrega de la hoja |

## 6. Plan B

Si falla algo:

1. **Falla Docker local:** abrir el vídeo de respaldo en el minuto exacto.
2. **Falla la red:** usar el vídeo descargado y las capturas.
3. **Falla Render:** enseñar el run de CD y el `/health` en la captura.
4. **Falla el cambio en vivo:** explicar el flujo con la rama preparada y el
   run de CI; enseñar el commit y el deploy pregrabado.
5. **Falla un portátil:** otro miembro tiene el entorno instalado.

## 7. Criterio de éxito

- El proyecto está congelado, documentado y accesible.
- El vídeo se entregó antes de la fecha.
- Todos los miembros pueden explicar y ejecutar el sistema.
- La demo funciona en local y el CD se enseña en staging.
- El cambio en vivo se completa o se justifica con evidencia.
- No hay preguntas básicas sin respuesta.
