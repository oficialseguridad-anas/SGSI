# Estado del proyecto — SGSI ISO/IEC 27001:2022 (ANAS WAYUU EPSI)

Documento de referencia para retomar el proyecto en cualquier momento, sin depender
de que Claude recuerde la conversación anterior. **Este archivo se debe mantener
actualizado en cada sesión** — al terminar cambios relevantes (nuevo módulo,
decisión de diseño, cambio de flujo, pendiente nuevo), reflejarlos aquí.

Última actualización: 2026-09-22 (agregado módulo de Revisión por la Dirección,
cláusula 9.3; el modelo/módulo `Empleado` como directorio de personas separado
de `Usuario`; descarga de evidencia por cada acta finalizada — **terminó como
.docx rellenando la plantilla Word oficial real, no PDF**; backups
automáticos diarios de SQL Server + media + código de la aplicación, con botón de
ejecución manual en el frontend y aviso por correo; y el módulo de **Auditoría
Interna (cláusula 9.2)** completo — Matriz de Priorización, Programa Anual,
Auditorías con Plan/Cronograma/Checklist, conectado al módulo de Hallazgos ya
existente, con la auditoría real de diciembre 2025 cargada (Plan + Informe +
Checklist reales, 40 hallazgos, 119 items) y su informe descargable en Word
**y en Excel con el formato real FO-860-22** — ver sección 5).

## 0. Opinión sobre cobertura frente a la norma (para retomar el roadmap)

En 2026-09-22 se le dio al usuario una evaluación honesta de qué tanto este
proyecto sirve como SGSI real frente a ISO/IEC 27001:2022, con una lista
priorizada de ajustes/mejoras/creaciones. Resumen para no repetir el análisis
desde cero en la próxima sesión:

- **🔴 Crítico (ambos resueltos):**
  1. ~~Revisión por la Dirección (9.3)~~ — **hecho** en esta sesión (ver
     sección 5).
  2. ~~Backups automáticos de SQL Server~~ — **hecho** en esta sesión (base de
     datos + carpeta `media`, diario 2 a.m., retención de 14) — falta solo que
     el usuario registre la Tarea Programada de Windows como Administrador
     (un comando, ver sección 5, "Backups automáticos").
- **🟠 Importante:**
  3. ~~Programa de auditoría interna (9.2)~~ — **hecho** en esta sesión: Matriz
     de Priorización + Programa Anual + Auditorías (Plan/Cronograma/
     Checklist) + informe en Word, conectado al módulo de Hallazgos ya
     existente (ver sección 5, "Auditoría Interna").
  4. Desconexión entre "Controles (SoA)" y "Seguimiento Anexo A": son dos
     fuentes de verdad separadas sobre si un control está implementado — no
     están cruzadas.
  5. Registro de requisitos legales/contractuales (5.31) como matriz viva
     (hoy solo es una pregunta de checklist genérica).
  6. Registro de proveedores (5.19-5.23): 5 controles de Anexo A sin un
     maestro de datos "Proveedor" al que amarrar la evidencia.
- **🟡 Recomendable:** trazabilidad de cambios (audit trail) — **corrección**:
  ya existe el modelo `BitacoraAccion` en `apps/accounts/models.py` (usuario,
  timestamp, `content_type`/`object_id` genéricos, acción CREATE/UPDATE/
  DELETE/APPROVE/CLOSE, `detalle` JSON), pero **no está conectado a nada** —
  ningún viewset lo llena (`grep BitacoraAccion.objects.create` no da
  resultados fuera de la definición del modelo). Si se retoma este punto, la
  tarea real es "conectar `BitacoraAccion` a los viewsets", no "diseñar un
  audit trail desde cero". Dashboard de "madurez del SGSI" combinando SoA +
  checklists + riesgos + objetivos sigue sin empezar.
- **Extra no listado originalmente, resuelto en 2026-09-22**: el usuario notó
  que casi todos los campos "responsable"/"revisor"/"preside" en el proyecto
  apuntan a `Usuario` (cuenta de acceso al sistema), obligando a crear una
  cuenta con login solo para poder *nombrar* a alguien (ej. un gerente que
  preside una Revisión por la Dirección pero nunca entra a la app). Se
  resolvió con un modelo `Empleado` nuevo — ver sección 5 ("Empleados: un
  directorio de personas separado de Usuario"). Se aplicó primero solo a
  Revisión por la Dirección; **hay que preguntar al usuario, módulo por
  módulo, antes de migrar los demás campos "responsable" existentes** (no
  hacerlo de oficio: son migraciones de esquema sobre tablas con datos reales).
- Si el usuario pide seguir el roadmap, preguntar cuál de estos sigue antes
  de asumir — no repetir automáticamente el orden sugerido.

## 1. Qué es esto

Aplicación web de Sistema de Gestión de Seguridad de la Información (SGSI) para
ANAS WAYUU EPSI, alineada a ISO/IEC 27001:2022. Módulos activos (ver menú lateral
real en `frontend/src/shared/layout/Shell.tsx`):

Dashboard, Activos, Riesgos, Controles (Anexo A / SoA), Seguimiento Anexo A
(Organizacionales / Personas / Físicos / Tecnológicos), Hallazgos de auditoría,
Matriz de incidentes, Documentos, Indicadores, Objetivos, Revisión por la
Dirección, Empleados, Usuarios, Seguridad (2FA).

## 2. Stack técnico

- **Backend:** Django 6.1 + Django REST Framework, servido con `waitress` (no
  `runserver`). Autenticación JWT (`rest_framework_simplejwt`), 2FA (TOTP con
  `pyotp` y OTP por correo).
- **Base de datos:** SQL Server 2022 en un contenedor Docker (`sgsi-sqlserver`).
  Backend se conecta vía `mssql-django` + `pyodbc`. El motor se selecciona con
  `DB_ENGINE` en `backend/.env` (`mssql` es el actual).
- **Frontend:** React 19 + TypeScript + Vite + antd v6 + `@tanstack/react-query`
  v5 + `react-router-dom` v7 + `axios`. Gráficas con **Apache ECharts**
  (`echarts` + `echarts-for-react`), siguiendo el skill interno de dataviz
  (paleta categórica fija de 8 tonos validada por daltonismo/contraste — ver
  `frontend/src/features/dashboard/components/*` para el patrón). Vista previa
  de Excel con `xlsx` (SheetJS) — **instalado desde el CDN oficial de SheetJS**
  (`https://cdn.sheetjs.com/xlsx-0.20.3/xlsx-0.20.3.tgz`), NO desde el registro
  de npm: la versión de npm (`xlsx@0.18.5`) tiene 2 vulnerabilidades conocidas
  sin parche (ReDoS + prototype pollution); la de SheetJS CDN sí está corregida.
  Si se necesita actualizar esa librería, repetir el mismo patrón (nunca volver
  al paquete `xlsx` del registro de npm sin verificar antes con `npm audit`).
- **Branding institucional:** colores tomados de epsianaswayuu.com en
  `frontend/src/shared/theme/brand.ts` (`BRAND.tealDark` = fondo del menú lateral
  Y del header superior — ambos deben ir siempre del mismo color, es una
  decisión explícita del usuario). Logo en `frontend/public/logo-anaswayuu.png`,
  usado también como favicon (`frontend/index.html`) y título de pestaña
  "SGSI ANAS WAYUU EPSI".

## 3. Cómo iniciar todo ("inicia proyecto")

Ritual verificado y usado en todas las sesiones recientes:

### 3.1 Docker Desktop + SQL Server

```bash
docker ps --filter name=sgsi-sqlserver
```

Si Docker Desktop no está corriendo, lanzarlo y esperar (puede tardar hasta
~100s en aceptar comandos):

```powershell
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

Reintentar `docker ps` cada 5s hasta que responda, luego verificar salud:

```bash
docker inspect --format='{{.State.Health.Status}}' sgsi-sqlserver
```

hasta que devuelva `healthy`.

### 3.2 Backend (puerto 8000) y Frontend (puerto 5173)

Se lanzan en background con `nohup` + `disown` (Git Bash), no en foreground:

```bash
cd backend && nohup ./venv/Scripts/waitress-serve.exe --host=0.0.0.0 --port=8000 config.wsgi:application > backend.log 2>&1 & disown
cd frontend && nohup npm run dev > frontend.log 2>&1 & disown
```

Verificar con curl (esperar `401` en un endpoint autenticado del backend — es la
respuesta correcta sin token — y `200` en el frontend):

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8000/api/v1/riesgos/
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5173/
```

Si alguno no responde, reintentar tras unos segundos (el arranque de waitress y
de Vite no es instantáneo). Entrar a **http://localhost:5173**.

### 3.3 Problema recurrente

A veces quedan procesos `waitress-serve.exe` "zombis" de sesiones anteriores
ocupando el puerto 8000. Antes de reiniciar el backend, revisar y matar:

```powershell
Get-CimInstance Win32_Process -Filter "Name='waitress-serve.exe'" | Select-Object -ExpandProperty ProcessId
Stop-Process -Id <ese_numero> -Force
```

## 4. Estructura de módulos

| Módulo | Backend (`backend/apps/`) | Frontend (`frontend/src/features/`) |
|---|---|---|
| Cuentas / 2FA / Usuarios / Empleados | `accounts` | `accounts` |
| Activos | `activos` | `activos` |
| Riesgos | `riesgos` | `riesgos` |
| Controles (Anexo A / SoA) | `controles` | `controles` |
| Seguimiento Anexo A (checklist Personas, etc.) | `revisiones` (p.ej. `RevisionPersonas`, checklist) | `seguimientoAnexoA` |
| Hallazgos de auditoría | `auditorias` (`Hallazgo`, `SeguimientoHallazgo`, `TipoHallazgo`) | `auditorias` |
| Matriz de incidentes | `incidentes` (`Incidente`, `ArchivoAdjuntoIncidente`) | `incidentes` |
| Documentos (con control de versiones) | `documentos` (`Documento`, `VersionDocumento`) | `documentos` |
| Indicadores | `indicadores` (`Indicador`, `SeguimientoIndicador`) | `indicadores` |
| Objetivos | `objetivos` (`Objetivo`, `ActividadObjetivo`) | `objetivos` |
| Revisión por la Dirección (9.3) | `revisiones` (`RevisionDireccion`, `CompromisoRevisionDireccion`) | `revisionDireccion` |
| Dashboard / gráficas | — (consume varias APIs) | `dashboard` |

## 5. Decisiones de diseño importantes (para no reinventar ni deshacer sin querer)

### Activos
- Relación real `Proceso → Dirección (1-N) → Activo`. Al crear un activo solo se
  elige la Dirección; el Proceso se deriva y se muestra en la lista.
- `codigo` se autogenera (0001, 0002...) y no se muestra en el formulario.
- Criticidad = suma de Confidencialidad+Integridad+Disponibilidad
  (Baja=1/Media=2/Alta=3): ≤3 Baja, 4-7 Media, 8-9 Alta.
- `Propietario`/`Custodio` son texto libre (no FK a Usuario — decisión explícita).
- **Tarjetas KPI** (`ActivosPage.tsx`) agrupadas por **Proceso** (catálogo
  dinámico, no un enum fijo): tarjeta "Total" + una por proceso presente en los
  datos (+ "Sin proceso asignado" si aplica), ordenadas de mayor a menor
  cantidad, con la misma paleta cíclica de 7 colores que ya usa
  `GraficaHallazgosPorProceso` en el Dashboard. Cada tarjeta clicable filtra la
  tabla (toggle); además cada tarjeta muestra un **desglose por Criticidad**
  (Alta/Media/Baja) debajo del número.

### Activos — Revisiones semestrales (trazabilidad ISO 27001 A.5.9)
- Requisito del usuario: revisa la matriz de activos cada semestre y quería una
  "traza"/"foto" de cómo estaba cada activo en cada revisión (por proceso,
  estado, criticidad), no solo el estado actual.
- Modelos nuevos en `backend/apps/activos/models.py`:
  `RevisionSemestralActivos` (periodo único p.ej. `"2026-S1"`, fecha_revision,
  realizada_por FK a Usuario, observaciones) y `SnapshotActivo` (una fila por
  cada Activo existente al momento de cerrar la revisión, con **todos los
  campos copiados como valores planos**, no como referencias — así el
  histórico no cambia si el Activo original se edita o se elimina después;
  `activo_original` es un FK opcional solo para trazabilidad, `on_delete=SET_NULL`).
- Al crear una `RevisionSemestralActivos` (`POST /api/v1/revisiones-activos/`),
  `RevisionSemestralActivosViewSet.perform_create` recorre **todos** los
  Activos (incluye `RETIRADO`, es una foto completa) y hace `bulk_create` de un
  `SnapshotActivo` por cada uno. `GET /api/v1/snapshots-activo/?revision=<id>`
  lista la foto de una revisión puntual (filtrable también por
  `estado`/`criticidad`/`tipo_activo`/`clase_activo`/`etiquetado`).
- Frontend: `frontend/src/features/activos/pages/RevisionesActivosPage.tsx`
  (ruta `/activos/revisiones`, accesible desde un botón "Revisiones
  semestrales" en `ActivosPage`). Lista las revisiones cerradas + botón para
  cerrar una nueva (con periodo sugerido automáticamente: `<año>-S1` si el mes
  actual es ≤ junio, si no `<año>-S2` — función `periodoActual()`). "Ver foto"
  abre un `Drawer` (`DetalleRevisionDrawer`) con las mismas tarjetas KPI +
  desglose por criticidad + filtro por proceso que ya tiene `ActivosPage`, pero
  sobre los `SnapshotActivo` de esa revisión en vez de los Activos en vivo — es
  de solo lectura (sin acciones de editar/eliminar activos individuales).
- Probado end-to-end con Django shell + DRF APIClient (crear revisión con los
  200 activos reales → 200 snapshots generados → filtro por criticidad ALTA →
  limpieza), sin dejar datos de prueba.

### Activos — Reporte Excel filtrable por criterios
- Botón "Descargar Excel" en `ActivosPage` abre
  `frontend/src/features/activos/components/ExportarActivosModal.tsx`: permite
  elegir criterios (Proceso, Dirección, Criticidad, Estado — multi-select,
  cada uno opcional) y descarga un `.xlsx` solo con los activos que cumplen
  **todos** los criterios elegidos (AND entre criterios, OR dentro de cada
  uno). Las opciones de Proceso/Dirección se derivan de los propios activos ya
  cargados en memoria (no pega a `/procesos/` ni `/direcciones/`), y la lista
  de Direcciones se acota si ya se eligió Proceso.
- Generado **100% en el navegador** con `xlsx` (SheetJS, la misma librería que
  ya se usa para previsualizar Excel en Documentos — ver nota de seguridad en
  la sección de Stack técnico), sin endpoint nuevo en el backend: usa
  `XLSX.utils.json_to_sheet` + `XLSX.writeFile`. Columnas del reporte: Código,
  Nombre, Proceso, Dirección, Tipo, Clase, Naturaleza, Propietario, Custodio,
  Etiquetado, ¿Datos personales?, Confidencialidad, Integridad,
  Disponibilidad, Puntaje, Criticidad, Estado, Fecha de baja.

### Seguimiento Anexo A — Checklists de Organizacionales, Físicos y Tecnológicos
- Ya existía el checklist de **Personas** (A.6.1-A.6.8), hecho a mano con sus
  propios modelos/componentes (2 responsables: Talento Humano + Tecnología).
  Para los 3 grupos restantes (Organizacionales A.5.1-A.5.37, Físicos
  A.7.1-A.7.14, Tecnológicos A.8.1-A.8.34) se construyó **infraestructura
  genérica compartida** en vez de triplicar el código de Personas — Personas
  se dejó intacta, sin tocar.
- Backend (`backend/apps/revisiones/models.py`): clases abstractas
  `RevisionAnexoABase`, `PreguntaChecklistAnexoABase`,
  `RespuestaChecklistAnexoABase` con la lógica común (cálculo de
  `porcentaje_general`/`porcentajes_por_control`, escala de resultado
  C/CP/NC/NE con su puntaje). Cada categoría nueva tiene sus propios modelos
  concretos (`RevisionOrganizacionales`, `PreguntaChecklistFisicos`,
  `RespuestaChecklistTecnologicos`, etc. — 9 modelos en total) con un único
  campo `responsable` (a diferencia de Personas que tiene 2), cuya
  `verbose_name` cambia por categoría ("Responsable de Gestión de Procesos" /
  "Responsable de Infraestructura y Recursos Físicos" / "Responsable de
  Tecnología"). Las vistas (`views.py`) comparten mixins
  (`RevisionAnexoAViewSetMixin`, `RespuestaChecklistAnexoAViewSetMixin`) para
  no repetir 3 veces la lógica de "crear respuestas en blanco al crear la
  revisión" y "solo un admin puede reabrir un checklist finalizado".
- **Bug real detectado y corregido durante la construcción**: ordenar los
  controles por `control_codigo` como texto (ej. para agrupar el checklist)
  pone "A.5.10" antes que "A.5.2" (orden alfabético), algo que nunca se notó
  con Personas porque A.6 solo llega hasta A.6.8. Se agregó un campo
  `control_orden` (entero, calculado en `save()` a partir del número tras el
  último punto de `control_codigo`) a `PreguntaChecklistAnexoABase`, con
  backfill para las preguntas ya sembradas (migración
  `0016_alter_preguntachecklistfisicos_options_and_more`). **Si se agrega un
  cuarto grupo con este mismo patrón, no reintroducir el bug: ordenar por
  `control_orden`, nunca por `control_codigo` como texto.**
- Las preguntas de cada control (catálogo completo de los 85 controles
  restantes del Anexo A, ~198 preguntas) se sembraron con migraciones de
  datos: `0013_seed_preguntas_organizacionales.py`,
  `0014_seed_preguntas_fisicos.py`, `0015_seed_preguntas_tecnologicos.py` —
  cada una con TODOS los controles de su categoría en un solo archivo (a
  diferencia de Personas, que tiene una migración por control porque se fue
  construyendo incrementalmente en sesiones distintas).
- Frontend (`frontend/src/features/seguimientoAnexoA/`): tipos genéricos
  `RevisionAnexoA`/`PreguntaChecklistAnexoA`/`RespuestaChecklistAnexoA` en
  `types.ts` (reutilizables por las 3 categorías, porque comparten la misma
  forma); fábrica `crearApiRevisionAnexoA(prefijo)` en `api.ts` que genera las
  6 funciones de API a partir del prefijo de la categoría (`apiOrganizacionales`,
  `apiFisicos`, `apiTecnologicos`); `configCategorias.ts` con un objeto de
  configuración por categoría (título, rango de controles, etiqueta del
  responsable, funciones de API, query keys, nombre del modelo para permisos).
  Dos componentes genéricos nuevos —`RevisionAnexoAFormModal.tsx` y
  `ChecklistAnexoAModal.tsx`— reciben esa configuración por props y son usados
  por las 3 categorías; `SeguimientoCategoriaPage.tsx` (antes un placeholder
  "aún no implementado") ahora es la página funcional genérica, montada en
  `App.tsx` como `<SeguimientoCategoriaPage config={CONFIG_ORGANIZACIONALES} />`
  (y análogas para Físicos/Tecnológicos). Los componentes específicos de
  Personas (`RevisionPersonasFormModal.tsx`, `ChecklistPersonasModal.tsx`,
  `SeguimientoPersonasPage.tsx`) **no se tocaron ni se generalizaron** — siguen
  siendo su propia implementación, para no arriesgar la funcionalidad ya en uso.
- Probado end-to-end contra el backend real (crear revisión Organizacionales →
  92 respuestas en blanco generadas → responder una → verificar
  `porcentaje_general` y `porcentajes_por_control` → finalizar → eliminar sin
  dejar huérfanos), sin dejar datos de prueba.
- **Escala ampliada a C/CP/NC/NE/NA (2026-11-03, a pedido del usuario)**: la
  tabla "Criterios para calificar el resultado" (`TablaCriteriosResultado.tsx`)
  no tenía forma de marcar un criterio como no aplicable al contexto/alcance
  de la entidad. Se agregó el valor **NA - No aplica** en los 4 checklists del
  Anexo A (Organizacionales/Físicos/Tecnológicos vía
  `RespuestaChecklistAnexoABase.Resultado`, y Personas vía su propio
  `RespuestaChecklistPersonas.Resultado`, que es un enum duplicado, no
  heredado — hay que tocar los dos si se vuelve a tocar la escala). Decisión
  de diseño clave: **NA se excluye del cálculo de % de cumplimiento** (no
  cuenta como 0 ni como 100) tanto en `porcentaje_general`/
  `porcentajes_por_control` (backend, `RevisionAnexoABase` y
  `RevisionPersonas`, filtrando `resultado != 'NA'` antes de promediar) como
  en `calcularPorcentaje()` del frontend (`ChecklistAnexoAModal.tsx` y
  `ChecklistPersonasModal.tsx`, misma lógica duplicada en ambos). Un control
  donde todas sus preguntas quedan en NA simplemente no aparece en
  `porcentajes_por_control`. El frontend ya no necesitó tocar el `<Select>`
  de resultado ni la tabla de criterios: ambos se arman dinámicamente a
  partir de `ORDEN_RESULTADO_CHECKLIST`/`NOMBRE_RESULTADO_CHECKLIST`/
  `CRITERIO_RESULTADO_CHECKLIST` (`resultadoChecklist.ts`), así que agregar
  `'NA'` ahí alcanzó para propagarlo a todo. Se generó y aplicó la migración
  `0019_alter_respuestachecklistfisicos_resultado_and_more` (solo amplía las
  choices del `CharField`, sin tocar datos existentes).

### Revisión por la Dirección (ISO/IEC 27001:2022, cláusula 9.3)
- Primer ítem del roadmap de gap-analysis (sección 0) — no existía ningún
  módulo que cubriera la revisión formal y periódica del SGSI por la Alta
  Dirección, con las entradas/salidas específicas que exige 9.3.2/9.3.3.
- Backend: modelos nuevos en `backend/apps/revisiones/models.py` (mismo app
  que los checklists de Anexo A, porque también es una "revisión periódica
  del SGSI", pero **no** hereda de `RevisionAnexoABase` — es un acta de
  reunión con secciones de texto, no un checklist de preguntas):
  - `RevisionDireccion`: periodo (texto libre, ej. `"2026-S2"`), fecha,
    `preside` (FK Usuario), `asistentes` (M2M), `lugar_modalidad`, y **un
    campo de texto por cada entrada de 9.3.2** (a, b, c, d.1-d.4, e, f, g) +
    `conclusiones_generales` + `finalizada`.
  - `CompromisoRevisionDireccion`: las salidas/decisiones (9.3.3) — FK a la
    revisión, descripción, responsable, fecha límite, `estado`
    (Pendiente/En proceso/Completado) y `esta_vencido` (property). **A
    diferencia de las respuestas de checklist, los compromisos NO se
    bloquean cuando `RevisionDireccion.finalizada=True`** — su estado debe
    poder seguir avanzando hasta la próxima revisión, porque son
    justamente la fuente de la entrada a) "estado de acciones previas" de
    la siguiente acta.
  - **`RevisionDireccion.resumen_datos`** (property, no se guarda, se
    calcula al vuelo en cada `GET`): trae cifras reales de otros módulos
    para que quien diligencia el acta no tenga que ir módulo por módulo —
    riesgos por nivel + tratamientos pendientes/vencidos, hallazgos por
    estado, actividades de objetivos por estado, indicadores al día/que
    cumplen meta, total de incidentes, y de la última revisión finalizada
    anterior (para la sección a): su periodo, fecha, `conclusiones_generales`
    y sus compromisos (`revision_anterior_periodo`, `revision_anterior_fecha`,
    `revision_anterior_conclusiones`, `compromisos_revision_anterior`) — el
    frontend muestra todo esto en una caja encima del textarea de la
    sección a), para que quien diligencia el acta parta de un resumen real
    de la revisión pasada en vez de una caja vacía. Hace imports perezosos
    de `apps.riesgos`, `apps.auditorias`, `apps.objetivos`,
    `apps.indicadores`, `apps.incidentes` dentro del método (evita import
    circular a nivel de módulo).
  - **Cuidado al tocar esto**: `TratamientoRiesgo.estado`,
    `Hallazgo.estado` y `ActividadObjetivo.estado_ejecucion` son
    **`@property` calculadas, no campos de BD** — no se pueden usar en
    `.filter(estado=...)` desde el ORM (ya pasó este error una vez al
    construir `resumen_datos`: hay que traer los objetos con `list(...)` y
    contar en Python).
  - **Bug real #2, corregido 2026-09-22**: "la revisión anterior" se buscaba
    con `fecha_revision__lt=self.fecha_revision`, pero dos actas pueden
    compartir la misma `fecha_revision` (ej. ambas creadas el mismo día) — en
    ese caso `__lt` nunca encontraba la anterior y la sección a) se veía
    vacía aunque sí existiera una revisión finalizada. Se corrigió
    comparando por `id__lt=self.pk` (orden real de creación) en vez de por
    fecha. **Si se toca esta lógica de nuevo, nunca comparar revisiones por
    `fecha_revision` — usar `id` o `creado_en`.**
  - **`compromisos_pendientes_anteriores`** (property nueva, mismo criterio
    que `resumen_datos`): trae los compromisos que quedaron en
    `PENDIENTE`/`EN_PROCESO` en **cualquier** revisión anterior (no solo la
    inmediatamente pasada), para que la sección de Salidas de la revisión
    actual permita seguirles dando cierre sin ir a buscar cada acta vieja.
    Expuesto en el serializer con el mismo
    `CompromisoRevisionDireccionSerializer` de siempre (ahora con
    `revision_periodo` agregado, para que el frontend pueda mostrar de qué
    acta viene cada compromiso). El frontend combina
    `revision.compromisos` + `revision.compromisos_pendientes_anteriores` en
    una sola tabla con columna "Origen" (`DetalleRevisionDireccionDrawer.tsx`).
- Frontend: módulo nuevo `frontend/src/features/revisionDireccion/` (ruta
  `/revision-direccion`, ítem propio en el menú lateral, no dentro de
  "Seguimiento Anexo A"). `RevisionDireccionPage.tsx` lista las actas +
  botón "Nueva revisión" (`NuevaRevisionDireccionModal.tsx`, formulario
  corto: periodo/fecha/preside/asistentes/lugar). Al crearla abre de una vez
  `DetalleRevisionDireccionDrawer.tsx` — un `Drawer` grande con una sección
  por cada entrada de 9.3.2 (cada una con una "caja resumen" de cifras
  reales encima del textarea correspondiente), la tabla de compromisos con
  formulario inline para agregar uno nuevo, y los botones "Guardar cambios"
  / "Finalizar acta" / "Reabrir (administrador)" — mismo patrón de
  finalización que los checklists del Anexo A.
- **Evidencia del acta: PDF (xhtml2pdf) descartado, ahora es Word (.docx
  rellenando la plantilla oficial real) — decisión y migración completa el
  2026-09-22.** Historia completa por si se retoma este tema:
  1. Primero se generó PDF con `xhtml2pdf` (encabezado propio, luego
     ajustado al membrete institucional real extrayendo logos de un PDF ya
     cargado en Documentos).
  2. El usuario pidió una franja lateral fija ("Vigilado Supersalud")
     repetida en cada página, como en el membrete real. Se probó con
     `@frame` + `-pdf-frame-content` de xhtml2pdf (el único mecanismo ahí
     para repetir contenido estático por página, ya que no soporta
     `position: fixed`). **Resultado: al declarar `@frame` para el
     contenido del documento, xhtml2pdf dejó de paginar automáticamente** —
     un acta con texto largo que debía generar 2 páginas generó 1 sola con
     todo el contenido superpuesto e ilegible (confirmado con `pypdf`:
     `len(reader.pages) == 1` en vez de 2, no solo "se veía mal").
  3. Se le presentó el problema al usuario con 3 opciones (cambiar a
     WeasyPrint, pasar a Word, o dejar el PDF sin la franja lateral). Eligió
     **Word**, y resultó que **sí tenía la plantilla oficial real** (el
     usuario la tenía guardada como `formato.docx` en la raíz del repo).
  4. **Se abandonó xhtml2pdf por completo** (desinstalado, quitado de
     `requirements.txt`, borrada la plantilla HTML
     `apps/revisiones/templates/revisiones/acta_revision_direccion_pdf.html`
     y los assets PNG que se habían extraído para ella en
     `apps/core/static/core/` — ya no se usan).
  - **Plantilla real**: copiada a
    `backend/apps/revisiones/docx_templates/membrete_institucional.docx`
    (el original del usuario queda también en la raíz del repo,
    `formato.docx`, como referencia/fuente). Es la plantilla oficial de
    ANAS WAYUU EPSI con el membrete completo ya armado (logos, franja
    lateral "Vigilado Supersalud" en su posición real, pie de página con
    dirección/teléfono/redes sociales) y el cuerpo vacío — el generador
    **no reconstruye nada del membrete**, solo agrega contenido al cuerpo
    del documento con `python-docx`, dejando encabezado/pie intactos. Word
    repite el encabezado/pie/franja lateral en cada página de forma nativa
    — el bug de paginación de xhtml2pdf no existe aquí.
  - **Ojo con los estilos**: la plantilla real **no tiene estilos
    "Heading 1"/"Heading 2" definidos** (se verificó recorriendo
    `doc.styles`: solo trae `Normal`, `Header`, `Footer`, `Table Grid`,
    etc.) — `Document.add_heading()` habría fallado con `KeyError`. Todo el
    texto de títulos/secciones se arma con párrafos + formato manual
    (negrita/color/tamaño), nunca con `add_heading()`. `Table Grid` sí
    existe y se usa para las tablas.
  - Generador: `backend/apps/revisiones/docx_builder.py`
    (`generar_acta_docx(revision)`, devuelve un `BytesIO`) — arma: título +
    subtítulo, tabla de info (fecha/estado/preside/asistentes/lugar), cada
    sección de 9.3.2 (a-g, con d.1-d.4) con su caja de cifras reales +
    texto del usuario, conclusiones generales, y la tabla de compromisos
    (9.3.3). El sombreado de celdas (encabezado de tabla en teal, filas de
    la tabla de info) se hace manipulando XML directo (`w:shd`) porque
    python-docx no tiene API de alto nivel para eso.
  - Endpoint: `GET /api/v1/revisiones-direccion/{id}/docx/`
    (`RevisionDireccionViewSet.docx`, un `@action` DRF — antes se llamaba
    `pdf`) — sigue devolviendo 400 si el acta no está finalizada, mismo
    criterio que antes. Content-Type
    `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.
  - Frontend: `descargarActaDocx(id, periodo)` en `revisionDireccion/api.ts`
    (antes `descargarActaPdf`) — mismo helper
    `shared/api/descargarArchivo.ts` de siempre. Botones renombrados de
    "PDF"/"Descargar evidencia (PDF)" a "Word"/"Descargar evidencia (Word)"
    en `RevisionDireccionPage.tsx` y `DetalleRevisionDireccionDrawer.tsx`.
  - Probado end-to-end: 400 antes de finalizar, 200 con `.docx` válido
    después (`python-docx` lo vuelve a abrir sin error), y **con texto
    largo forzando 2+ páginas para confirmar que ya no se rompe** — Word sí
    pagina bien de forma nativa. Verificado que los acentos/caracteres
    especiales están correctamente en UTF-8 en el XML interno del `.docx`
    (revisando bytes crudos) — si algo se ve como "�" en la salida de un
    script de prueba en la terminal de Git Bash, es solo un problema de
    codepage de la consola al imprimir, **no** una corrupción real del
    archivo — no hay que "arreglar" el generador por eso.
  - **El archivo `formato.docx` extraído reveló assets institucionales de
    mejor calidad que los que se habían sacado antes del PDF** (logo
    circular EPSI e íconos de redes sociales en alta resolución,
    `word/media/image2.png`, `image4.png`, `image6.png` dentro del
    `.docx`) — no se usaron directamente porque ya no hace falta reconstruir
    el membrete a mano, pero quedan disponibles dentro de la plantilla por
    si se necesitan para otro documento.
- Probado end-to-end contra el backend real (crear revisión → verificar
  `resumen_datos` con las cifras reales de los 25 riesgos/17 hallazgos/
  5 objetivos/11 indicadores/17 incidentes existentes → crear compromiso →
  finalizar el acta → confirmar que el compromiso se puede seguir editando
  después de finalizada → limpieza). **Nota:** un primer intento de prueba
  falló por el bug de `TratamientoRiesgo.estado` arriba descrito, y como el
  `create()` de DRF ya había hecho el `INSERT` antes de fallar al serializar
  la respuesta, dejó una `RevisionDireccion` de prueba huérfana en la BD
  real — se detectó y se limpió manualmente. Si se repite un patrón similar
  (error después de guardar pero durante la respuesta), revisar si quedó
  basura antes de dar por buena la limpieza automática del script de prueba.

### Empleados — directorio de personas separado de Usuario
- Motivo (ver sección 0): muchos módulos exigían un `Usuario` (cuenta de
  acceso al sistema) solo para poder *nombrar* a alguien como responsable/
  revisor/preside/asistente — obligando a crear cuentas de login para
  personas (ej. alta gerencia) que no necesariamente deben tener acceso al
  SGSI.
- Backend: modelo nuevo `Empleado` en `backend/apps/accounts/models.py`
  (nombre_completo, cargo, correo, activo) — **antes** de la clase `Usuario`
  en el archivo. `Usuario.empleado` es un `OneToOneField(Empleado, null=True,
  blank=True)`: un Usuario es, opcionalmente, un Empleado al que además se
  le dio acceso. Migración de datos
  (`accounts/migrations/0008_seed_empleados_desde_usuarios.py`) creó
  automáticamente un `Empleado` para cada `Usuario` ya existente y los
  vinculó, así que todo el personal que ya tenía cuenta sigue apareciendo
  igual en los selectores. Endpoint `/api/v1/empleados/`
  (`EmpleadoViewSet`) — a propósito **no** restringido a administradores
  (`IsAuthenticated, DjangoModelPermissions`, igual que la mayoría de
  catálogos), porque cualquier módulo puede necesitar agregar una persona
  nueva al vuelo. El serializer expone `tiene_usuario` (bool) para
  distinguir en la UI quién sí tiene cuenta.
- Frontend: página nueva `frontend/src/features/accounts/pages/EmpleadosPage.tsx`
  (ruta `/empleados`, ítem de menú propio "Empleados", **no** dentro de
  `AdminRoute` — a diferencia de Usuarios) — CRUD simple de directorio.
- **Aplicado por ahora solo a Revisión por la Dirección** (primer caso de
  uso, acordado explícitamente con el usuario): `RevisionDireccion.preside`/
  `asistentes` y `CompromisoRevisionDireccion.responsable` cambiaron de FK/M2M
  a `settings.AUTH_USER_MODEL` → FK/M2M a `'accounts.Empleado'`
  (`revisiones/migrations/0018_...`). Fue seguro hacerlo con `AlterField`
  directo porque esas tablas no tenían datos reales todavía (se verificó
  `.count() == 0` antes de migrar). Probado con un `Empleado` creado sin
  `Usuario` asociado, asignado como `preside`/`asistente`/`responsable` — funciona.
- **Los demás módulos (Riesgos, Objetivos, Documentos, Hallazgos,
  Indicadores, Incidentes, los 4 checklists del Anexo A) siguen usando
  `Usuario` directamente para sus campos de responsable/revisor** — eso fue
  una decisión deliberada de alcance, no un olvido. Si se necesita extender
  el patrón a alguno de ellos, esas tablas sí tienen datos reales, así que la
  migración debe preservar los valores existentes (mapear cada `Usuario` ya
  asignado a su `Empleado` vinculado 1:1, no un `AlterField` directo como en
  Revisión por la Dirección).
- **Carga masiva por Excel** (a pedido del usuario, 2026-09-23): botones
  "Plantilla" (descarga un `.xlsx` en blanco) e "Importar" en
  `EmpleadosPage`. Backend: `apps/accounts/excel_empleados.py`
  (`generar_plantilla_empleados_xlsx` / `importar_empleados_desde_xlsx`,
  generado desde cero con openpyxl — `Empleado` no es un formato FO-860 real
  del SGSI, a diferencia de las plantillas de Auditoría, así que no hay nada
  que rellenar) + `PlantillaEmpleadosView`/`ImportarEmpleadosView` en
  `apps/accounts/views.py`, rutas `/api/v1/empleados-plantilla/` y
  `/empleados-importar/`. La importación empareja por correo (si la fila
  trae uno) o si no por nombre completo exacto, para **actualizar en vez de
  duplicar** si se reimporta el mismo archivo corregido.
  **Bug real encontrado y corregido antes de entregarlo**: la primera
  versión de la plantilla traía una fila de ejemplo ("Juana Pérez Gómez")
  como dato real en la fila 2 — se probó importar la plantilla tal cual, sin
  editarla, y efectivamente creó ese empleado ficticio de verdad. Corregido
  moviendo el ejemplo a un comentario de celda (`openpyxl.comments.Comment`)
  en el encabezado de cada columna, dejando la fila 2 vacía para que el
  usuario escriba ahí su primer dato real. Probado end-to-end (plantilla →
  importar → reimportar el mismo archivo → confirmar que actualiza y no
  duplica) contra las vistas reales, no solo el builder aislado.

### Hallazgos ↔ Lista de verificación — vínculo manual desde el módulo de Hallazgos
- Motivo (2026-09-23): los 40 hallazgos reales de `AUD-2025-001` (migración
  0015) se crearon directamente desde el Informe (FO-860-22), no desde la
  Lista de Verificación (FO-860-25) — así que ningún `ItemVerificacionAuditoria`
  de los 119 quedó apuntando a su hallazgo real vía `hallazgo_generado` (el
  emparejamiento automático se descartó a propósito por ser ambiguo, ver
  sección de Auditoría Interna más arriba). El usuario pidió poder armar ese
  vínculo a mano, hallazgo por hallazgo, para tener trazabilidad de qué
  elemento(s) del checklist originó cada uno y así ver más adelante qué ya
  quedó subsanado.
- `ItemVerificacionAuditoria.hallazgo_generado` **ya existía** como FK
  (item → hallazgo, puesta antes solo por el botón "Generar hallazgo" del
  checklist) — lo único que faltaba era poder **editarla directamente**: se
  quitó de `read_only_fields` en `ItemVerificacionAuditoriaSerializer` (antes
  solo se podía fijar a través de la acción `generar-hallazgo`, ahora
  también con un PATCH normal). `HallazgoSerializer` ganó
  `items_checklist_relacionados` (lectura, lista de los items ya vinculados
  a ese hallazgo vía la relación inversa `items_verificacion_origen`).
- Frontend: `HallazgoFormModal.tsx` (el modal de editar hallazgo, en el
  módulo de Hallazgos) — cuando el hallazgo tiene `auditoria` asignada,
  muestra un multi-select con los items del checklist de ESA auditoría
  (`fetchItemsVerificacion(auditoriaId)`, nuevo en `auditoriaInterna/api.ts`),
  preseleccionado con los ya vinculados. Al guardar, calcula el diff
  (agregados/quitados) y hace un PATCH por cada item cambiado
  (`vincularItemAHallazgo(itemId, hallazgoId | null)`). **El selector excluye
  items que ya están vinculados a OTRO hallazgo distinto** (a propósito, para
  no robarle el vínculo a otro hallazgo por accidente al seleccionar de más).
  No aparece nada de esto para hallazgos sin `auditoria` (la mayoría de los
  hallazgos del sistema, que no vienen de este módulo de Auditoría Interna).
  Probado end-to-end (vincular → confirmar que aparece en
  `items_checklist_relacionados` → desvincular → confirmar que desaparece)
  contra las vistas reales.
- **Duplicados reales encontrados y resueltos (2026-09-23)**: al probar el
  campo nuevo, el usuario abrió `H-001` (uno de los 17 hallazgos que ya
  existían antes de esta sesión) y notó que no tenía el campo — porque no
  estaba vinculado a ninguna auditoría. Al investigar por qué, se encontró
  que **5 de los 40 hallazgos cargados en la migración 0015 eran duplicados
  exactos de hallazgos que el equipo ya había registrado y venía
  gestionando** (misma descripción textual, 1-3 seguimientos reales cada
  uno, estado `CERRADA`) — es decir, alguien del equipo ya había cargado a
  mano algunos hallazgos de esta misma auditoría de diciembre 2025 antes de
  que se hiciera la carga masiva automática. Resuelto con el usuario (le
  pregunté cómo prefería resolverlo): migración
  `0019_resolver_duplicados_hallazgos_2025.py` — se conservaron los 5
  hallazgos VIEJOS (con su historial de seguimiento intacto: H-001, H-002,
  H-005, H-007, H-014), se les asignó `auditoria=AUD-2025-001`, y se
  eliminaron sus 5 duplicados nuevos sin seguimiento (H-030, H-043, H-040,
  H-052, H-056). Total de hallazgos pasó de 57 a 52. **Lección para el
  futuro**: antes de cargar hallazgos masivamente desde un documento externo,
  buscar coincidencias de texto contra los hallazgos ya existentes en la
  base — no asumir que la tabla está vacía de ese contenido solo porque la
  carga automática es nueva.
- **Reversión total de la carga masiva + rediseño a pestañas por año
  (2026-09-23, decisión final del usuario)**: después de resolver los 5
  duplicados, el usuario decidió que NO quiere que la carga masiva desde el
  Informe siga viviendo como registros de `Hallazgo` — prefiere que el
  módulo de Hallazgos se mantenga limpio (solo lo creado a mano o vía
  "Generar hallazgo" del checklist) y relacionar él mismo, desde una
  columna dedicada, los hallazgos preexistentes con los items de la Lista
  de Verificación de la auditoría real. **Lección para el futuro: no volver
  a cargar hallazgos en bloque desde un documento narrativo de auditoría —
  solo vía "Generar hallazgo" del checklist, o creación manual, con
  relación explícita a items existentes cuando aplique.**
  - Migración `0020_revertir_hallazgos_masivos_2025.py`: de los 35
    hallazgos restantes de la carga masiva (los 40 originales menos los 5
    ya fusionados en la 0019), se **eliminaron los 35**; a los 5 viejos
    fusionados (H-001, H-002, H-005, H-007, H-014) se les **quitó**
    `auditoria` (vuelve a `None`) para que el usuario los relacione él
    mismo con la columna nueva — no se tocó su historial de seguimiento.
    Total de hallazgos volvió a **17** (verificado por consulta directa).
    No se tocó la `Auditoria` AUD-2025-001 en sí, ni su Plan, Cronograma ni
    los 119 `ItemVerificacionAuditoria` (la Lista de Verificación real
    sigue intacta).
  - `HallazgosPage.tsx` ahora agrupa los hallazgos en pestañas (`Tabs` de
    antd) por año de `fecha_deteccion`, más reciente primero (hoy solo
    existe la pestaña 2025, con los 17). Los KPIs, la búsqueda y el filtro
    de estado siguen siendo globales (sobre todos los años); lo que cambia
    por pestaña es la tabla y sus columnas.
  - El botón para relacionar un hallazgo con el checklist de su auditoría
    **vivió primero como columna de tabla** ("Auditoría relacionada"), pero
    el usuario pidió moverlo (2026-09-23: "sera que mejor se incluye la
    columna... en la de seguimiento del hallazgo") dentro del modal
    **"Seguimiento del hallazgo"** (`GestionarSeguimientoModal.tsx`), junto
    al botón "Agregar seguimiento", para no ocupar una columna entera de la
    tabla solo con botones repetidos. `GestionarSeguimientoModal` ganó dos
    props opcionales: `auditoriaRelacionada` (la `Auditoria` del año del
    hallazgo abierto, resuelta en `HallazgosPage.tsx` con el mismo mapa
    `auditoriaPorAnio` usado para las pestañas) y `onRelacionar` (abre
    `RelacionarChecklistModal` — el estado y el propio modal se quedaron en
    `HallazgosPage.tsx`, `GestionarSeguimientoModal` solo dispara el
    callback). El botón solo aparece si el año del hallazgo tiene una
    auditoría real y el usuario tiene `auditorias.change_hallazgo`.
  - `RelacionarChecklistModal.tsx` (el modal que se abre desde ahí, extraído
    de la lógica que antes vivía dentro de `HallazgoFormModal.tsx`):
    multi-select de los
    items del checklist de esa auditoría (**excluyendo Fortalezas y
    Conformidades**, a pedido del usuario — 2026-09-23: ninguna de las dos
    es una no conformidad ni requiere subsanación, así que no tiene sentido
    relacionarlas con un hallazgo — solo quedan seleccionables No
    Conformidad y Oportunidad de Mejora; **y excluyendo los items ya
    vinculados a OTRO hallazgo distinto**, para no robarle el vínculo por
    accidente),
    guarda el diff con `vincularItemAHallazgo` por item, y además fija/quita
    `Hallazgo.auditoria` según si quedó algún item seleccionado
    (`vincularHallazgoAAuditoria`, nuevo en `features/auditorias/api.ts`,
    `PATCH /hallazgos/:id/` solo con el campo `auditoria`). Cada opción del
    selector muestra también, en gris debajo del título, el
    `descripcion_hallazgo` real del item del checklist (`optionRender` de
    antd — a pedido del usuario, 2026-09-23, para poder comparar el texto
    narrativo del checklist contra la descripción del hallazgo antes de
    relacionarlos); la búsqueda (`filterOption`) también matchea contra ese
    texto, no solo contra el título.
  - `HallazgoFormModal.tsx` (el modal de crear/editar hallazgo) **ya no
    tiene** el campo de relación con el checklist — se removió por completo
    junto con su lógica de diff/guardado, para no duplicar el mecanismo en
    dos lugares distintos. La relación se hace solo desde la columna.
  - **Nada de esto requirió cambios de backend más allá del PATCH de
    `auditoria`** (ya lo hacía escribible el serializer): la acción
    "Generar hallazgo" del checklist (`ItemVerificacionAuditoriaViewSet.
    generar_hallazgo`) ya fijaba `fecha_deteccion=item.auditoria.
    fecha_auditoria` y `auditoria=item.auditoria` desde antes — así que
    cualquier hallazgo nuevo generado desde un checklist futuro cae
    automáticamente en la pestaña del año correcto, sin ningún cambio
    adicional. Confirmado leyendo el código de esa acción, no solo
    asumido.
  - Probado end-to-end contra las vistas reales (`APIRequestFactory` +
    `force_authenticate`, con `SERVER_NAME='localhost'` para evitar el
    `DisallowedHost` que da `testserver` al serializar `archivos_adjuntos`
    con URL absoluta): `PATCH /hallazgos/:id/ {auditoria}` → 200,
    `PATCH /items-verificacion-auditoria/:id/ {hallazgo_generado}` → 200,
    `GET /hallazgos/:id/` refleja `items_checklist_relacionados`, y la
    reversión de ambos vínculos también funciona. `tsc --noEmit` y
    `oxlint` sobre los archivos tocados, sin errores (los warnings de
    `exhaustive-deps` en `hallazgos`/`todasLasFilas` son preexistentes, no
    introducidos por este cambio).
- **Corrección estructural de la Lista de Verificación de AUD-2025-001
  (2026-09-24)**: el usuario notó, viendo el módulo, que "Requisitos legales
  A.5.31", "5.2", "A5.3", etc. aparecían como "elementos a revisar" propios
  en vez de quedar agrupados bajo el tema real (ej. "Contexto",
  "Liderazgo") — pidió que la estructura respetara tal cual el Excel real
  (FO-860-25). Sugirió también usar el Informe (FO-860-22) como base
  alternativa; se le explicó y aceptó por qué no aplica: el Informe resume
  por **proceso** (12 procesos, ~1-3 viñetas narrativas cada uno, ~40
  entradas en total — verificado abriendo el archivo real), mientras la
  Lista de Verificación es el detalle fila por fila (119 items) — no hay
  correspondencia 1 a 1 reconstruible entre ambos sin inventar un
  emparejamiento impreciso, el mismo riesgo de fuzzy matching ya evitado
  antes en esta sesión.
  - **Causa raíz real, confirmada leyendo el código fuente de la migración
    0015** (`ITEMS_CHECKLIST`, la lista literal de 119 tuplas): en el Excel
    real, la columna "Descripción del elemento a revisar" usa celdas
    combinadas D:H cuando un mismo tema tiene varias filas de evaluación
    debajo (ej. `D13:H15` = "Contexto" cubre 3 filas). La extracción
    original, al toparse con esas celdas vacías en las filas 2ª/3ª del
    grupo, tomó por error el valor de la columna "Otros Requisito" (J) de
    esa fila como si fuera un elemento nuevo.
  - Migración `0021_corregir_elemento_checklist_2025.py`: se releyó el
    Excel real respetando sus 12 hojas (una por sesión/tema) y sus merges
    D:H, y se comparó fila por fila contra el orden exacto de
    `ITEMS_CHECKLIST` de la migración 0015 (usando `tipo_hallazgo` +
    `descripcion_hallazgo` como huella para verificar que la alineación
    posicional fuera exacta antes de confiar en la corrección — los 119
    items de ambas fuentes coincidieron 1 a 1 sin ambigüedad, y los conteos
    por hoja/sesión coincidieron exactamente). Corrigió 95 de los 119 items
    (`descripcion_elemento` únicamente — no se tocó `requisito_iso`,
    `tipo_hallazgo`, `descripcion_hallazgo`, `sesion` ni `hallazgo_generado`;
    los 9 items ya vinculados a H-001/H-002/H-003 conservaron su vínculo).
  - **Decisión de diseño explícita**: dentro de varios grupos, el propio
    Excel deja la celda de "elemento a revisar" en blanco para las filas
    siguientes a la primera (el auditor no repitió el encabezado para cada
    control individual del Anexo A) — en vez de dejar `descripcion_elemento`
    vacío (lo más literal), se heredó (forward-fill) el último encabezado no
    vacío dentro de la misma hoja, para cumplir lo pedido explícitamente por
    el usuario ("si evaluaron varios aspectos del contexto, quede dentro del
    mismo"). Los encabezados heredados resultantes coinciden exactamente con
    los 12 nombres de proceso del Informe real (FO-860-22) — corrobora que
    la agrupación quedó correcta, no inventada.
  - Verificado con una comparación automática post-migración (119 items,
    0 diferencias contra la reconstrucción esperada) y una consulta directa
    a los 9 items con `hallazgo_generado` para confirmar que sus vínculos no
    se alteraron.
  - **Tabla del checklist con celdas fusionadas (2026-09-24, mismo día, a
    pedido del usuario)**: una vez agrupados los 119 items correctamente,
    pidió que la tabla de `AuditoriaDetalleDrawer.tsx` (pestaña "Lista de
    verificación") se viera como el Excel real — filas consecutivas con la
    misma Etapa + Elemento a revisar fusionadas en una sola celda
    (`rowSpan`, calculado por adyacencia ya que `items_verificacion` viene
    ordenado por `id` = orden original de las filas del Excel), sin tocar
    los demás campos (cada fila conserva su propio Requisito ISO, Tipo de
    hallazgo, botón Generar hallazgo/Editar/Eliminar). Además pidió quitar
    la expansión con "+" y dejar la columna **"Descripción del hallazgo"**
    siempre visible en la tabla — se agregó como columna real (entre Tipo de
    hallazgo y Hallazgo) y se eliminó el `expandable`/`expandedRowRender`
    que antes la escondía junto con "Otros requisitos" (ese campo sigue
    editable desde el modal "Editar", solo dejó de mostrarse en la tabla —
    en los datos reales está vacío en todos los items).
  - **Sub-pestañas por sesión (mismo día, a pedido del usuario: "puede
    dividir por pestañas así como se encuentra el archivo excel")**: dentro
    de la pestaña "Lista de verificación", los 119 items ahora se dividen en
    sub-pestañas (una `Tabs` anidada), replicando las 12 hojas del Excel
    real. La agrupación **no mapea nombres de hoja a mano** — agrupa
    dinámicamente por `item.sesion` en el mismo orden en que aparecen los
    items (que ya vienen ordenados por `id`, o sea, en el orden original de
    las filas del Excel), así que el orden de las sub-pestañas coincide con
    el orden real de las hojas sin mantenimiento adicional. Los 22 items sin
    `sesion` (la hoja "Sedes", que cubre dos visitas a la vez) quedan en su
    propia sub-pestaña "Sedes (sin sesión asociada)", en la posición exacta
    donde aparecían en el Excel (entre Infraestructura y Desarrollo). El
    `rowSpan` de Etapa/Elemento a revisar ahora se calcula por sub-pestaña
    (cada `Table` recibe solo los items de su sesión), no sobre la lista
    completa.
  - **Asignar un hallazgo ya existente (mismo día, a pedido del usuario)**:
    la columna "Hallazgo" solo permitía "Generar hallazgo" (crear uno
    nuevo). Se agregó un botón **"Asignar existente"** (o "Cambiar" si el
    item ya tiene uno) que abre un modal con un `Select` buscable sobre
    TODOS los hallazgos del sistema (`fetchHallazgos`, de
    `features/auditorias/api.ts` — no se restringe a los de esta auditoría,
    ya que el caso de uso es justamente relacionar hallazgos históricos de
    cualquier año) y guarda con `vincularItemAHallazgo` (el mismo endpoint
    `PATCH /items-verificacion-auditoria/:id/ {hallazgo_generado}` ya usado
    por `RelacionarChecklistModal` — sin cambios de backend). El `Select`
    permite dejarlo vacío para quitar la relación. Probado end-to-end
    (asignar un hallazgo de otra auditoría/año → 200, `hallazgo_generado_
    codigo` refleja el cambio → revertir a `null` → 200) contra la API
    real.
  - **Mostrar el tratamiento (seguimiento) de cada hallazgo en el selector
    (mismo día, a pedido del usuario)**: al elegir un hallazgo ya existente
    para asignar, ahora cada opción muestra también un Tag con su estado
    (mismos colores que el módulo de Hallazgos) y, debajo, el texto de la(s)
    `accion_correctiva` de sus seguimientos ya registrados (`Hallazgo.
    seguimientos`, ya venía en el payload de `fetchHallazgos` — no
    requirió cambios de backend) — así se puede identificar el hallazgo
    correcto sin salir del modal a consultarlo en otro lado. La búsqueda
    (`filterOption`) también matchea contra ese texto de tratamiento, no
    solo contra código/descripción.
  - **Panel de tratamiento + relaciones existentes dentro del mismo modal
    (mismo día, a pedido del usuario)**: debajo del selector, cuando hay un
    hallazgo elegido (ya asignado o recién seleccionado en el propio
    `Select`, antes de guardar), aparece un panel con: su estado + código +
    descripción; la lista de sus **seguimientos/tratamientos** (acción
    correctiva + tag de verificación de eficacia) con botón **"Editar"** por
    cada uno y **"+ Agregar seguimiento"** — ambos abren
    `SeguimientoFormModal` (reutilizado tal cual del módulo de Hallazgos,
    como modal anidado sobre este) para gestionar el tratamiento sin salir
    de la Lista de Verificación.
    - **Primera versión (solo lectura) corregida el mismo día**: la lista de
      "otros items ya relacionados" nació de solo lectura y, en items sin
      hallazgo asignado todavía, ese espacio del modal se veía vacío — el
      usuario aclaró (con una pregunta directa, `AskUserQuestion`) que
      quería poder **agregar y quitar** esas relaciones desde ahí, no solo
      verlas. Se reemplazó por un `Select mode="multiple"` ("Items del
      checklist relacionados con este hallazgo"): al elegir un hallazgo
      (arriba) se precarga con TODOS los items de CUALQUIER sesión ya
      vinculados a ese hallazgo más el item actual (forzado a entrar), y el
      usuario marca/desmarca libremente. Al guardar, se calcula el diff
      contra el estado real en `itemsChecklist` y se aplica con
      `vincularItemAHallazgo` por item (igual mecanismo que
      `RelacionarChecklistModal`, pero ahora también accesible desde el
      lado del checklist, no solo desde Hallazgos). Las opciones excluyen
      Fortaleza/Conformidad y los items ya vinculados a OTRO hallazgo
      distinto (mismos criterios que `RelacionarChecklistModal`, por
      consistencia). Si se limpia el `Select` de hallazgo por completo, el
      guardado solo desvincula el item actual (comportamiento original,
      sin tocar otros items). No requirió cambios de backend: reutiliza
      `vincularItemAHallazgo`, `SeguimientoFormModal` y los datos que ya
      trae `fetchHallazgos`/`fetchAuditoria` (`items_verificacion` ya viene
      completo con todas las sesiones en el payload de la auditoría).
    - **Sugerencias antes de elegir nada (mismo día, a pedido del
      usuario)**: si el item que se está por asignar no tiene hallazgo
      propio pero OTRAS filas del mismo "elemento a revisar" (mismo `etapa`
      + `descripcion_elemento` — las que quedan fusionadas visualmente en
      la tabla, ej. las 3 filas de "Contexto") ya están relacionadas con
      algún hallazgo, se muestra una sección **"Hallazgos ya relacionados
      con '<elemento>'"** arriba del selector, con un botón **"Usar
      este"** por cada uno (reutiliza `cambiarHallazgoSeleccionado`, la
      misma función que dispara el selector, para no duplicar lógica) —
      así no hay que buscarlo de nuevo si ya aplica al mismo tema. No
      aparece nada si ninguna fila hermana tiene hallazgo todavía.
  - **Ocultar "Generar hallazgo"/"Asignar existente" en Fortaleza y
    Conformidad (mismo día, a pedido del usuario, con captura mostrando
    ambos botones en filas de ese tipo)**: la columna "Hallazgo" de la
    tabla del checklist (`AuditoriaDetalleDrawer.tsx`) ya excluía
    Conformidad solo del botón "Generar hallazgo"; ahora ambos botones
    ("Generar hallazgo" y "Asignar existente"/"Cambiar") solo aparecen si
    `tipo_hallazgo` es `NO_CONFORMIDAD` u `OPORTUNIDAD_MEJORA` — ni
    Fortaleza ni Conformidad los muestran, mismo criterio ya aplicado en
    `RelacionarChecklistModal` y en el multi-select de "Items relacionados"
    del modal "Asignar hallazgo".
  - **Botón/título "Editar hallazgo" cuando ya hay uno asignado (mismo día,
    a pedido del usuario)**: el botón que antes decía "Cambiar" para un
    item ya vinculado ahora dice **"Editar hallazgo"** (más claro sobre lo
    que realmente permite hacer: ver el hallazgo relacionado, su
    tratamiento, y agregar/quitar relaciones — no solo reemplazarlo). El
    título del modal también cambia dinámicamente a "Editar hallazgo —
    \<elemento>" en ese caso (vs. "Asignar hallazgo — \<elemento>" cuando el
    item todavía no tiene ninguno). No cambió la funcionalidad interna —ya
    existía desde la iteración anterior—, solo el nombrado para que sea
    más claro qué hace cada botón.
- **Bug real encontrado y corregido: el multi-select de "otros items" podía
  desvincular por accidente al propio item que se estaba editando
  (2026-09-24)**: el usuario reportó que el item 40 ("a8.2 acceso
  privilegiado", ya vinculado a H-001 desde antes) apareció mostrando
  "Asignar existente" en vez de "Editar hallazgo" — se verificó en la BD que
  efectivamente su `hallazgo_generado_id` había quedado en `NULL`. Causa
  raíz: el multi-select "Items del checklist relacionados con este
  hallazgo" incluía al propio item actual como una opción más,
  indistinguible del resto — bastaba con desmarcarlo ahí (sin querer, al
  buscar/filtrar entre muchos items) para que el guardado lo desvinculara,
  ya que su vínculo se manejaba únicamente a través de ese diff.
  - **Corrección de diseño**: el vínculo del item que se está
    asignando/editando ahora se guarda **siempre explícitamente** según el
    selector de arriba (`hallazgoSeleccionado`), sin pasar por el
    multi-select. El multi-select (renombrado a "**Otros** items del
    checklist relacionados con este hallazgo") **excluye por completo** al
    item actual de sus opciones — solo gestiona relaciones de items
    distintos. `itemsVinculadosA(hallazgoId, excluirId)` ahora exige
    explícitamente el id a excluir, para que no se pueda repetir este error
    si se reutiliza la función en otro lado.
  - **Dato real corregido**: se restauró a mano el vínculo de `id=40` →
    `H-001` (`ItemVerificacionAuditoria.objects.get(id=40).hallazgo_generado
    = Hallazgo.objects.get(codigo='H-001')`), verificado con
    `refresh_from_db()`.
- **Barra de sub-pestañas de sesión con flechas para desplazar
  (2026-09-24, a pedido del usuario)**: con 12 sub-pestañas (una por
  sesión/hoja del Excel), el `<Tabs>` de antd las colapsaba detrás de un
  "..." al no caber — **antd v6 (`@rc-component/tabs`) no tiene flechas de
  desplazamiento nativas, solo ese menú "más"** (confirmado leyendo su
  código fuente en `node_modules`, no asumido) y su scroll interno usa
  `transform: translate()` con estado propio, no `scrollLeft` nativo, así
  que no se puede controlar por fuera con un simple `ref.scrollBy(...)`.
  Se reemplazó la sub-barra de pestañas del checklist (dentro de
  `tabChecklist`, `AuditoriaDetalleDrawer.tsx`) por una implementación
  **100% propia**: botones `<button>` planos dentro de un `div` con
  `overflowX: auto` (scroll nativo real, con inercia/touch/rueda del
  mouse funcionando gratis), flanqueado por dos `Button` de antd con
  `LeftOutlined`/`RightOutlined` que llaman `scrollRef.current.scrollBy({
  left: ±240, behavior: 'smooth' })`. El estado de pestaña activa
  (`checklistTabActivo`) y el render de la tabla del grupo activo se
  maneja directamente (ya no usa el componente `Tabs` de antd para esta
  sub-barra en particular — el `Tabs` principal del Drawer, con Plan de
  auditoría/Cronograma/Lista de verificación, no se tocó). Estilo visual
  replicado a mano (subrayado + color `BRAND.tealDark` en la pestaña
  activa) para mantener la misma apariencia que el resto de la app.

### Backups automáticos (SQL Server + media)
- Motivo: item #2 🔴 Crítico de la sección 0. La base de datos vive en un
  **volumen nombrado de Docker** (`sqlserver_data`, no bind mount), así que no
  se puede copiar el archivo `.mdf` directamente desde Windows — hay que usar
  `BACKUP DATABASE` nativo de SQL Server dentro del contenedor. El motor es
  **SQL Server Express** (`MSSQL_PID: Express`), que **no trae SQL Server
  Agent**, así que la programación no puede hacerse con un job de SQL Agent —
  se usa el Programador de tareas de Windows (host), no algo dentro del
  contenedor.
- `docker-compose.yml`: se agregó un segundo volumen al servicio `sqlserver`,
  bind mount `./backend/backups/sqlserver:/var/opt/mssql/backup` (además del
  volumen nombrado `sqlserver_data:/var/opt/mssql` que ya existía) — así
  `BACKUP DATABASE ... TO DISK = N'/var/opt/mssql/backup/archivo.bak'` deja el
  archivo directamente visible en Windows, sin `docker cp`.
- **Bug real encontrado y corregido al aplicar este cambio** (no relacionado
  con backups en sí, preexistente): el servicio `sqlserver` tenía
  `environment: MSSQL_SA_PASSWORD: ${MSSQL_SA_PASSWORD}` **además** de
  `env_file: backend/.env`. Esa sustitución `${...}` se resuelve contra un
  `.env` en la raíz del repo (que no existe) o el entorno del shell — como
  ninguno la define, Compose la reemplazaba por **cadena vacía**, pisando el
  valor correcto que ya traía `env_file`. Nunca se notó porque el contenedor
  no se había recreado en toda la sesión (con `restart: unless-stopped`, un
  `docker compose up -d` sin cambios de configuración no recrea el
  contenedor, así que seguía corriendo con el password correcto de su
  creación original). Al agregar el bind mount de backups, Compose sí detectó
  el cambio y recreó el contenedor — con el password real ya inicializado en
  el volumen de datos, pero el *healthcheck* autenticando con el password
  vacío → `unhealthy` / `Login failed for user 'sa'`. **Corregido eliminando
  esa línea `environment: MSSQL_SA_PASSWORD: ...` por completo** — el valor
  real solo debe venir de `env_file: backend/.env` (que es la única fuente de
  verdad para ese secreto en este proyecto). Si se vuelve a tocar
  `docker-compose.yml`, evitar reintroducir esa sustitución sin un `.env` en
  la raíz que la respalde.
- Otro detalle real encontrado al escribir el script: **`WITH COMPRESSION` en
  `BACKUP DATABASE` no está disponible en SQL Server Express** (solo
  Standard/Enterprise) — falla con "Msg 1844". Y **`sqlcmd` devuelve código de
  salida 0 aunque el T-SQL falle**, a menos que se use el flag `-b` (batch
  abort on error) — sin `-b`, un script que solo revisa `$LASTEXITCODE` cree
  que el backup funcionó cuando en realidad falló. Ambos corregidos en
  `backup_sgsi.ps1`.
- **Scripts** (`backend/scripts/`, todos `.ps1` con **BOM UTF-8** —
  PowerShell 5.1 sin BOM interpreta el archivo con el codepage del sistema y
  corrompe tildes/rayas, rompiendo el parser; si se edita alguno de estos
  archivos con una herramienta que no preserve el BOM, hay que volver a
  guardarlo como UTF-8 con BOM):
  - `backup_sgsi.ps1` — backup diario: `BACKUP DATABASE` (vía
    `docker exec sgsi-sqlserver /opt/mssql-tools18/bin/sqlcmd ...`) +
    `Compress-Archive` de `backend/media/` a un .zip con timestamp, rotación
    (conserva los últimos 14 de cada tipo, borra el resto) y log en
    `backend/backups/backup_log.txt`. Antes de hacer nada, revisa si Docker
    Desktop/el contenedor están corriendo y, si no, los levanta (mismo
    patrón que el ritual manual de "inicia proyecto") — importante porque a
    las 2 a.m. es poco probable que ya estén arriba en un equipo de trabajo.
    **Probado end-to-end**: genera `.bak` real (~26 MB) y `.zip` de media
    real (~61 MB).
  - `restore_sqlserver.ps1` — runbook/script de restauración. Por defecto
    restaura el `.bak` más reciente en una base **de prueba**
    (`<MSSQL_NAME>_restore_test`), sin tocar la base real — usa
    `RESTORE FILELISTONLY` primero para obtener los nombres lógicos de los
    archivos y poder hacer `MOVE` (obligatorio al restaurar con nombre de
    base distinto). Con `-SobreBaseReal -Confirmar` restaura sobre la base
    real (para una recuperación real ante incidente). **Probado
    end-to-end**: restauró el `.bak` de la prueba anterior y se verificó con
    `SELECT COUNT(*) FROM usuario` → 11 filas, igual que la base real — el
    ciclo backup→restore es real, no solo "archivos que quedan ahí sin
    probar".
  - `registrar_tarea_backup.ps1` — registra la Tarea Programada de Windows
    ("SGSI - Backup diario", diario 2:00 a.m., `-WakeToRun` para que
    despierte el equipo si está dormido — si está **apagado** por completo,
    ninguna tarea programada se dispara, eso no lo resuelve nada). **Requiere
    PowerShell como Administrador** (`Register-ScheduledTask` con
    `-RunLevel Highest` da "Acceso denegado" sin elevación) — **pendiente que
    el usuario lo corra una vez, manualmente, en una PowerShell elevada**:
    ```
    powershell -ExecutionPolicy Bypass -File backend\scripts\registrar_tarea_backup.ps1
    ```
- Parámetros confirmados por el usuario (`AskUserQuestion`): **diario, a las
  2:00 a.m.**, **retener los últimos 14 backups**.
- `.gitignore`: se agregó `backend/backups/` (los `.bak`/`.zip` no deben
  subirse al repo) y `backend/*.log`.
- **Backup del código de la aplicación** (agregado después, a pedido del
  usuario — "que no solo se le haga a la base de datos sino a la
  aplicacion"): `Respaldar-Aplicacion` en `backup_sgsi.ps1` arma un `.zip` de
  todo el repo (backend + frontend) usando `robocopy /E /XD <excluidas>` a una
  carpeta temporal (`$env:TEMP`) y después `Compress-Archive` — evita copiar
  `venv/`, `node_modules/`, `__pycache__/`, `dist/`, `staticfiles/`, `.git/`,
  `backups/` (así mismo) y `media/` (ya respaldado aparte). **Sí incluye
  `backend/.env`** (sin el cual el código restaurado no arranca — tiene
  `DJANGO_SECRET_KEY`, password de BD, password de correo, etc.), así que la
  carpeta `backend/backups/aplicacion/` debe tratarse como sensible igual que
  el propio `.env` (permisos de archivo, no compartir el `.zip` sin cuidado).
  Zip probado: ~4 MB (todo el código fuente, sin lo generado).
- **Copia adicional en la carpeta "Documentos" de Windows** (agregado a pedido
  del usuario — "necesito que ese backup se guarde en la carpeta de
  documentos de mi equipo"): cada uno de los 3 archivos generados
  (`.bak`, `media_*.zip`, `aplicacion_*.zip`) se copia también, con
  `Copiar-A-Documentos` en `backup_sgsi.ps1`, a
  `Documentos\SGSI_Backups\{sqlserver,media,aplicacion}\` — misma rotación de
  14 aplicada ahí también. Se usa
  `[Environment]::GetFolderPath('MyDocuments')` (no
  `"$env:USERPROFILE\Documents"` a mano) para resolver la ruta real de
  Documentos aunque esté redirigida a OneDrive. Sigue siendo el mismo usuario
  de Windows tanto si se corre a mano como si lo dispara la Tarea Programada
  (`registrar_tarea_backup.ps1` ya usa `$env:USERDOMAIN\$env:USERNAME`), así
  que la carpeta de Documentos que se usa es la correcta en ambos casos.
  **Probado**: los 3 archivos aparecieron en
  `C:\Users\oberrio\Documents\SGSI_Backups\`.
- **Botón de backup manual en el frontend** (agregado a pedido del usuario —
  quería poder correrlo en horas de la mañana o al entrar al sistema, no solo
  esperar a las 2 a.m.): página nueva `/backups` (`frontend/src/features/
  sistema/pages/BackupsPage.tsx`), ítem de menú "Backups" — **admin-only**
  (`AdminRoute`, igual que Usuarios). Backend: `apps/core/views_backup.py`
  (`EstadoBackupView` GET, `EjecutarBackupView` POST — ambas con el permission
  class `apps.accounts.permissions.EsAdministrador`, ya existente, reutilizado
  en vez de crear uno nuevo), registradas en `apps/core/urls.py` (nuevo,
  incluido en `config/urls.py`). `EjecutarBackupView.post()` corre
  `backup_sgsi.ps1` con `subprocess.run(..., timeout=600)` (bloqueante — el
  botón queda en loading ~40 seg mientras corre de verdad, no hay cola de
  tareas en este proyecto todavía) y después llama al mismo comando de correo
  que usa la tarea programada. **Probado end-to-end** invocando la vista
  directamente con un usuario administrador real (sin pasar por login/JWT):
  `exito: True`, generó los 3 backups y envió el correo.
- **Aviso por correo al administrador** (agregado a pedido del usuario —
  "que mandara ese backup al correo", luego aclaró "o a un correo que se
  indique" en vez de depender de buscar superusuarios): comando
  `apps/core/management/commands/enviar_resumen_backup.py`, llamado tanto por
  `backup_sgsi.ps1` (al final de cada corrida, vía
  `venv\Scripts\python.exe manage.py enviar_resumen_backup`) como por
  `EjecutarBackupView` (in-process, con `call_command`, sin relanzar un
  subproceso). Destinatario: `settings.BACKUP_NOTIFICATION_EMAIL` (nueva
  variable en `backend/.env`, hoy apuntando al correo del usuario) — si se
  deja vacía, cae de vuelta a todos los `Usuario` con `is_superuser=True`.
  **Se intentó primero adjuntar los archivos de backup y NO funcionó**:
  Gmail bloqueó el correo con el `.zip` adjunto ("This message was blocked
  because its content presents a potential security issue"),
  independientemente del tamaño — y el `.bak` de la base de datos (~26 MB) ya
  de por sí supera lo que la mayoría de proveedores acepta una vez codificado
  en base64 (~33% más pesado). Se decidió **no adjuntar nada**: el correo es
  solo un aviso de texto con nombre/tamaño/fecha de cada backup y la
  indicación de que los archivos reales quedan en el servidor, en
  `backend/backups/`. Probado end-to-end (dos veces): el correo llega sin
  bloqueos.

### Auditoría Interna (ISO/IEC 27001:2022, cláusula 9.2)
- Construido a partir de documentos institucionales reales que el usuario
  aportó en la carpeta `Auditoria/9.2 auditoria interna/` del repo (no
  versionada en git): `PD-860-12` (procedimiento, 23 páginas — las 6 fases y
  roles vienen de ahí), `MT-860-05` (matriz de priorización, con la fórmula
  ponderada real y 13 procesos ya calificados), `FO-860-23` (programa anual),
  `FO-860-24` (plan de auditoría) y `FO-860-25` (lista de verificación). La
  primera búsqueda de estos dos últimos falló por un acento ("auditoría" vs
  el patrón de búsqueda sin tilde) — el usuario corrigió señalando que sí
  existían; quedó como lección: revisar búsquedas por nombre de archivo con
  tildes antes de concluir que un documento no existe.
- **`FO-860-25` reveló que son 4 tipos de hallazgo, no 3**: Conformidad, No
  Conformidad, Oportunidad de Mejora, Fortaleza — el informe `FO-860-22` solo
  narra las últimas 3 (una conformidad no requiere acción, solo deja
  constancia de que se revisó ese punto).
- **El catálogo `activos.Proceso` (14 registros) ya existía y coincide casi
  exactamente con los 13 procesos de la matriz** — se reutilizó directamente
  en vez de crear un catálogo de procesos nuevo. Dos discrepancias de nombre
  detectadas (no corregidas, son datos existentes fuera de alcance): la
  matriz dice "Auditoría" (con tilde) y el catálogo tiene "Auditoria" (sin
  tilde); la matriz dice "Gestión **Étnica** y Cultural" (coincide con el
  texto del procedimiento PD-860-12, y tiene sentido siendo una EPSI de salud
  indígena) pero el catálogo tiene "Gestión **Ética** y Cultural" — parece un
  error de tipeo en la carga original de `Proceso`. Si se corrige algún día,
  hay que re-sembrar `MatrizPriorizacionAuditoria` con el nombre correcto.
- **Modelos nuevos, todos en `apps/auditorias/models.py`** (se amplió la app
  existente de Hallazgos en vez de crear una app nueva, ya que es el mismo
  dominio):
  - `MatrizPriorizacionAuditoria` — proceso + año, 7 calificaciones (1-5),
    `puntaje_final`/`prioridad` son `@property` calculadas con la fórmula
    ponderada exacta (20/15/15/20/10/10/10 %, bandas ≥4.0 Alta / ≥3.0 Media /
    <3.0 Baja). Sembrada por migración de datos
    (`0012_seed_tipos_hallazgo_y_matriz_priorizacion.py`) con los 13 valores
    reales de `MT-860-05`, año 2025 (esa migración también agrega los
    `TipoHallazgo` `CONF` y `FORT` al catálogo — `AM`/`NC` ya existían con 17
    hallazgos reales usándolos, no se tocaron).
  - `ProgramaAuditoria` — una fila del programa anual (FO-860-23): año, tipo
    (Interna/Externa), proceso o `auditado` (texto libre, para externas),
    auditor líder, `mes_planeado` (un mes por fila — si hace falta repetir en
    varios meses, se agregan varias filas, igual que en el Excel real).
  - `Auditoria` — el Plan de Auditoría (FO-860-24): código autogenerado
    `AUD-<año>-NNN` (se reinicia cada año, mismo patrón que `Hallazgo.codigo`
    pero por año), FK opcional a `ProgramaAuditoria` (null si es
    extraordinaria), objetivo/alcance/criterios/metodología, auditor líder +
    equipo (M2M a `Empleado`), `estado` (Planificada → En ejecución →
    Cerrada, mismo patrón de bloqueo que `RevisionDireccion.finalizada`: una
    vez `CERRADA`, solo administrador puede editar).
  - `RiesgoPlanAuditoria` / `OportunidadPlanAuditoria` — filas de esas dos
    secciones del FO-860-24, específicas de CADA auditoría (no confundir con
    los riesgos/oportunidades genéricos del programa, que son texto fijo
    institucional documentado en el procedimiento, no datos).
  - `SesionAuditoria` — una fila del cronograma del FO-860-24 (ciudad, fecha,
    hora inicio/fin, proceso, auditado, auditor) — una auditoría puede visitar
    varios procesos en distintas sesiones.
  - `ItemVerificacionAuditoria` — una fila del checklist FO-860-25 (etapa
    P/H/V/A, elemento a revisar, requisito ISO, tipo de hallazgo,
    descripción). Acción `generar-hallazgo` (POST) crea un `Hallazgo` real del
    módulo ya existente cuando el tipo no es Conformidad — mapea
    NO_CONFORMIDAD→`NC`, OPORTUNIDAD_MEJORA→`AM`, FORTALEZA→`FORT`, hereda
    proceso de la sesión — así el hallazgo generado sigue el mismo flujo de
    seguimiento/cierre que ya existía, sin duplicar esa lógica.
  - `Hallazgo` ganó un campo `auditoria` (FK opcional, `SET_NULL`) para
    trazabilidad — los 17 hallazgos ya existentes quedan sin auditoría de
    origen (no se puede inventar retroactivamente), el vínculo aplica hacia
    adelante.
- **Endpoints** en `apps/auditorias/urls.py`: `matriz-priorizacion-auditoria/`,
  `programa-auditoria/` (+ acción `crear-auditoria` que materializa una fila
  en una `Auditoria` real), `auditorias/` (+ acción `docx` — solo si
  `estado=CERRADA`), `riesgos-plan-auditoria/`, `oportunidades-plan-auditoria/`,
  `sesiones-auditoria/`, `items-verificacion-auditoria/` (+ acción
  `generar-hallazgo`).
- **Informe de auditoría en Word (FO-860-22)**: `apps/auditorias/
  docx_builder_auditoria.py`, reutiliza la MISMA plantilla institucional que
  el acta de Revisión por la Dirección
  (`apps/revisiones/docx_templates/membrete_institucional.docx` — el usuario
  confirmó reutilizarla en vez de esperar una plantilla específica). Un
  bloque por cada proceso auditado (con Fortalezas / Aspectos por mejorar /
  No conformidades), tabla de consolidado general, conclusiones, firmas.
  **Bug real encontrado al generarlo por primera vez**: la plantilla tampoco
  define el estilo con nombre `'List Bullet'` (mismo problema que ya se
  documentó con `'Heading N'` en la sección del acta de Revisión por la
  Dirección) — corregido simulando la viñeta con un run de texto ("•  ...")
  en vez de `doc.add_paragraph(style='List Bullet')`. Si se agrega otro
  generador de `.docx` con esta plantilla, no asumir que un estilo con
  nombre existe sin revisar `doc.styles` primero.
- **Probado end-to-end de verdad** (no solo revisión de código): se creó una
  fila de programa → se materializó en auditoría → se completó objetivo/
  alcance/criterios/fecha → se agregó una sesión con proceso real → se
  agregó un item de checklist tipo No Conformidad → se generó su Hallazgo
  real (`H-018`) → se cerró la auditoría → se descargó el informe en Word y
  se verificó su contenido real con `python-docx` (título, tabla de info de
  7 filas, la no conformidad narrada, tabla de consolidado 3×4, tabla de
  firmas). Los datos de prueba se limpiaron después.
- **Frontend**: feature nuevo `frontend/src/features/auditoriaInterna/`
  (`types.ts`, `api.ts`, y páginas `MatrizPriorizacionPage`,
  `ProgramaAuditoriaPage`, `AuditoriasPage` + `AuditoriaDetalleDrawer` con
  pestañas Plan/Cronograma/Lista de verificación). Ítem de menú "Auditoría
  Interna" con submenú (Matriz de Priorización, Programa Anual, Auditorías).
  El `Hallazgo` existente (`features/auditorias/`) ganó los campos
  `auditoria`/`auditoria_codigo` de solo lectura. **No se pudo probar
  haciendo clic en el navegador en esta sesión** (sin herramienta de
  automatización de navegador disponible) — sí se verificó que TypeScript
  compila sin errores (`tsc --noEmit`), que el lint no marca nada nuevo, y
  que Vite sirve los módulos nuevos sin error de compilación. Revisar
  visualmente antes de darlo por completamente probado.
- **Ajustes de diseño encontrados al revisar un Plan de Auditoría real ya
  diligenciado** (carpeta `Auditoria/9.2 auditoria interna/Auditoria Interna
  realizada 2025/20251205 Plan de auditoría V 1.1.xlsx` — auditoría externa
  real ejecutada 9-11 dic 2025 por Mauricio Mantilla Álvarez, no versionada en
  git), corregidos en la misma sesión en que se construyó el módulo:
  - `RiesgoPlanAuditoria.responsable` y `OportunidadPlanAuditoria.responsable`
    **pasaron de FK a `Empleado` a texto libre** (`CharField`): el documento
    real combina varios roles en una sola celda (ej. "Auditor líder\nLíder
    del SGSI"), no una persona puntual del sistema — forzar un FK habría
    perdido esa fidelidad. Migración `0013_sesionauditoria_tema_and_more.py`
    (tablas nuevas sin datos de producción todavía, cambio sin riesgo).
  - `SesionAuditoria` ganó un campo `tema` (texto libre, "Tema / dominio
    auditado"): el cronograma real de una auditoría general del SGSI se
    organiza por tema/dominio (ej. "Gestión de Riesgos de Seguridad de la
    Información", "Seguridad terceros", "Continuidad de TI"), no
    exclusivamente por proceso organizacional — varios temas reales no tenían
    un `Proceso` del catálogo equivalente exacto. `proceso` (FK) se mantiene
    para cuando sí hay una coincidencia exacta (ej. "Gestión Humana").
    `SesionAuditoria.auditado` también pasó de `CharField(200)` a `TextField`
    por el mismo motivo de fidelidad (roles combinados, texto más largo).
  - **Esta auditoría real quedó cargada como dato** (migración
    `0014_seed_auditoria_2025_realizada.py`, idempotente — no duplica si se
    vuelve a migrar): `Auditoria` código `AUD-2025-001`, `estado=CERRADA`,
    con sus 2 riesgos y 1 oportunidad del plan, y 16 sesiones del cronograma
    real (se omitieron a propósito filas puramente logísticas del Excel como
    "Receso"/"Balance diario"/"Desplazamiento", que no aportan trazabilidad
    real). El auditor externo se cargó como `Empleado` nuevo ("Mauricio
    Mantilla Álvarez", cargo "Auditor Líder (externo)") — mismo patrón usado
    para nombrar personas sin cuenta de acceso al sistema.
  - **Actualización**: el usuario sí tenía también el Informe (FO-860-22) y la
    Lista de Verificación (FO-860-25) diligenciados de esta misma auditoría,
    en la misma carpeta — la primera búsqueda de esta sesión no los encontró
    (buscaba por patrones de nombre tipo "2025"/"realizada" que no calzaban
    con esos dos archivos), el usuario corrigió señalando que sí estaban.
    Cargados en migraciones posteriores (ver más abajo): ahora la auditoría
    **sí tiene 40 hallazgos reales** y un informe en Word con contenido real.
  - **Bug real de corrupción de datos encontrado y corregido durante esta
    carga** (no solo un problema de visualización): al extraer texto de los
    `.xlsx` con un script que hacía `print(...)` con la salida redirigida a
    un archivo vía `>` en Git Bash, el archivo resultante quedaba en
    **cp1252, no UTF-8** — los acentos no solo se veían mal en la terminal
    (como en otros casos ya documentados en este archivo), sino que el
    archivo en disco tenía bytes realmente distintos a UTF-8. Se detectó
    verificando los bytes crudos del archivo (`b'\xc3\xb1' in data`, etc.)
    antes de confiar en su contenido para escribir una migración. **Corregido
    de raíz**: los scripts de extracción ahora escriben directo a un archivo
    `.py` con `open(ruta, 'w', encoding='utf-8')` desde Python, sin pasar el
    texto con tildes por la consola de Git Bash en ningún momento (ni de
    entrada ni de salida) — así el archivo generado es UTF-8 real,
    verificable con `Read` (que si decodifica bien), no con la salida de
    `Bash` (que puede seguir mostrando mal el texto aunque el archivo esté
    bien — son dos problemas distintos, y solo el primero es corrupción real
    de datos). **Regla para el futuro**: si un script necesita producir texto
    con tildes que después se va a copiar a un archivo de código (como una
    migración), nunca usar `print(...) > archivo` en Git Bash — escribir el
    archivo directamente desde Python con `encoding='utf-8'` explícito.
  - **Migración `0015_seed_informe_y_checklist_2025.py`**: agrega al registro
    `AUD-2025-001` la nota de alcance real (exclusión de auditorías internas
    por principio de independencia), `fecha_elaboracion_informe`
    (2025-12-22) y las conclusiones generales reales del informe. Crea **40
    `Hallazgo` reales** (14 Fortalezas, 11 Oportunidades de Mejora, 15 No
    Conformidades) — uno por cada viñeta individual del informe (no un solo
    hallazgo por bloque de "no conformidades" con varias viñetas juntas),
    vinculados a `auditoria=AUD-2025-001`; la acción correctiva que el
    auditor ya había anotado (con nombres de pila de los involucrados) se
    guardó en `evidencia_asociada` — no se intentó convertir en un
    `Empleado`/`SeguimientoHallazgo` real porque son nombres de pila
    ambiguos, sin apellido, no identificables con certeza en el directorio.
    También crea **119 `ItemVerificacionAuditoria`** (el checklist real de
    las 12 hojas del FO-860-25), emparejados con la `SesionAuditoria`
    correspondiente por tema o por proceso cuando aplica (97 de 119 quedaron
    con sesión vinculada). Se detectaron y excluyeron 4 notas de campo
    ("antivirus Manaure sin gestión", "puerta de cubículos abierta",
    "cerraduras de archivadores dañadas", "suministro eléctrico
    intermitente") que aparecían **idénticamente duplicadas en 6 de las 12
    hojas** del Excel real — un artefacto de que el auditor duplicó la hoja
    plantilla para cada tema y no limpió un área de notas compartida; se
    cargaron **una sola vez**, bajo el tema "Sedes", para no inflar
    artificialmente el conteo de hallazgos.
  - **Ajuste de modelo adicional, encontrado al intentar generar el informe
    en Word con los 40 hallazgos ya cargados**: el generador solo mostraba 1
    de los 12 bloques de resultados (el único con un `Proceso` FK exacto,
    "Gestión Humana") — los otros 11 hallazgos-por-bloque no tenían forma de
    agruparse porque `Hallazgo` no tenía un campo de texto libre equivalente
    al `tema` que ya se le había agregado a `SesionAuditoria`. **Corregido**
    agregando `Hallazgo.tema` (`CharField`, igual patrón y misma
    justificación que `SesionAuditoria.tema`) — migración
    `0016_hallazgo_tema_alter_hallazgo_procesos.py` (también hizo
    `procesos` M2M explícitamente `blank=True`, ya que ahora es real que un
    hallazgo puede no tener ningún proceso del catálogo) + migración de
    backfill `0017_backfill_tema_hallazgos_2025.py` que le puso el tema
    correcto a los 40 hallazgos ya creados, reconstruyendo el orden exacto en
    que la migración 0015 los creó (no repite el texto completo de los
    bloques, solo los conteos por bloque). `apps/auditorias/
    docx_builder_auditoria.py` se reescribió para agrupar por proceso O por
    tema (lo que exista) en vez de solo por `auditoria.procesos_auditados` —
    **probado de nuevo end-to-end**: el Word ahora sí trae los 12 bloques de
    resultados reales.
  - **Informe también descargable en Excel, con el formato real FO-860-22**
    (a pedido del usuario, que quería el Excel real tal cual, no solo Word):
    `apps/auditorias/excel_builder_informe.py` + acción `xlsx` en
    `AuditoriaViewSet` (mismo criterio que `docx`: solo si
    `estado=CERRADA`). Reutiliza la plantilla real del usuario, copiada a
    `apps/auditorias/excel_templates/FO-860-22_informe_auditoria_interna.xlsx`.
    Se agregó `openpyxl==3.1.5` a `requirements.txt` (antes solo estaba
    instalado en el venv para analizar los `.xlsx` reales, ahora es una
    dependencia real de la app).
    **El reto real**: la plantilla en blanco solo trae 3 bloques de
    "PROCESO" pre-armados (filas 17, 28 y 42, con espaciados y alturas de
    fila distintas entre sí — probablemente ajustados a mano) y 11 filas de
    la tabla de consolidado — pero una auditoría real como `AUD-2025-001`
    tiene 12. La solución: usar **siempre el primer bloque (filas 17-27)
    como plantilla de estilo única**, eliminar los bloques 2 y 3 originales
    más el encabezado de "página 2" intermedio, e insertar tantas copias del
    bloque 1 como procesos reales haya (mismo criterio para las filas de
    consolidado si se necesitan más de 11).
    **Detalle técnico importante para quien toque este archivo después**:
    openpyxl **no ajusta las celdas combinadas (merged cells) al insertar o
    eliminar filas** — es una limitación documentada de la librería, no un
    descuido. La estrategia usada: desarmar TODAS las fusiones del sheet al
    principio, hacer toda la cirugía de filas solo sobre valores/estilos, y
    al final reconstruir cada fusión aplicando una función que traduce "fila
    original → fila nueva" (o `None` si la fila cayó dentro de la zona
    eliminada) — más las fusiones nuevas para los bloques/filas clonados,
    replicando el patrón relativo del bloque/fila 1.
    **Probado end-to-end de verdad, no solo que no lance excepción**: se
    generó el Excel de `AUD-2025-001` y se verificó con `openpyxl` que (a)
    los 12 bloques quedaron en las filas esperadas con espaciado uniforme de
    11 filas (17, 28, 39, ... 138), (b) el contenido de cada bloque
    (fortalezas/aspectos/no conformidades) coincide con los hallazgos reales,
    (c) la tabla de consolidado (fila 152 en adelante) tiene los 12 conteos
    exactos ya verificados antes, (d) conclusiones y firmas cayeron en las
    filas correctas, y (e) **no hay ninguna celda combinada superpuesta**
    (causa típica de que Excel reporte el archivo como corrupto al abrirlo) —
    se revisaron las 189 fusiones resultantes una por una contra las demás.
    **Limitación conocida, no corregida**: el campo "Responsable del
    proceso" del Excel (y del Word) sale en blanco ("—") para varios de los
    12 bloques porque el nombre del proceso en el Informe (ej. "Gestión de
    riesgos de SI") no coincide textualmente con el `tema` de la
    `SesionAuditoria` correspondiente (ej. "Gestión de Riesgos de Seguridad
    de la Información", del Plan) — son la misma auditoría real pero el
    propio Excel del usuario nombra el mismo tema distinto en el Plan que en
    el Informe. No se intentó una coincidencia difusa (fuzzy matching) entre
    esos nombres por el riesgo de emparejar mal dos temas que sí son
    distintos.
  - **Ajustes pedidos por el usuario tras ver el módulo en pantalla (2026-09-23)**:
    1. **Trazabilidad Auditoría↔Programa visible**: no había forma de saber, en
       pantalla, si una `Auditoria` venía de una fila del Programa Anual o
       era suelta. `AuditoriaSerializer` ganó `programa_descripcion`
       (`SerializerMethodField`, ej. "Programa 2025 — Diciembre (SGSI)" o
       `null` si no tiene programa). Se muestra en una columna "Origen
       (programa)" nueva en `AuditoriasPage` y como subtítulo del
       `AuditoriaDetalleDrawer`.
    2. **Se quitó la descarga en Word del informe de auditoría**: el usuario
       solo quiere Excel para este documento. Se eliminó el botón "Word" de
       `AuditoriasPage` y `AuditoriaDetalleDrawer`, la acción `docx` de
       `AuditoriaViewSet`, y el archivo `apps/auditorias/
       docx_builder_auditoria.py` completo (código muerto, no lo usaba nada
       más). **No se tocó** `apps/revisiones/docx_builder.py` (el acta de
       Revisión por la Dirección sigue en Word — es un documento distinto,
       el usuario no pidió quitar ese).
    3. **Botones para descargar las plantillas en blanco** (FO-860-24 Plan y
       FO-860-22 Informe, sin datos de ninguna auditoría) en la parte
       superior de `AuditoriasPage`. Nuevas vistas de solo lectura
       `PlantillaPlanAuditoriaView`/`PlantillaInformeAuditoriaView`
       (`IsAuthenticated`, `FileResponse` directo) sirviendo los mismos
       archivos ya copiados a `apps/auditorias/excel_templates/` — se
       agregó ahí también `FO-860-24_plan_auditoria.xlsx` (antes solo
       estaba el del informe). Rutas nuevas:
       `/api/v1/auditorias-plantillas/plan/` y `/informe/`.
       Probado end-to-end (las 3 cosas) contra la API real.
- **Navegación: "Hallazgos de auditoría" se movió dentro del submenú
  "Auditoría Interna"** (2026-09-23, a pedido del usuario) — antes era un
  ítem de primer nivel independiente en `Shell.tsx`. Ahora es el 4º hijo del
  submenú (después de Matriz de Priorización, Programa Anual y Auditorías),
  con el mismo `perm: 'auditorias.view_hallazgo'` y sin ícono propio (los
  hijos de submenú no llevan ícono en este layout). La ruta (`/hallazgos`) y
  la página (`HallazgosPage.tsx`) no cambiaron, solo su ubicación en el
  menú lateral — sigue viviendo en `features/auditorias/`, no se movió de
  carpeta.
- **Edición de items de la Lista de Verificación** (2026-09-24, a pedido del
  usuario: "necesito tener la opción de editar estos campos... a la hora de
  hacer la migración algunos datos quedaron incompletos" — se refería a
  `otros_requisitos`/`descripcion_hallazgo` de la carga real de la migración
  0015, algunos vacíos o truncados en el Excel original). Antes solo se
  podía "Generar hallazgo" o "Eliminar" cada fila del checklist en
  `AuditoriaDetalleDrawer.tsx` — no había forma de corregir un dato ya
  cargado sin borrar la fila entera. Se agregó botón **"Editar"** (columna
  de acciones, junto a "Eliminar") que abre un `Modal` con los mismos
  campos del formulario de "Agregar item" (sesión, etapa, requisito ISO,
  tipo de hallazgo, descripción del elemento, descripción del hallazgo) más
  **"Otros requisitos"** (que el formulario de alta nunca tuvo como campo
  editable, solo se podía fijar por carga masiva) — todos precargados con
  los valores actuales del item. Guarda con `actualizarItemVerificacion`
  (`PATCH /items-verificacion-auditoria/:id/`, ya existía en `api.ts`, no
  se tocó backend). Respeta el mismo `puedeEditar` que el resto de la
  pestaña (bloqueado si la auditoría está `CERRADA` y el usuario no es
  administrador). Probado end-to-end contra la API real
  (`APIRequestFactory` + `force_authenticate`): PATCH de
  `otros_requisitos`/`descripcion_hallazgo`/`requisito_iso` sobre un item
  real de AUD-2025-001 → 200, valores reflejados, y reversión a los
  originales confirmada.

### Usuarios
- El campo "Área" fue reemplazado por "Dirección" (FK, `Dirección 1 — N
  Usuarios`). El módulo de Usuarios (menú, ruta y API) solo es visible para
  administradores (`is_superuser`).

### Roles y permisos (2026-10-14, a pedido del usuario)
- **Motivo**: el usuario preguntó cómo estaba construido el flujo
  Roles↔Usuarios↔Permisos, imaginando: crear un rol con sus permisos →
  crear/editar un usuario asignándole ese rol → opcionalmente darle al
  usuario algún permiso individual adicional aparte del rol. Se investigó
  (sin tocar código) y se confirmó que el MODELO ya existía (`Rol` como
  envoltura 1-a-1 sobre `Group` de Django, `UsuarioRol` como tabla puente
  que sincroniza `usuario.groups`, y la resolución de permisos
  `has_perm()`/`hasPerm()` ya funcionaba de punta a punta) pero **ninguna
  de las tres acciones tenía UI/API de alto nivel** — solo eran posibles
  desde el admin crudo de Django, en pantallas separadas y desconectadas.
  El usuario pidió construir esas tres piezas.
- **Backend — `RolSerializer`** (`apps/accounts/serializers.py`) ganó
  `permisos` (entrada: ids de `Permission`, se traducen a
  `grupo.permissions.set(...)` en `create()`/`update()`) y
  `permisos_detalle` (salida: detalle legible, para marcar los checkboxes
  correctos al editar). `es_rol_sistema` quedó en `read_only_fields` (no se
  puede alternar vía API, solo por fixture/admin). Nuevo
  `PermisoSerializer`/`PermisoViewSet` (solo lectura, `EsAdministrador`,
  sin override de paginación — con ~250 permisos reales caben en una sola
  página del `PAGE_SIZE=500` global, igual que todo lo demás).
- **Backend — `UsuarioSerializer`/`UsuarioCreateSerializer`** ganaron
  `roles_ids` (ids de `Rol`, con `source='roles'` — ese `source` NO apunta
  a la property real `Usuario.roles` para nada funcional, solo es la clave
  dentro de `validated_data`, ya que el campo es `write_only`) y
  `permisos_ids` (ids de `Permission`, `source='user_permissions'`, el M2M
  real heredado de `PermissionsMixin`). `UsuarioSerializer` también ganó
  `permisos_directos` (lectura, `user_permissions` con detalle) para que el
  frontend pueda mostrar/precargar qué permisos individuales ya tiene un
  usuario, aparte de los de sus roles.
- **Dos bugs reales encontrados y corregidos probando con datos reales (no
  solo revisando el código)**:
  1. `_sincronizar_roles()` (función nueva en serializers.py, crea/quita
     filas `UsuarioRol` para igualar la lista de roles pedida) inicialmente
     quitaba los roles sobrantes con
     `UsuarioRol.objects.filter(...).delete()` — un `.delete()` de
     **queryset** hace un DELETE masivo en SQL y **no llama** al `.delete()`
     sobreescrito de `UsuarioRol` (el que hace
     `usuario.groups.remove(grupo)`). Resultado: la fila `UsuarioRol` 
     desaparecía pero el usuario se quedaba en el `Group` — conservaba los
     permisos del rol que supuestamente se le acababa de quitar. Se
     corrigió iterando y borrando cada instancia (`for ... : obj.delete()`),
     para que el override sí se dispare.
  2. `RolViewSet.perform_destroy` borraba el `Rol` directo — pero
     `Rol.grupo` es `on_delete=CASCADE` desde `Group` hacia `Rol` (si se
     borra el Group se borra el Rol), **no al revés**: borrar el Rol dejaba
     el `Group` huérfano en la BD, sin limpiar su membresía M2M. Se corrigió
     para borrar `instance.grupo` (eso sí cascada hacia el Rol vía el
     colector del ORM, y limpia automáticamente `usuario.groups` de todos
     los que lo tenían).
  - Ambos se detectaron y verificaron con `APIRequestFactory` contra datos
    reales (crear rol+usuario, quitar el rol, verificar `UsuarioRol` +
    `usuario.groups` + `has_perm()` con una instancia **fresca** de
    `Usuario` — importante: `has_perm()`/`get_all_permissions()` cachean el
    resultado en la propia instancia de Python, `refresh_from_db()` NO
    limpia ese cache, así que reutilizar el mismo objeto Python entre
    chequeos da falsos negativos/positivos — hay que pedir
    `Usuario.objects.get(...)` de nuevo para cada chequeo real).
  - También se protegió: borrar un Rol con `es_rol_sistema=True` (los 4
    reales: ADMINISTRADOR, CONSULTA, GESTION, LIMITADO) devuelve 400 en vez
    de borrarlo.
- **Frontend — nuevo módulo "Roles"** (`features/accounts/pages/RolesPage.tsx`
  + `components/RolFormModal.tsx`, ítem de menú solo para administradores,
  igual que Usuarios): crear/editar un rol con selector de permisos
  agrupado por módulo (`components/PermisosSelector.tsx`, nuevo —
  `Collapse` + `Checkbox.Group` por `app_label`, con checkbox "marcar todo
  el módulo" en cada encabezado y buscador; reutilizado también dentro del
  formulario de Usuario, para no duplicar esa lógica).
- **Frontend — `UsuarioFormModal.tsx`** ganó un `Select` multi-selección de
  **Roles** y, dentro de un panel colapsable "Permisos individuales
  adicionales (opcional)", el mismo `PermisosSelector` — exactamente el
  flujo que pidió el usuario (rol(es) + permiso suelto opcional desde el
  propio usuario).
- Probado end-to-end contra la API real: crear rol con permisos → crear
  usuario con ese rol → `has_perm` correcto vía el rol; asignar permiso
  individual aparte → `has_perm` correcto sin depender de ningún rol;
  quitar el rol → se pierde el permiso del rol pero se conserva el
  individual; borrar el rol con un usuario todavía asignado → el usuario
  pierde el permiso correctamente y el `Group` no queda huérfano; nombre de
  rol duplicado → 400 con mensaje claro (el `UniqueValidator` automático de
  DRF ya da un mensaje aceptable en español aquí, a diferencia del caso de
  `Documento.codigo`, así que no hizo falta un `validate_nombre` custom).
- **Navegación (mismo día, pedido de seguimiento)**: el usuario pidió
  agrupar "Roles" dentro del módulo de "Usuarios" bajo un único módulo
  llamado "Gestión de Usuarios", y de paso incluir también "Empleados" ahí.
  En `Shell.tsx` los tres ítems planos (`usuarios`, `roles`, `empleados`)
  se reemplazaron por un único padre `gestion-usuarios` con `children`
  (mismo patrón ya usado en "Auditoría Interna"/"Seguimiento Anexo A"; los
  hijos no llevan ícono en este layout). El padre NO lleva `adminOnly` —
  el gating quedó en cada hijo individualmente (`usuarios`/`roles` con
  `adminOnly: true`, `empleados` con su `perm: 'accounts.view_empleado'`
  de siempre), porque `construir()` filtra cada nodo por separado y no
  propaga el `adminOnly` del padre a los hijos; ponerlo en el padre habría
  ocultado "Empleados" a usuarios no-superusuario que sí tienen el permiso,
  cambiando sin querer su visibilidad actual. Las rutas en `App.tsx`
  (`/usuarios`, `/roles`, `/empleados`) no cambiaron. Iconos `IdcardOutlined`
  y `LockOutlined` quedaron sin uso tras el cambio y se removieron del
  import.

### Riesgos
- `activos` es multi-selección (M2M), no un solo activo.
- Se eliminó el campo/modelo `Vulnerabilidad` por completo.
- `Probabilidad` (1-5) e `Impacto` (1/5/10/15/20) son listas desplegables con
  nombre y descripción, no números libres.
- `Riesgo inherente` = Probabilidad × Impacto.
- `Nivel de riesgo` (Bajo/Medio/Alto/Crítico) es una **matriz de referencia
  exacta 5×5** de la entidad (`Riesgo._MATRIZ_NIVEL_DE_RIESGO` en el backend, y
  copia idéntica en `frontend/src/features/riesgos/nivelRiesgo.ts`). Si se
  ajusta, editar **ambos** archivos.
- Mapa de calor visual (`MapaCalorRiesgosModal`) accesible desde el formulario y
  la lista.
- El campo `estado` de Riesgo se eliminó del modelo; la "Opción de Tratamiento"
  (Mitigar/Transferir/Evitar/Aceptar) vive en `TratamientoRiesgo`, con
  formulario propio en el frontend (`GestionarTratamientoModal`).
- **`codigo` de Riesgo (R-001, R-002...) es autogenerado, secuencial y
  no editable** desde el formulario (se quitó el campo del formulario de
  creación). Backend: `Riesgo.save()` llama a `_siguiente_codigo()` (mismo
  patrón que `Hallazgo`/`Incidente` con prefijos `H-`/`INC-`) si `codigo` viene
  vacío; `codigo` está en `read_only_fields` del serializer.
- **Tarjetas KPI** (`RiesgosPage.tsx`): "Total" + una por cada estado de
  tratamiento (`Sin tratamiento` / `Pendiente` / `Vencido` / `Completado`,
  calculado sobre el tratamiento más reciente de cada riesgo), clicables
  (toggle) para filtrar la tabla. Cada tarjeta muestra un **desglose por Nivel
  de riesgo** (Crítico/Alto/Medio/Bajo) debajo del número. Las tarjetas usan
  `Row align="stretch"` + `Card height:'100%'` para que todas queden de la
  misma altura aunque alguna no tenga desglose que mostrar (p.ej. "Sin
  tratamiento" en 0).
- **Columna "Activos" clicable, con detalle de solo lectura (2026-10-08, a
  pedido del usuario)**: antes mostraba texto plano (`nombres.join(', ')`).
  Ahora cada activo es un `Tag` clicable (`riesgo.activos[i]` +
  `riesgo.activos_nombres[i]`, arrays paralelos alineados por índice — el
  tipo `Riesgo` no trae objetos combinados id+nombre) que abre
  `ActivoDetalleModal` (nuevo, en `features/activos/components/`) con la
  misma información del módulo de Activos, vía `Descriptions` de antd
  (primer uso de `Descriptions` en el proyecto — no había precedente ni
  modal de solo lectura para un Activo, solo `ActivoFormModal`, que es
  editable). No se creó un endpoint `fetchActivo(id)` nuevo: `RiesgosPage`
  reusa el `useQuery(['activos'], fetchActivos)` ya cacheado por
  `ActivosPage` (mismo queryKey) y busca el activo por id en el cliente —
  sin golpear el backend de nuevo si `ActivosPage` ya se visitó antes.
  - **Primer intento descartado por el usuario**: colapsar a un solo `Tag`
    ("N activos" + `Popover` con el detalle) — el usuario lo rechazó
    ("no me gustó... necesito que se vean los activos"), quería seguir
    viendo los nombres directamente en la celda, solo que la celda
    aprovechara mejor su ancho real.
  - **Causa raíz real del espacio desperdiciado**: no era que la columna
    necesitara ser más angosta, sino que `Table` de antd usa
    `tableLayout="auto"` por defecto — el `width` de cada columna es solo
    una sugerencia; el navegador redistribuye el ancho real según el
    contenido de TODAS las columnas, dejándole a "Activos" más espacio del
    declarado y esa diferencia quedaba vacía debajo del único `Tag`
    visible. Se agregó `tableLayout="fixed"` a la `<Table>` (todas las
    columnas ya tenían `width` explícito, suman 1450 ≈ `scroll.x`) para que
    los anchos declarados se respeten de verdad. Con eso, los `Tag` de
    cada activo (restaurados, ya no colapsados) vuelven a verse todos,
    envueltos dentro del ancho real de 170px — varios por línea antes de
    saltar, en vez de uno por línea. Se redujo también el padding/tamaño de
    fuente de cada `Tag` (11px, padding `0 5px`) para que quepan más por
    línea.
  - **Nombres largos truncados dentro de la propia celda (mismo día, a
    pedido del usuario)**: con `tableLayout="fixed"`, un nombre de activo
    más largo que el ancho de un `Tag` individual se desbordaba
    visualmente sobre la columna "Amenaza" vecina (el `Tag` de antd usa
    `white-space: nowrap` por defecto, sin recorte). Se le agregó al
    `Tag` `maxWidth: '100%'` + `overflow: hidden` + `textOverflow:
    'ellipsis'` + **`minWidth: 0`** (el detalle que realmente lo
    resuelve: sin esto, un hijo flex de `Space wrap` no se encoge por
    debajo del ancho de su propio contenido — es un comportamiento
    estándar de flexbox, no un bug de antd — así que el recorte nunca
    llegaba a aplicarse). Cada `Tag` se envolvió además en un `Tooltip`
    que muestra el nombre completo al pasar el cursor — el detalle
    completo también se ve igual al hacer clic (`ActivoDetalleModal`).
  - **Filas con texto "montado" entre columnas Activos/Amenaza
    (2026-10-15, a pedido del usuario)**: con riesgos que tienen varios
    activos (4-6) y una descripción de amenaza larga, las filas crecían
    mucho y de forma muy dispareja entre columnas — el usuario reportó
    (con captura) texto de una columna/fila superpuesto visualmente sobre
    el de la siguiente. Dos ajustes: (1) el contenedor `Space wrap` de
    "Activos" ahora usa `width: '100%'` en vez de `maxWidth: '100%'` —
    un `Space` es `inline-flex`, que por defecto se ajusta a su
    contenido; `maxWidth` solo pone un tope pero no garantiza que tome el
    ancho real de la celda, mientras que `width: '100%'` sí lo fuerza,
    haciendo que el recorte con elipsis de cada `Tag` sea confiable de
    verdad. Además la celda completa se envolvió en un `div` con
    `maxHeight: 68` + `overflowY: 'auto'` (scroll interno si hay muchos
    activos, en vez de crecer sin límite). (2) La columna "Amenaza" pasó
    de texto plano envuelto en un `Tooltip` (que dejaba que el párrafo
    completo se envolviera en tantas líneas como hiciera falta) a
    `Typography.Paragraph` con `ellipsis={{ rows: 3, tooltip: ... }}` —
    antd recorta a 3 líneas con "…" y muestra el texto completo en un
    tooltip nativo, sin necesidad de CSS manual. Con ambas columnas
    acotadas a una altura similar (~68-70px), las filas quedan parejas y
    no hay margen para que el contenido de una invada visualmente la
    fila vecina.
  Las constantes de etiquetas/colores de Activo (`NOMBRE_CLASE`,
  `NOMBRE_TIPO_ACTIVO`, `COLOR_ETIQUETADO`, `COLOR_ESTADO`,
  `COLOR_CRITICIDAD`, `NOMBRE_CRITICIDAD`) se **extrajeron** de
  `ActivosPage.tsx` (donde vivían como constantes locales no exportadas) a
  un archivo nuevo compartido `features/activos/etiquetas.ts`, para
  reutilizarlas en el modal nuevo sin duplicarlas — `ActivosPage.tsx` ahora
  importa desde ahí en vez de declararlas. Se agregó también
  `NOMBRE_NATURALEZA` (no existía, necesario para mostrar el campo
  `naturaleza` del Activo en el detalle).
- **Mismo patrón aplicado al módulo de Activos, en sentido inverso
  (2026-10-08, a pedido del usuario)**: ahora en `ActivosPage.tsx` la
  columna **"Nombre"** es clicable (`Typography.Link`) y abre el mismo
  `ActivoDetalleModal` reutilizado de Riesgos. Además:
  - **La columna "Acciones" (Editar/Eliminar) se quitó de la tabla
    principal** y esos botones ahora viven **dentro de
    `ActivoDetalleModal`**, en su footer — se le agregaron props opcionales
    `onEditar`/`onEliminar` (ambas con su propio chequeo `hasPerm` interno,
    vía `useAuth`, igual que el resto de modales del proyecto); si no se
    pasan esas props (como al abrirlo desde `RiesgosPage`), el footer no
    muestra ningún botón de acción — queda puramente informativo ahí.
    `ActivosPage.tsx` cierra el modal de detalle al pulsar Editar (abre
    `ActivoFormModal`) o Eliminar (dispara la misma mutación de antes).
  - **Columna nueva "Riesgo asociado"**: muestra el/los código(s) de
    Riesgo (`R-001`, etc., como `Tag` con el color de `COLOR_NIVEL_RIESGO`)
    de cualquier `Riesgo` cuyo `activos` (M2M) incluya a ese Activo — **la
    relación no viene invertida desde el backend**, así que se calcula en
    el cliente con `riesgosPorActivoId` (un `Map<number, Riesgo[]>`
    construido con `useMemo` recorriendo `riesgo.activos` de todos los
    riesgos, igual que `riesgosPorActivoId.get(activo.id)`). Si un activo
    está relacionado a varios riesgos, se muestran todos sus códigos. Cada
    `Tag` es clicable y abre `RiesgoDetalleModal` (nuevo, en
    `features/riesgos/components/`, solo lectura vía `Descriptions` +
    una tabla compacta de sus tratamientos — sin acciones de edición, no
    se pidieron ahí). `ActivosPage` trae los riesgos con
    `useQuery(['riesgos'], fetchRiesgos)`, reusando la caché de
    `RiesgosPage` si ya se visitó, mismo criterio que el punto anterior.
  - **Backend ajustado para exponer la relación ya invertida (mismo día, a
    pedido del usuario)**: el usuario preguntó si la relación
    Riesgo↔Activo estaba "bien organizada, con referencia a las bases de
    datos" — se confirmó que **ya era un M2M real de Django**
    (`Riesgo.activos`, `db_table='riesgoActivos'`, tabla de unión propia
    con FK a ambas tablas — no había nada que corregir ahí) y que el M2M
    ya traía `related_name='riesgos'` sin usar. Se aprovechó: `
    ActivoSerializer` ganó `riesgos_ids`/`riesgos_codigos`
    (`SerializerMethodField`, ordenados por código vía
    `obj.riesgos.all()`) — mismo patrón de arrays paralelos ya usado en
    todo el proyecto (`activos`/`activos_nombres` en `Riesgo`, etc.).
    `ActivoViewSet.queryset` ganó `.prefetch_related('riesgos')` para
    evitar N+1 en el listado. En el frontend, `ActivosPage.tsx` dejó de
    invertir la relación manualmente (recorrer todos los riesgos y
    agruparlos por `activo.id`) — ahora lee `activo.riesgos_ids`/
    `riesgos_codigos` directo del payload, y solo usa el `useQuery(['
    riesgos'])` para un lookup O(1) por id (`riesgosPorId`) cuando hay que
    abrir el detalle completo de un riesgo (tratamientos, amenaza, etc.,
    que no viajan en el payload liviano de Activo). Probado end-to-end
    contra la API real (`APIRequestFactory`): `GET /activos/:id/` y
    `GET /activos/` (200, 39 de 200 activos con riesgo asociado,
    `riesgos_ids`/`riesgos_codigos` alineados por índice) — además
    `manage.py check` sin errores (no hizo falta migración: solo cambiaron
    serializer/queryset, ningún campo de modelo).
- Columna **"Amenaza"** de la tabla: el texto visible es `amenaza_nombre`
  (`Amenaza.nombre`, `CharField(max_length=150)` — puede venir truncado si el
  dato original era más largo). El **tooltip al pasar el mouse** usa
  `amenaza_descripcion` (`Amenaza.descripcion`, `TextField` sin límite, suele
  tener el texto completo) con fallback a `amenaza_nombre` si no hay
  descripción — expuesto como `amenaza_descripcion` en `RiesgoSerializer`.

### Documentos (control de versiones estilo ISO 9001)
- Se eliminó el campo `descripcion` de `Documento`.
- Las nuevas versiones de un documento **ya NO crean una fila nueva** en la
  tabla de Documentos: se acumulan como historial en `VersionDocumento`
  (versión, `fecha_version`, cambios/descripción, responsable, archivo
  evidencia). Al crear un `Documento` con archivo se genera automáticamente la
  "Versión inicial" (`DocumentoViewSet.perform_create`); al agregar una nueva
  `VersionDocumento` se sincroniza `Documento.version_actual`/`archivo`
  (`VersionDocumentoViewSet.perform_create`).
- El **título/nombre del documento es clicable** y abre
  `HistorialVersionesModal` con todas las versiones históricas + formulario
  para agregar una nueva.
- **Vista previa de archivos** (`PrevisualizarDocumentoModal.tsx`): soporta
  PDF, imágenes (png/jpg/jpeg), texto plano (txt/csv) y **Excel**
  (xlsx/xls/xlsm — parseado en el navegador con `xlsx`/SheetJS, renderizado
  como tabla HTML con pestañas si el libro tiene varias hojas).
  - **Word (.docx) y PowerPoint (.pptx) también con vista previa (2026-10-16,
    a pedido del usuario)**: antes solo PDF/imagen/Excel se veían embebidos;
    Word, PowerPoint y sus formatos antiguos solo se podían descargar.
    - **Primer intento, revertido — conversión a PDF vía LibreOffice en el
      servidor**: el usuario, dado a elegir entre un enfoque solo-navegador
      (menor fidelidad) o instalar LibreOffice en el servidor y convertir
      Word/PowerPoint/ODF a PDF al vuelo (`soffice --headless
      --convert-to pdf`, con caché en disco), eligió inicialmente la
      segunda opción por mayor fidelidad. Se instaló LibreOffice con
      `winget install TheDocumentFoundation.LibreOffice` (quedó instalado
      en el equipo) y se implementó un `PrevisualizacionArchivoMixin` en el
      backend — pero **`soffice.exe` no pudo ejecutarse: Windows devolvía
      "Acceso denegado"** incluso con permisos de administrador. Se
      investigó con los logs del equipo (`Get-WinEvent`,
      `Get-AppLockerPolicy`, `Get-MpThreatDetection`) y se encontró que el
      equipo tiene **Sophos** (antivirus/EDR corporativo) activo, que con
      alta probabilidad bloquea la ejecución de binarios recién instalados
      sin reputación conocida — un control de seguridad legítimo del
      equipo/dominio (`anaswayuuepsi`), no algo que deba intentar saltarse.
      Ante esto se le presentó la decisión al usuario (pedir a TI que
      autorice `soffice.exe` en Sophos Central, vs. cambiar de enfoque) y
      **eligió el enfoque solo-navegador** para no depender de TI. El
      código del `PrevisualizacionArchivoMixin`/`SOFFICE_PATH` se revirtió
      por completo (no quedó nada de esto en el repo); LibreOffice sigue
      instalado en el equipo por si más adelante TI lo autoriza y se
      retoma ese camino con mejor fidelidad.
    - **Lo que sí quedó implementado (solo frontend, sin tocar el
      backend, sin costo)**: nuevos tipos `'word'` y `'powerpoint'` en
      `tipoDeArchivo()`. **Word (.docx)** se convierte a HTML en el propio
      navegador con la librería `mammoth` (buena fidelidad: texto,
      títulos, negritas/cursivas, listas).
      **PowerPoint (.pptx)** — tres intentos hasta encontrar una librería
      que de verdad funcionara:
      1. Extraer solo el texto de cada diapositiva con `jszip` (sin diseño
         visual) — descartado por pedido del usuario de algo con mejor
         fidelidad.
      2. **`pptx-browser`** (MIT, cero dependencias) — se integró
         completa, pero probada contra un .pptx real del sistema
         (`ALC-860-01_Alcance_SGSI_V_2.0.pptx`, 13 diapositivas) resultó
         ser un **bug real de la librería**: las 13 diapositivas
         renderizaban en blanco absoluto (0 píxeles no-blancos de 455.400
         en cada canvas), por un `ReferenceError: Cannot access 'defRPr'
         before initialization` dentro de su propio `renderTextBody()` —
         reproducible al 100%, en todas las diapositivas. Diagnosticado
         copiando el archivo real a `frontend/public/_debug/` y
         ejecutándolo con Playwright headless contra una ruta de prueba
         temporal (`/debug-pptx`, un componente React ad-hoc) para leer la
         consola del navegador y contar píxeles por canvas — todo
         revertido/borrado después del diagnóstico. Se desinstaló por
         completamente inutilizable.
      3. **`pptxviewjs`** (MIT, API `PPTXViewer` con `loadFile()` +
         `renderSlide(indice, canvas)` + `getSlideCount()`) — probada con
         el mismo método contra el mismo archivo real: SÍ renderiza
         correctamente (texto, tablas, diagramas con colores, imágenes),
         confirmado visualmente con una captura de pantalla real. Quedó
         como la solución final. Requiere `jszip` y `chart.js` como
         dependencias (el propio paquete las importa internamente, aunque
         no se usen gráficos). Detalle de implementación importante: la
         librería ajusta el contenido de la diapositiva **dentro de las
         dimensiones que tenga el `<canvas>` en el momento de llamar a
         `renderSlide`** (preservando la proporción real, sin deformar —
         usa `scale = min(ancho/anchoReal, alto/altoReal)` y centra) —  por
         eso cada `<canvas>` se crea con `style.width/height` fijos
         (740×480) ANTES de renderizar; si no, cae al tamaño por defecto
         de un `<canvas>` sin atributos (300×150, el default del estándar
         HTML, no del archivo). El `<div ref={contenedorPptxRef}>` donde
         se van insertando los canvases (uno por diapositiva, de forma
         secuencial con `await` en un loop) se monta siempre que
         `tipo === 'powerpoint'` (oculto con `display:none` mientras
         `cargando` es true) y NO dentro del bloque condicionado por
         `!cargando` como el resto de tipos — si solo existiera después de
         cargar, la `ref` estaría vacía (`null`) en el momento en que se
         necesita hacer `appendChild` de cada canvas.
      Los formatos antiguos **.doc/.ppt** (binarios, no son un zip de
      XML/OOXML) se quedan sin vista previa (solo descarga) — ni
      `mammoth` ni `pptxviewjs` les sirven, y no se instaló nada adicional
      para cubrirlos dado que el camino de mayor fidelidad para TODOS los
      formatos (LibreOffice) quedó bloqueado por Sophos, y las
      alternativas de pago (Aspose) y de infraestructura nueva (Gotenberg
      en Cloud Run — descartado también porque el destino de producción
      son Windows Server en GCP sin Office/LibreOffice y el usuario no
      quiso agregar infraestructura nueva en la nube) quedaron fuera de
      alcance a pedido del usuario.
      **Lección para el futuro**: antes de confiar en una librería JS de
      terceros para renderizar formatos de archivo complejos (Office,
      CAD, etc.), probarla contra un archivo REAL del sistema (no un
      ejemplo de juguete de la documentación) — `pptx-browser` tenía buena
      pinta en el papel (MIT, cero dependencias, API limpia) pero estaba
      completamente rota en la práctica contra contenido real.
- **Tarjetas KPI** (`DocumentosPage.tsx`) agrupadas por **Tipo** (12 tipos fijos
  del enum `TipoDocumento`, el 12º — `ALCANCE`/"Alcance" — agregado el
  2026-10-14 a pedido del usuario, tras detectar en la comparación contra el
  archivo real que `ALC-860-01` "Alcance del SGSI" no tenía tipo equivalente
  en el sistema; migración `0014_alter_documento_tipo.py`): "Total" + una por
  tipo, paleta categórica de 12 colores (8 validados del skill de dataviz +
  4 extendidos), clicables (toggle).
  Las constantes `NOMBRE_TIPO`/`TIPOS_DOCUMENTO` se extrajeron a
  `features/documentos/tipoDocumento.ts` (2026-10-14, para reutilizarlas en
  `ListadoMaestroModal` sin duplicarlas — mismo criterio que
  `features/activos/etiquetas.ts`).
- **Listado Maestro de Documentos SGSI (2026-10-14, a pedido del usuario, con
  la plantilla real)**: el usuario compartió el Excel institucional real
  "Listado Maestro de Documentos SGSI.xlsx" (colocado en la raíz del repo, no
  versionado en git) — una hoja "Listado" consolidada + una hoja por tipo
  (Manual, Política, Procedimiento, Plan, Formato, Guía, Matriz, Programa,
  Protocolo), columnas PROCESO / SUB PROCESO / TIPO DE DOC. / CODIGO DE
  PROCESO / CONSECUTIVO / CODIGO DOCUMENTO / NOMBRE DEL DOCUMENTO / VERSION /
  OBSERVACIONES, logo institucional. Se copió a
  `apps/documentos/excel_templates/Listado_Maestro_de_Documentos_SGSI.xlsx`.
  - **Se regenera en caliente en cada descarga, nunca un archivo "congelado"**
    (pedido explícito del usuario: "integralo para que cada documento que se
    vaya guardando en el sistema lo agregue automático al listado y grupo que
    corresponda") — `apps/documentos/excel_builder_listado.py`
    (`generar_listado_maestro_xlsx()`) abre la plantilla real, limpia el
    rango de filas de datos (sin usar `insert_rows`/`delete_rows` — esta
    plantilla no tiene merges por fila, solo el título, así que no hace
    falta la técnica de unmerge/remerge de otros builders) y la rellena de
    nuevo con los `Documento` actuales, agrupados por `tipo` en su hoja
    correspondiente. Si aparece un documento de un tipo sin hoja propia
    todavía en la plantilla (Instructivo/Registro, sin ejemplos reales aún;
    y ahora también Alcance, agregado el mismo día — ver más abajo), se
    clona el formato de una hoja de tipo existente (`Protocolo`) antes de
    escribir, para no perder el estilo institucional. **Verificado end-to-end
    con un documento real de prueba tipo Alcance** (creado, se confirmó que
    `generar_listado_maestro_xlsx()` crea la hoja "Alcance" sola con los
    datos correctos, y se borró el documento de prueba — sin dejar rastro,
    el conteo total de documentos volvió a 60).
  - **`CONSECUTIVO`, `TIPO DE DOC.` y `CODIGO DE PROCESO` se derivan del
    propio `codigo`** (ej. `'PO-860-04'` → tipo `'PO'`, código de proceso
    `860`, consecutivo `'04'`) — no son campos nuevos, se parsean al vuelo
    partiendo por `-`. Verificado contra el archivo real: el campo
    CONSECUTIVO coincide exactamente con el último segmento del código en
    las 53 filas reales (incluyendo que el 860 no es constante — dos
    documentos reales usan "1200", también derivado correctamente).
  - **`PROCESO`/`SUB PROCESO` SÍ son campos nuevos** (`Documento.proceso`,
    `Documento.sub_proceso`, migración `0012_agregar_proceso_subproceso`):
    no son derivables de nada existente (verificado que un mismo tipo, ej.
    Política, aparece con `PROCESO` distinto según el documento puntual —
    no hay regla fija tipo→proceso). Se analizó enlazarlos al catálogo real
    `activos.Proceso` pero sus abreviaturas (`DAT`/`GHU`/`DTI`) no
    corresponden a ese catálogo (nombres completos como "Gestión Humana"),
    así que quedaron como texto libre opcional, editable desde
    `DocumentoFormModal`. **Migración de backfill
    `0013_backfill_proceso_subproceso.py`**: de las 53 filas del archivo
    real, 49 coinciden por `codigo` con documentos ya cargados en la BD (4
    códigos del archivo — `MP-860-02`, `PT-860-02`, `GA-860-06`,
    `ALC-860-01` — nunca se cargaron como `Documento` real) y se
    precargaron con sus valores reales; los 11 documentos más nuevos que la
    BD ya tiene y el archivo no alcanzó a incluir quedan con esos dos
    campos en blanco, para completarlos a mano cuando corresponda.
  - **Validación de duplicados al crear/editar un documento (pedido
    explícito del usuario: "que no deje agregar un documento si ya se
    encuentra creado")**: `DocumentoSerializer.validate_codigo` y
    `validate_titulo` (comparación `iexact`, excluyendo la propia instancia
    al editar) devuelven un mensaje en español claro en vez de depender del
    `UniqueValidator` automático de DRF (que solo cubría `codigo`, con un
    mensaje genérico) — `codigo` se declaró explícito en el serializer
    (`serializers.CharField(...)`) para que ModelSerializer no le agregue
    ese validador automático por duplicado. `DocumentoFormModal.tsx` ahora
    extrae el mensaje real del error (`extraerMensajeError`, mismo patrón ya
    usado en `SeguimientoFormModal.tsx` de Riesgos) en vez de un mensaje
    genérico siempre igual.
  - Frontend: botón **"Listado Maestro"** en `DocumentosPage.tsx` abre
    `ListadoMaestroModal.tsx` (nuevo) — pestañas por tipo (+ "Todos"), tabla
    de solo lectura (Consecutivo/Código/Nombre/Versión) con los documentos
    ya cargados en la página (sin fetch nuevo), y botón "Descargar Excel"
    que pega a `GET /documentos-listado-maestro/`
    (`ListadoMaestroDocumentosView`, nueva).
  - Probado end-to-end contra la API real (`APIRequestFactory` +
    `force_authenticate`): descarga del Excel (200, ~236 KB, 60 documentos
    repartidos correctamente en "Listado" + sus hojas de tipo), creación de
    documento con `codigo` duplicado → 400 con mensaje claro, con `titulo`
    duplicado → 400 con mensaje claro. Backend reiniciado (waitress no
    recarga solo) y confirmado arriba tras los cambios.

### Hallazgos de auditoría
- **Tarjetas KPI** (`HallazgosPage.tsx`) por columna **Estado**
  (`ABIERTA`/`EN_PROCESO`/`CERRADA`): "Total" + una por estado, clicables
  (toggle), mismos colores que la columna Estado y la gráfica del Dashboard.

### Interfaz general (Shell / layout)
- Header superior y menú lateral usan el **mismo color** (`BRAND.tealDark`) —
  tanto en `main.tsx` (token `Layout.headerBg`) como en el `style` inline del
  `Header` en `Shell.tsx` (que tiene prioridad sobre el token). Íconos/texto del
  header en blanco para contraste.
- El `Header` es **sticky** (`position: sticky; top: 0; zIndex: 10`), igual que
  el `Sider` — al hacer scroll en el contenido, tanto el menú lateral como la
  barra superior quedan siempre visibles.
- Patrón de **tarjetas KPI clicables** replicado en Activos, Riesgos, Hallazgos
  y Documentos: cada página define localmente `TarjetaKpi` + `fondoClaro()`
  (no está extraído a un componente compartido — se mantuvo duplicado a
  propósito, seguir el mismo patrón si se agrega a un módulo nuevo). Fondo de
  la tarjeta = color del estado/categoría al 14% de opacidad (22% si está
  seleccionada), barra lateral de 4px con el color sólido, número grande +
  etiqueta, clic hace toggle de un filtro sobre la tabla, con tag "Filtrando
  por: X" cerrable junto al buscador.

### Matriz de incidentes — Responsable/Registrado por ahora son Empleado (2026-11-17, a pedido del usuario)
- Antes, `Incidente.responsable` e `Incidente.registrado_por`
  (`backend/apps/incidentes/models.py`) eran FK a `Usuario` (cuenta con login) — el
  `<Select>` del formulario (`IncidenteFormModal.tsx`) solo dejaba elegir entre los
  ~11 usuarios con acceso al sistema, cuando el responsable real de un incidente casi
  siempre es un empleado cualquiera de la organización (364 en el directorio), tenga o
  no cuenta. Se cambiaron ambos campos a FK de **`accounts.Empleado`** — mismo
  criterio que ya usan Programa de Auditoría, Revisión por la Dirección, etc.
  (`fetchEmpleados()`, patrón `${nombre_completo} (${cargo})`).
- **Migración de datos real** (`incidentes/migrations/
  0002_responsable_empleado_en_vez_de_usuario.py`), no trivial porque ya había 21
  incidentes reales cargados: se agregaron 2 campos FK a Empleado en paralelo
  (nullable, columnas temporales), un `RunPython` tradujo cada
  `responsable`/`registrado_por` existente a su `Usuario.empleado` vinculado (los 3
  usuarios en uso ya tenían Empleado asociado; si alguno no lo tuviera, se crea uno a
  partir de sus propios datos para no perder el registro), se eliminaron los campos
  viejos (FK a Usuario) y se renombraron los nuevos a los nombres y `db_column`
  (`responsableId`/`registradoPorId`) originales. Verificado end-to-end contra el
  servidor real tras migrar: los 21 incidentes conservaron su responsable/registrado
  por correctos (`responsable_nombre`/`registrado_por_nombre` en la respuesta de la
  API), y `/empleados/` sigue devolviendo los 364 en una sola página
  (`PAGE_SIZE=500` > 364, no hace falta paginar el `<Select>`).
- La columna `Responsable`/`Registro por` de la tabla (`IncidentesPage.tsx`) no
  necesitó cambios: ya mostraba `responsable_nombre`/`registrado_por_nombre`
  (`SerializerMethodField`-like vía `source='responsable.nombre_completo'`), que
  sigue funcionando igual apuntando a Empleado en vez de Usuario.

### Riesgos — Botón "Descargar matriz (FO-440-14)" (2026-11-18, a pedido del usuario)
- El usuario aportó el formato institucional real en la raíz del repo
  (`MT-440-14-Matriz de Riesgos Por Activo V 1.0.xlsx`) y pidió poder descargar los
  riesgos del sistema ya volcados en ese formato exacto — mismo criterio que el
  Listado Maestro de Documentos y el Informe de Auditoría Interna: **se regenera en
  caliente en cada descarga a partir de la plantilla real**, nunca un archivo
  "congelado" aparte que se desactualice. La plantilla se copió a
  `backend/apps/riesgos/excel_templates/` (mismo patrón de carpeta que
  `auditorias`/`documentos`).
- Nuevo `backend/apps/riesgos/excel_builder_matriz.py` (`generar_matriz_riesgos_xlsx()`)
  y acción `GET /riesgos/matriz-xlsx/` (`RiesgoViewSet.matriz_xlsx`, hereda los mismos
  permisos del viewset). Frontend: `descargarMatrizRiesgos()` en
  `features/riesgos/api.ts` + botón en el header de `RiesgosPage.tsx` (junto a "Ver
  mapa de calor"), con el mismo patrón `useMutation` + `descargarArchivo()` que ya usa
  el Listado Maestro de Documentos.
- **Una fila por `Riesgo`** (hoja "Evaluacion - Tratamiento" de la plantilla), no por
  Activo ni por Tratamiento: un riesgo puede afectar varios activos a la vez (9 de los
  25 riesgos reales lo hacen) — se listan todos en la celda B:C combinada, uno por
  línea (mismo criterio que la columna "Activos" en tags de `RiesgosPage.tsx`). Hoy
  cada riesgo tiene siempre exactamente 1 `TratamientoRiesgo`, pero el generador no
  asume esa relación 1:1: toma el **más reciente** (mayor `id`) si hubiera varios —
  mismo criterio de "último tratamiento" que `ultimoTratamientoDe()` en
  `RiesgosPage.tsx` (se corrigió de "el primero" a "el último" al agregar los
  filtros de abajo, justamente para que el estado exportado coincida siempre con
  el que se ve en pantalla) — y deja en blanco las columnas de tratamiento si no
  hay ninguno.
- La plantilla trae pre-armadas y pre-formateadas (fuente, bordes, celda B:C
  combinada) exactamente 25 filas de datos (6 a 30) — **coincide con el total actual
  de riesgos**, pero no por eso se asumió fijo: si en el futuro hay más de 25, el
  generador clona el estilo + la combinación B:C de la fila 30 para cada fila
  adicional (mismo patrón que `_copiar_estilo_fila` en
  `excel_builder_informe.py`, pero sin desarmar/rearmar merges existentes porque aquí
  cada fila es independiente, no un bloque multi-fila).
- Mapeo de columnas verificado contra la plantilla real (fila 5 = encabezados):
  B:C=Activo(s), D=Amenaza, E=Impacto, F=Probabilidad, G=Riesgo Inherente,
  H=Nivel de Riesgo (`riesgo.nivel_de_riesgo.value`, en mayúsculas sin tilde —
  coincide con el formato condicional ya armado en la plantilla para colorear
  BAJO/MEDIO/ALTO/CRITICO), I=Opción de Tratamiento, J=Justificación (
  `riesgo.descripcion`), K=Controles Anexo A (códigos separados por coma),
  L=Acción de Mitigación, M=Recursos Necesarios, N=Propietario(s) del Riesgo,
  O=Plazo (`fecha_limite`, con `number_format='DD/MM/YYYY'` — una celda de fecha
  nueva necesita su propio formato, si no Excel la muestra como número de serie),
  P/Q=Impacto/Prob. residual, R=Riesgo Residual, S=Nivel de Riesgo residual,
  T=Evidencias Esperadas, U=Fecha de Seguimiento (`fecha_cierre` — su propio
  `verbose_name` en el modelo ya es literalmente "Fecha de Seguimiento", no
  `fecha_proximo_seguimiento`). Probado contra los 25 riesgos reales: valores,
  fusiones de celdas (28 originales, intactas) y las 2 imágenes del encabezado
  (logo institucional) se conservan correctos tras generar y volver a abrir el
  archivo.
- **Filtros de descarga por nivel de riesgo/estado de tratamiento (2026-11-18,
  mismo día, a pedido del usuario)**: el botón ahora abre
  `DescargarMatrizRiesgosModal.tsx` (2 `<Select mode="multiple">` — Nivel de riesgo,
  Estado del tratamiento; vacío = sin filtrar ese criterio) en vez de descargar
  directo. `descargarMatrizRiesgos({ niveles, estados })` en `api.ts` arma los query
  params (`?nivel=ALTO&nivel=CRITICO&estado=VENCIDO`, repetidos, no CSV) sobre la
  misma ruta `/riesgos/matriz-xlsx/`.
  - Primer intento incluía un tercer filtro por **Proceso** (vía
    `Activo.direccion.proceso`, con `.filter(activos__direccion__proceso_id__in=...)`
    como único filtro de base de datos real — nivel y estado son properties
    calculadas en Python, no campos, así que se filtran con una list-comprehension
    después de traer el queryset) — **se quitó a pedido explícito del usuario el
    mismo día**, justo después de implementarlo. Si se vuelve a pedir, el commit
    anterior a esta nota tiene la implementación completa ya probada.
  - Backend: `matriz_xlsx` lee `request.query_params.getlist('nivel'/'estado')` y
    se los pasa a `generar_matriz_riesgos_xlsx(niveles=, estados=)`.
  - El filtro de estado usa `_estado_tratamiento(riesgo)` (nueva función, antes no
    existía): último tratamiento del riesgo, o `'SIN_TRATAMIENTO'` si no tiene
    ninguno — **tuvo que existir también `'SIN_TRATAMIENTO'`** como opción
    seleccionable en el modal aunque hoy los 25 riesgos reales siempre tengan
    tratamiento (0 en ese estado), para cubrir el caso futuro.
  - Verificado end-to-end contra los 25 riesgos reales vía `curl` con JWT real:
    sin filtros → 25 filas; `nivel=ALTO&nivel=CRITICO` → 15; `estado=PENDIENTE` → 0
    filas (confirmado aparte que ningún riesgo real está hoy en Pendiente — 16
    Completado + 9 Vencido = 25 — para descartar que fuera un bug del filtro y no
    un resultado real).

### Controles (SOA) — Botón "Descargar SOA (FO-860-08)" (2026-11-20, a pedido del usuario)
- Mismo patrón exacto que la Matriz de Riesgos: el usuario aportó el formato real en
  la raíz del repo (`MT-860-08-Matriz Declaracion de Aplicabilidad NTC ISO IEC 27001
  V 2.0.xlsx`), copiado a `backend/apps/controles/excel_templates/`. Nuevo
  `backend/apps/controles/excel_builder_soa.py` (`generar_soa_xlsx()`) y acción
  `GET /soa/soa-xlsx/` (`AplicabilidadControlViewSet.soa_xlsx`, hereda los permisos
  del viewset). Frontend: `descargarSoa()` en `features/controles/api.ts` + botón en
  el header de `ControlesPage.tsx` (`extra` del `Card`), con el mismo patrón
  `useMutation` + `descargarArchivo()`. A diferencia de Riesgos, el usuario no pidió
  filtros acá — siempre exporta el universo completo (los 93 controles).
- **Sin clonado de filas, a diferencia de los otros builders**: `Control` es un
  catálogo fijo (93 controles Anexo A, sembrado por migración, de solo lectura en
  operación — no se agregan ni eliminan controles en uso normal), y la hoja
  `'ISO IEC 27001'` de la plantilla ya trae exactamente esas 93 filas pre-armadas
  (merge `C:D` por fila incluido), agrupadas en 4 bloques con su propia fila de
  encabezado de categoría, hoy vacía en la plantilla real:
  - ORGANIZACIONAL: fila de encabezado 7, datos 8–44 (37 filas, códigos 5.1–5.37)
  - PERSONAS: encabezado 45, datos 46–53 (8 filas, 6.1–6.8)
  - FISICO: encabezado 54, datos 55–68 (14 filas, 7.1–7.14)
  - TECNOLOGICO: encabezado 69, datos 70–103 (34 filas, 8.1–8.34)

  El generador escribe el texto de cada encabezado de categoría (mismos 4 textos que
  `ENCABEZADO_CATEGORIA` en `ControlesPage.tsx`, ej. "5. CONTROLES
  ORGANIZACIONALES") y ordena los controles de cada bloque por código **numérico**
  (mayor.menor), no alfabético — `Control.Meta.ordering = ['codigo']` es alfabético
  de string (ordenaría "5.10" antes que "5.2"), mismo motivo por el que
  `ControlesPage.tsx` ya tiene su propio `compararPorCodigo`/`partesCodigo`; el
  builder replica ese mismo criterio en vez de confiar en el ordering del modelo.
- Mapeo de columnas verificado contra la plantilla real (fila 6 = encabezados):
  B=No. (código), C:D=Nombre del control (`control.nombre`), E=Descripción
  (`control.descripcion`, del catálogo, no de `AplicabilidadControl` — esa tabla no
  tiene campo de descripción propio), F=Aplica el Control SI/NO (`'Sí'`/`'No'`,
  texto plano), G=Estado (nombre legible del choice, ej. "Implementado"),
  H=Justificación del Control, I=Referencia / Nombre Documento, J=Observaciones.
  La plantilla trae validaciones de lista desplegable (dropdown) en extensión x14 que
  openpyxl no soporta y descarta al guardar (warning "Data Validation extension is
  not supported and will be removed") — no es un bug nuevo, ya era así en los otros
  3 builders del proyecto; el archivo generado queda con los valores correctos en
  texto plano, solo pierde el combo visual de Excel.
- Probado contra los 93 `AplicabilidadControl` reales vía `curl` con JWT real
  (`GET /api/v1/soa/soa-xlsx/`, HTTP 200): los 4 encabezados de categoría se
  escribieron, las filas 8/46/55/70 (primera de cada bloque) y 44/53/68/103 (última
  de cada bloque) tienen los valores correctos, se conservan los 104 merges
  originales de la hoja y las 2 imágenes del logo institucional tras generar y
  volver a abrir el archivo.

### Unificación Usuario → Empleado en todos los campos de asignación de persona (2026-12-01, a pedido del usuario)
- Pedido original: en Documentos, "Propietario" y "Aprobado por" debían permitir
  elegir uno o más, y además elegir Empleados (el directorio de personas de la
  organización — modelo `accounts.Empleado`, con o sin cuenta de acceso al sistema),
  no solo `Usuario`. El usuario generalizó el pedido a "donde se asignen usuarios,
  también deben permitir asignar empleados" en toda la app. Tras investigar, se
  confirmó que esto ya era un patrón establecido (incidentes, auditorías, revisión
  por la dirección ya habían migrado sus campos de persona de Usuario a Empleado) —
  se decidió, con el usuario, aplicar ese mismo reemplazo (no un selector combinado
  Usuario+Empleado, que no existe en el proyecto) a TODOS los campos pendientes en
  una sola tanda.
- **Campos migrados** (Usuario → Empleado, 10 campos en 5 apps):
  - `riesgos.Riesgo.propietarios_riesgo` y `riesgos.TratamientoRiesgo.responsables`
    (M2M, misma cardinalidad, mismo nombre de campo — solo cambia el destino).
  - `auditorias.SeguimientoHallazgo.responsables` (M2M, ídem).
  - `revisiones.RevisionOrganizacionales/Fisicos/Tecnologicos.revisor` (heredado de
    `RevisionAnexoABase`) y `.responsable` (6 campos FK), más
    `revisiones.RevisionPersonas.revisor/responsable_talento_humano/responsable_tecnologia`
    (3 campos FK) — mismo nombre, FK sigue siendo FK (single).
  - `documentos.Documento.propietario` → **`propietarios`** y `aprobado_por` →
    **`aprobadores`**: estos 2 sí cambiaron de cardinalidad, de FK a M2M (único
    pedido explícito de multi-selección), con validación `validate_propietarios`
    en el serializer (al menos 1, igual criterio que `validate_activos` en
    `RiesgoSerializer`).
- **Excluidos deliberadamente** (campos que se autocompletan con `request.user`,
  nunca los elige nadie manualmente — no son "asignación de persona"):
  `documentos.VersionDocumento.creado_por` (fijado en
  `HistorialVersionesModal.tsx` a `user?.id`) y
  `activos.RevisionSemestralActivos.realizada_por` (fijado en
  `RevisionSemestralActivosViewSet.perform_create` a `self.request.user`).
- **Patrón de migración de datos** (Django): como el campo mantiene el mismo
  nombre pero cambia de modelo destino, no alcanza un simple `AlterField` (dejaría
  el id viejo — de `Usuario` — apuntando a la tabla equivocada). Se usó el mismo
  criterio que
  `incidentes/migrations/0002_responsable_empleado_en_vez_de_usuario.py`: agregar
  un campo temporal apuntando a `Empleado`, un `RunPython` que resuelve
  `usuario.empleado_id` por cada fila (toda la base ya tiene esa relación poblada
  por `accounts/migrations/0008_seed_empleados_desde_usuarios.py`), quitar el
  campo viejo y renombrar el temporal al nombre final. Para los 3 M2M
  (`propietarios_riesgo`, `responsables` x2) hubo que además darle al campo
  temporal su `db_table` **definitivo** desde el alta (ej.
  `riesgoPropietariosEmpleado`, con sufijo `Empleado` para no chocar con el
  nombre de tabla que todavía usaba el campo viejo apuntando a Usuario) — intentar
  renombrar una tabla M2M después con `AlterField` no es seguro en todos los
  backends, así que se evitó por completo esa ruta.
- Se hizo un `BACKUP DATABASE` manual (`pre_usuario_a_empleado_2026-12-01.bak`,
  dentro del volumen del contenedor `sgsi-sqlserver`) antes de aplicar, por
  tratarse de una migración de datos irreversible sobre relaciones reales.
- Verificado con datos reales tras migrar (vía `shell` y `curl` con JWT): los 68
  documentos conservan su propietario original traducido a Empleado: Riesgo
  R-001 con sus 5 propietarios, etc. — ningún dato se perdió. Se probó además un
  `PATCH` multipart con varios `propietarios`/`aprobadores` (ids de Empleado) para
  confirmar que DRF interpreta claves repetidas (`propietarios=1&propietarios=19`)
  como lista, igual mecanismo que los filtros `?nivel=ALTO&nivel=CRITICO` de la
  descarga de riesgos — y que omitir la clave del todo (no mandar un string vacío)
  es lo que limpia la relación a vacío en un `PUT`.
- Frontend: `construirFormData` (`documentos/api.ts`) ahora soporta valores array
  (M2M) agregando una entrada por elemento con la misma clave; antes hacía
  `String(valor)` sobre el array entero, lo que mandaba `"1,2"` como un solo valor
  en vez de una lista. Todos los `<Select>` que antes usaban `fetchUsuarios` ahora
  usan `fetchEmpleados` (con la opción `label: cargo ? "nombre (cargo)" :
  "nombre"`, mismo patrón que `IncidenteFormModal.tsx`): `RiesgoFormModal.tsx`,
  `TratamientoFormModal.tsx`, `SeguimientoFormModal.tsx` (auditorías),
  `RevisionAnexoAFormModal.tsx`, `RevisionPersonasFormModal.tsx` y
  `DocumentoFormModal.tsx` (estos 2 últimos ahora en `mode="multiple"`). Los
  serializers de riesgos/auditorías/revisiones no necesitaron cambios (ya usaban
  `source='<campo>.nombre_completo'`, campo que también existe en `Empleado`).

## 6. Bug corregido (para no reintroducirlo)

En `frontend/src/shared/api/client.ts` había un interceptor de Axios que, ante
**cualquier** 401 (incluido el del propio login con credenciales incorrectas),
intentaba refrescar el token y —al fallar— hacía `window.location.href =
'/login'`, recargando la página y borrando el mensaje de error. Se corrigió
excluyendo `/auth/token/`, `/auth/token/verificar-otp/` y
`/auth/token/refresh/` de esa lógica. Revisar que esta exclusión siga vigente
si se tocan las rutas de autenticación.

En `backend/apps/auditorias/models.py`, `Hallazgo.estado` calculaba el estado
mirando **solo el seguimiento más reciente** (`order_by('-id').first()`): si
ese último seguimiento ya tenía una verificación de eficacia distinta de "No
Implementado", el hallazgo se marcaba "Cerrada" aunque seguimientos anteriores
(creados antes, con otro id) siguieran sin gestionar. Reportado por el usuario
con un caso real (H-011, 3 seguimientos: uno "No Implementado" y dos "Eficaz",
aparecía Cerrada). Se corrigió para que mire **todos** los seguimientos:
"Cerrada" solo si ninguno queda en "No Implementado". Verificado con los datos
reales: H-011 pasó de "Cerrada" a "En proceso"; los hallazgos con todos sus
seguimientos ya gestionados (H-007, H-008, H-009, H-012, H-015) siguen en
"Cerrada" sin cambios.

En `frontend/src/features/indicadores/formula.ts`, `calcularResultadoRatio`
devolvía `null` (sin calcular, "—" en la tabla) apenas el denominador fuera 0,
sin importar el numerador. Caso real reportado por el usuario: indicador B1
("incidentes cerrados dentro del SLA / total de incidentes") con 0 incidentes
en el semestre (0/0) — lógicamente debería ser 100% de cumplimiento (no hubo
ningún incidente que incumpliera el SLA), pero quedaba en blanco. Se corrigió
para que 0/0 se calcule como 100 (ningún caso, ninguna oportunidad de
incumplir); un numerador distinto de 0 con denominador 0 sigue sin calcularse
(dato inconsistente). El único registro ya guardado que tenía este caso
(indicador B1, periodo 2026-S1) se corrigió a mano por `shell` para que
quedara consistente sin que alguien tuviera que reabrirlo y reguardarlo.

## 7. Pendientes / cosas sin resolver

- Backups automáticos: scripts hechos y probados end-to-end (ver sección 5),
  **falta solo que el usuario registre la Tarea Programada de Windows en una
  PowerShell como Administrador** (`registrar_tarea_backup.ps1` — Claude no
  tiene privilegios de admin en esta sesión para hacerlo).
- Un registro de Activo se perdió en la migración temprana (código `890601`,
  "ANAS WAYUU EPSI") y nunca se recuperó — reingresar manualmente si hace falta.
- Posible error de tipeo sin confirmar: código de dirección "DAU" con
  descripción "Dierección de auditoria".
- Sin confirmar: interpretación de "LaaS" como "IaaS" en una fila de
  servidores GCP del import de Activos.
- El dashboard tiene ya varias gráficas por módulo (Activos, Riesgos,
  Hallazgos, Objetivos, Indicadores) — no revisado a fondo si falta alguna
  combinación pedida por el usuario.

## 8. Dónde están las credenciales

Todo vive en `backend/.env` (gitignored). Incluye: `DB_ENGINE`, credenciales de
SQL Server, `DJANGO_SECRET_KEY`, credenciales SMTP (Gmail) para OTP por correo.

**Usuario administrador actual:** `oficialseguridad@epsianaswayuu.com`
(superusuario, con 2FA por aplicación ya activado).

## 9. Auditoría de seguridad de dependencias (2026-10-26, a pedido del usuario)

**Motivo**: el usuario preguntó por las vulnerabilidades críticas de PHP
(CVE-2026-109618 / CVE-2026-109619, apodadas "PHP2Shell" — RCE no autenticado,
CVSS 9.2, parchadas por el proyecto PHP el 21-oct-2026) y pidió revisar y
actualizar **todas** las tecnologías del proyecto con el mismo criterio,
citando el reporte de OpenAI sobre ciberdefensa colectiva (descubrimiento de
vulnerabilidades por IA) como contexto de por qué esto importa ahora.

- **PHP no aplica a este proyecto**: se confirmó que el stack es 100%
  Django/Python + React/Vite — no hay ningún runtime ni código PHP. La única
  mención de "php" en todo el repo es un comentario en
  `backend/apps/core/validators.py` sobre bloquear `.php` como extensión de
  archivo subido (un control de seguridad ya existente, no código propio).
- **Backend (Python) — auditado con `pip-audit` contra `requirements.txt`**,
  encontró 2 paquetes con vulnerabilidades reales:
  - `Django==6.1` → `PYSEC-2026-3717` (ver advisory oficial del proyecto
    Django, serie de CVEs de agosto 2026 sobre escritura de archivos del lado
    del servidor y DoS). Actualizado a `6.1.2` (más nuevo que el fix mínimo
    `6.1.1` que exigía `pip-audit`, ya disponible en PyPI).
  - `djangorestframework==3.18.0` → `CVE-2026-73228` (bypass de
    `DATA_UPLOAD_MAX_MEMORY_SIZE` al parsear `request.data`, permite agotar
    memoria con uploads grandes sin pasar por el límite de Django),
    `CVE-2026-73229` (fuga de datos vía `AdminRenderer` sin validar permisos)
    y `WS-2026-0111`/GHSA-3547-9m27-7rxg (DoS por charset de descompresión
    manipulable en `JSONParser`). Actualizado a `3.18.3`.
  - De paso, bumps menores sin CVE pendiente pero desactualizados:
    `django-filter` 26.1→26.2, `PyMySQL` 1.2.0→1.2.3, `pyodbc` 5.2.0→5.3.0.
  - Librerías transitivas sensibles (no pineadas en `requirements.txt`,
    resueltas automáticamente) también actualizadas a su última versión:
    `cryptography` 50.0.1→50.0.2, `PyJWT` 2.13.0→2.15.1 (usada por
    `djangorestframework_simplejwt` para los tokens de sesión — alta
    relevancia de seguridad), `pillow` 12.3.0→13.0.0 (salto mayor, pero
    verificado que **nada del código propio ni de `python-docx`/`openpyxl`
    la usa directamente** — solo la requieren `reportlab`/`svglib`, dos
    paquetes que a su vez **no los requiere ningún otro paquete instalado**
    ni se importan en el código propio: parecen residuo de un intento
    anterior, p.ej. de firma/generación de PDF, nunca limpiado del venv — no
    se tocaron por no ser parte del pedido, pero es candidato a
    `pip uninstall` si se confirma que no se usan).
  - `mssql-django` quedó **sin tocar en `1.8.0`** a propósito: hay una
    versión `2.0.0` disponible pero es un salto de versión mayor en el
    driver de base de datos (el componente más crítico para no romper) y
    `pip-audit` no reporta ningún CVE pendiente en `1.8.0` — se deja como
    recomendación para evaluar con más tiempo/pruebas, no como fix urgente.
  - Verificado con `manage.py check` (sin errores) y reinicio real del
    backend (arrancó limpio, `HTTP 200` en `/admin/login/`) tras instalar
    todo.
- **Frontend (npm) — auditado con `npm audit`**, encontró 4 vulnerabilidades
  altas:
  - `axios` 1.19.0→1.20.0 (varias: prototype pollution, ReDoS, bypass de
    `maxRedirects:0` → SSRF por redirección, bypass de proxy/DNS en el
    adaptador HTTP/2 — relevante porque `axios` es el cliente HTTP real
    contra el backend, `frontend/src/shared/api/client.ts`).
  - `vite` 8.2.1→8.3.5 (vulnerabilidades en `launch-editor` del servidor de
    desarrollo — Windows, inyección de argumentos — y en middleware de Vite
    que podía servir archivos fuera de `server.fs.allow`; solo afectan al
    servidor de desarrollo local, no al build de producción, pero igual se
    corrigieron).
  - `source-map-js` y `follow-redirects` (transitivas de `postcss`/`axios`)
    se resolvieron solas al actualizar lo anterior.
  - `npm audit fix` (sin `--force`, sin cambios de versión mayor) dejó
    **0 vulnerabilidades**. Reinstalado, `tsc --noEmit` y `oxlint` limpios
    (mismos warnings preexistentes de siempre, ninguno nuevo), Vite
    reiniciado y respondiendo.
- **Base de datos (SQL Server en Docker)**: el contenedor corriendo estaba en
  **CU26 (KB5093420, build de julio 2026)**; ya existía **CU27**
  (KB5126934, 13-oct-2026) que corrige 21 CVE (máximo CVSS 8.8). La imagen
  en `docker-compose.yml` ya usa el tag `2022-latest` (correcto para
  mantenerse al día), pero el contenedor local llevaba meses sin
  recrearse. Se hizo `docker pull` + `docker compose up -d --force-recreate
  sqlserver` — confirmado con `SELECT @@VERSION` que quedó en
  **RTM-CU27-GDR (KB5126934), build 16.0.4305.5**. Los datos no se perdieron
  (viven en el volumen nombrado `sqlserver_data`, no en el contenedor) —
  verificado contando filas de la tabla `documento` antes/después (67, sin
  cambios). Backend reiniciado contra la base ya actualizada, `HTTP 200`.
- **Dependencias NO afectadas** (confirmado, sin acción): `django-cors-headers`,
  `django-environ`, `djangorestframework_simplejwt`, `drf-nested-routers`,
  `drf-spectacular`, `pyotp`, `waitress`, `whitenoise`, `python-docx`,
  `openpyxl`, `antd`, `react`/`react-dom`, `react-router-dom`,
  `@tanstack/react-query`, `echarts`, `xlsx`/SheetJS, `mammoth`, `pptxviewjs`
  — ninguna reportó CVE pendiente en la auditoría.
- **Limpieza de paquetes huérfanos (mismo día, a pedido del usuario)**: se
  confirmó que `pyHanko`, `svglib` y `reportlab` no los usa ni importa
  ningún código propio ni ningún otro paquete instalado (`pip show` con
  `Required-by` vacío) — residuo de algún intento anterior de firma/
  generación de PDF nunca limpiado del venv. Se desinstalaron los tres, y
  luego, **en cascada**, todas sus propias dependencias que también
  quedaron sin ningún paquete que las requiriera:
  `pyhanko-certvalidator`, `oscrypto`, `asn1crypto`, `aiohttp`, `tzlocal`,
  `cssselect2`, `tinycss2`, y a su vez (dependencias de `aiohttp`) `yarl`,
  `aiosignal`, `aiohappyeyeballs`, `multidict`, `frozenlist`, `propcache`.
  Se verificó en cada paso con `pip show <paquete> | grep Required-by` antes
  de desinstalar, para no tocar nada que SÍ siguiera en uso (p.ej. `lxml`
  se dejó porque lo requiere `python-docx`, y `charset-normalizer` porque lo
  requiere `requests`). **`pillow` quedó igual de huérfano** que los
  anteriores (ya no lo requiere nada tras esta limpieza) pero se dejó sin
  tocar a propósito — no fue parte del pedido explícito y es una librería
  de uso general de bajo riesgo (ya en su última versión, sin CVE
  pendiente). Verificado con `pip check` ("No broken requirements found"),
  `manage.py check` y reinicio real del backend — todo sin errores.
  `mssql-django` 2.0.0 (salto de versión mayor) sigue como recomendación
  sin aplicar, pendiente de evaluación con más tiempo/pruebas.

## 10. Objetivos: seguimiento por periodo en vez de un único plazo/soporte (2026-12-11, a pedido del usuario)

**Motivo**: el usuario notó que, en "Actividades del objetivo", una actividad con
periodicidad Semestral/Trimestral/Mensual solo tenía **un** campo `plazo` y un estado
calculado como "Completada" apenas se subiera *cualquier* soporte — sin forma de
diferenciar el seguimiento del primer semestre del segundo (o de cada mes/trimestre).
Subir un soporte una vez marcaba la actividad como completada para siempre, sin
exigir evidencia de las demás ocurrencias del año.

- **Decisión de diseño**: replicar el patrón ya usado por
  `indicadores.Indicador` / `indicadores.SeguimientoIndicador` (ver sección 5), en
  vez de inventar uno nuevo. `ActividadObjetivo` pasa a ser la "plantilla" (qué hay
  que hacer y cada cuánto, vía `periodo`); el seguimiento real — con su propio
  `plazo`, `notas` y soportes — se registra aparte, una vez por cada ocurrencia, en
  el nuevo modelo `objetivos.SeguimientoActividadObjetivo`. El campo `periodo` del
  seguimiento sigue el mismo formato que `Indicador` (`'2026-S1'`, `'2026-T3'`,
  `'2026-04'`, `'2026'`), calculado/parseado con las mismas funciones que
  `frontend/src/features/indicadores/periodos.ts`, copiadas a
  `frontend/src/features/objetivos/periodos.ts` (ahí `periodo === ''` se trata
  igual que `'ANUAL'`: una sola ocurrencia al año, sin sub-periodo).
- **`ActividadObjetivo.plazo` se eliminó** (ya no tiene sentido una única fecha
  para una actividad recurrente). `ActividadObjetivo.estado_ejecucion` ahora es
  una propiedad agregada sobre todos sus `seguimientos`: `Vencida` si alguna
  ocurrencia quedó sin soporte después de su plazo; si no, `Pendiente` si queda
  alguna ocurrencia sin completar; `Completada` solo si **todas** las ocurrencias
  registradas ya tienen soporte; `Pendiente` si todavía no se ha registrado ningún
  seguimiento.
- **`ArchivoAdjuntoActividad`** ahora cuelga de `SeguimientoActividadObjetivo`
  (campo `seguimiento`, antes `actividad` apuntaba directo a `ActividadObjetivo`).
- **Migración de datos** (`backend/apps/objetivos/migrations/
  0008_seguimiento_actividad_objetivo.py`, escrita a mano con el mismo patrón que
  las migraciones Usuario→Empleado de la sección anterior — Django por su cuenta
  generaba un `RemoveField`/`AddField` directo que habría perdido el `plazo` y
  desvinculado los soportes existentes): por cada `ActividadObjetivo` existente se
  crea un primer `SeguimientoActividadObjetivo`, calculando su `periodo` a partir
  del año/mes del `plazo` que tenía (o de su fecha de creación si no tenía plazo),
  y se reasignan sus soportes a ese seguimiento. Verificado antes/después con un
  backup real (`BACKUP DATABASE` en el contenedor Docker) y una consulta de
  conteo: 24 actividades → 24 seguimientos creados (1 por actividad, como primera
  ocurrencia), 17 archivos reasignados correctamente, cero pérdida de datos.
- **Backend**: nuevo `SeguimientoActividadObjetivoViewSet` en
  `apps/objetivos/views.py`, registrado en `apps/objetivos/urls.py` como
  `/seguimientos-actividad-objetivo/` (filtra por `actividad`).
  `ActividadObjetivoSerializer` agrega `seguimientos_count`; ya no expone
  `plazo` ni `archivos_adjuntos` (eso vive en `SeguimientoActividadObjetivoSerializer`).
  Probado con `curl` + JWT: crear un segundo seguimiento (`2026-S2`) para una
  actividad Semestral que ya tenía su `2026-S1` completado hace que
  `estado_ejecucion` pase de `Completada` a `Pendiente` (correcto: falta evidencia
  del segundo semestre) y `seguimientos_count` pase de 1 a 2; al eliminar ese
  seguimiento de prueba, vuelve a `Completada`.
- **Frontend**: `ActividadFormModal.tsx` quedó solo con los campos de la
  plantilla (actividad, responsables, recursos, periodo) — ya no pide plazo ni
  soportes. Nuevos componentes `SeguimientoActividadFormModal.tsx` (formulario de
  una ocurrencia: año + sub-periodo según la periodicidad, plazo, notas, soportes
  — igual que `indicadores/components/SeguimientoFormModal.tsx` pero con subida
  múltiple de archivos como ya tenía Objetivos) y
  `GestionarSeguimientosActividadModal.tsx` (tabla de ocurrencias de una
  actividad, con botón "Agregar seguimiento" — igual que
  `indicadores/components/GestionarSeguimientoModal.tsx`).
  `GestionarActividadesModal.tsx` quitó las columnas "Plazo" y "Soportes" y
  agregó la columna "Seguimiento" con un botón "Gestionar (n)" que abre el modal
  de ocurrencias. `npx tsc --noEmit` limpio.
- **Pendiente para el usuario** (no es código, es administración): los roles/
  grupos de Django que no sean superusuario necesitan que se les asignen a mano,
  desde `/admin/auth/group/`, los permisos nuevos de
  `objetivos.seguimientoactividadobjetivo` (add/change/delete/view) — el patrón ya
  establecido en este proyecto es que los permisos de un modelo nuevo no se
  asignan solos a los grupos existentes, hay que agregarlos ahí igual que se hizo
  cuando se creó `SeguimientoIndicador`.

## 11. Visibilidad de seguimientos pendientes (badge + panel en Dashboard) (2026-12-14, a pedido del usuario)

**Motivo**: el usuario reportó que, con muchos módulos usando seguimiento por
periodicidad (Indicadores, Objetivos), no había forma de notar a simple vista que
un periodo ya exigible (ej. el segundo semestre, una vez pasado el mes de gracia)
seguía sin su seguimiento registrado — había que entrar módulo por módulo a
revisarlo. Pidió opciones; eligió implementar dos a la vez: **badge con contador en
el menú lateral** y **panel centralizado de pendientes en el Dashboard** (no eligió
una tercera opción presentada, igualar la columna "Al día/Pendiente" de Objetivos a
la de Indicadores como pantalla aparte, aunque esa lógica era, de todas formas, un
prerrequisito técnico de las dos que sí eligió).

- **`backend/apps/core/periodicidad.py`** (nuevo): se extrajo la lógica de cálculo
  de periodo — antes vivía solo dentro de `Indicador` — a dos funciones
  reutilizables: `formatear_periodo(frecuencia, anio, mes)` y
  `calcular_periodo_actual(frecuencia)`. `calcular_periodo_actual` devuelve el
  **último periodo cuyo mes de gracia ya pasó completo** (no el periodo "abierto"
  actual): ej. en Semestral, a 2026-12-14 devuelve `'2026-S1'`, no `'2026-S2'`
  (el S2 todavía no cierra hasta el 31 de diciembre). `Indicador.periodo_actual`
  ahora solo llama a esta función (antes tenía su propia copia de
  `_DURACION_MESES`/`_formatear_periodo`); se agregaron las mismas propiedades
  (`periodo_actual`, `seguimiento_periodo_actual`, `seguimiento_al_dia`) a
  `ActividadObjetivo`, que antes no las tenía (quedó pendiente de la sección 10).
  Frecuencia vacía (`ActividadObjetivo.periodo == ''`) se trata como Anual, igual
  que ya hacía `frontend/src/features/objetivos/periodos.ts`.
- **Serializers**: `IndicadorSerializer` y `ActividadObjetivoSerializer` exponen
  ahora `periodo_actual` (y este último también `seguimiento_al_dia`). Verificado
  con `curl` + JWT tras reiniciar el backend: por ejemplo A2 devuelve
  `"periodo_actual": "2026-S1", "seguimiento_al_dia": false` (le falta
  efectivamente el seguimiento de ese semestre).
- **`frontend/src/features/dashboard/pendientes.ts`** (nuevo): hook
  `usePendientesSeguimiento()` que junta, en una sola lista `ItemPendiente[]`, los
  indicadores y actividades de objetivos con `seguimiento_al_dia === false`
  (filtrando primero por los permisos `indicadores.view_indicador` /
  `objetivos.view_actividadobjetivo`, vía `useAuth().hasPerm`). Usa
  `fetchIndicadores()` y la nueva `fetchTodasLasActividades()` (sin filtrar por
  `objetivo`, aprovechando que `PAGE_SIZE=500` en DRF trae todo en una sola página
  al volumen de datos actual — no hizo falta un endpoint de agregación nuevo).
- **Badge en el menú lateral** (`frontend/src/shared/layout/Shell.tsx`): los items
  "Indicadores" y "Objetivos" del menú muestran un `Badge` de Ant Design con la
  cantidad de pendientes de cada módulo, reutilizando el mismo hook. Se quitó el
  `useMemo` que envolvía la construcción de `items` (generaba warnings de
  `oxlint`/`react-hooks(exhaustive-deps)` porque el objeto de conteos es nuevo en
  cada render) — el cálculo es barato y el menú rerenderiza poco, así que ahora se
  construye de forma directa en cada render.
- **Panel en el Dashboard**
  (`frontend/src/features/dashboard/components/PanelSeguimientosPendientes.tsx`,
  insertado en `DashboardPage.tsx` justo debajo de la tarjeta de bienvenida): tabla
  con todos los pendientes de todos los módulos (módulo, código, nombre, periodo
  que falta, link directo al módulo); muestra un `Empty` cuando no hay pendientes.
- **No requirió cambios de permisos**: es una vista de solo lectura que reutiliza
  los permisos `view_indicador`/`view_actividadobjetivo` que ya existían.
- Verificado: `npx tsc --noEmit -p .` y `npx oxlint` limpios en todos los archivos
  tocados; backend reiniciado y probado con `curl` + JWT.
- **Acordeón en vez de tarjeta siempre visible** (mismo día, a pedido del usuario):
  el panel ocupaba mucho espacio sobre las gráficas del Dashboard. Se cambió la
  `Card` por un `Collapse` de Ant Design (cerrado por defecto), con un `Badge` en
  el título mostrando la cantidad total de pendientes.
- **Backlog de periodos atrasados** (2026-12-14, a pedido del usuario, tras
  preguntar "¿así quedó el ejercicio?" con un caso concreto: frecuencia semestral,
  si no se ha hecho nada desde 2025, en enero de 2027 debería avisar de los
  semestres atrasados, no solo del más reciente). Se confirmó que efectivamente
  **no** quedaba así: `seguimiento_al_dia`/`periodo_actual` solo miran el único
  periodo más reciente exigido (con su mes de gracia, que se mantiene sin
  cambios — decisión del usuario), sin acumular atrasados de periodos anteriores
  sin medir. El usuario eligió, entre las opciones presentadas, **no enumerar
  cada periodo atrasado uno por uno**, sino agregar solo un contador junto al
  periodo pendiente más reciente.
  - `backend/apps/core/periodicidad.py`: nueva función
    `calcular_periodos_exigidos(frecuencia, fecha_inicio)` — genera la lista
    completa de periodos exigidos desde `fecha_inicio` (la fecha de creación del
    indicador/actividad) hasta el `periodo_actual` (inclusive), usando el mismo
    criterio de mes de gracia que `calcular_periodo_actual`.
  - `Indicador`/`ActividadObjetivo` ganan las propiedades `periodos_pendientes`
    (todos los periodos exigidos sin seguimiento registrado) y
    `periodos_atrasados_adicionales` (el conteo de esos pendientes **sin contar**
    el periodo actual, que ya se muestra aparte vía `seguimiento_al_dia`/
    `periodo_actual` — si el periodo actual también está pendiente, se resta 1
    para no contarlo dos veces).
  - Expuesto en ambos serializers como `periodos_atrasados_adicionales`.
  - Verificado con fechas simuladas (`unittest.mock.patch` sobre
    `apps.core.periodicidad.timezone.localdate`) replicando el ejemplo exacto del
    usuario: con "hoy" = 15-ene-2027 y `creado_en` = 1-ene-2025 sin ningún
    seguimiento, `calcular_periodos_exigidos('SEMESTRAL', ...)` devuelve
    `['2025-S1', '2025-S2', '2026-S1']` (3 periodos, el `periodo_actual` sigue
    siendo `2026-S1` por el mes de gracia); con "hoy" = 15-feb-2027 (ya pasado el
    mes de gracia de 2026-S2) pasan a ser 4 (`..., '2026-S2'`). Confirmado también
    contra datos reales vía `curl` + JWT tras reiniciar el backend (indicadores
    actuales en 0 atrasados adicionales, como corresponde: no hay backlog real
    todavía).
  - **Frontend**: `ItemPendiente` (en `pendientes.ts`) gana `atrasadosAdicionales`;
    `PanelSeguimientosPendientes.tsx` muestra un `Tag` rojo "+N atrasados más"
    junto al periodo pendiente cuando `atrasadosAdicionales > 0`. El badge del
    menú lateral (`Shell.tsx`) no cambió: sigue contando 1 por indicador/
    actividad pendiente, no el backlog de cada uno.

## 12. Riesgos: frecuencia de seguimiento del tratamiento (2026-12-14, a pedido del usuario)

**Motivo**: el usuario pidió llevar al módulo de Riesgos el mismo mecanismo de
"frecuencia + notificación de pendientes" que ya tenían Indicadores y Objetivos.
Se presentaron opciones (anclar la periodicidad al riesgo mismo vs. al tratamiento;
replicar el patrón completo vs. una versión ligera) y el usuario eligió: periodicidad
sobre el **tratamiento** (no sobre el riesgo en sí) y **patrón completo**, igual que
se hizo con Objetivos en la sección 10.

- **Antes**: `TratamientoRiesgo` mezclaba dos roles en una sola fila — era a la vez
  la "plantilla" (qué se iba a hacer) y el registro de una única ocurrencia (un
  `fecha_limite`, un `fecha_cierre`, un `fecha_proximo_seguimiento` suelto sin tipo
  de frecuencia, una sola reevaluación de probabilidad/impacto residual, y los
  archivos adjuntos acumulados sin distinguir de qué revisión eran).
- **Decisión de diseño**: igual que en la sección 10, `TratamientoRiesgo` pasa a ser
  la plantilla (opción, acción de mitigación, recursos, responsables, evidencias
  esperadas, y el nuevo campo **`frecuencia`** — MENSUAL/TRIMESTRAL/SEMESTRAL/ANUAL,
  vacío tratado como Anual). El seguimiento real de cada revisión — con su propio
  plazo, fecha de seguimiento, notas, reevaluación de probabilidad/impacto residual
  y evidencias — se registra aparte, una vez por cada ocurrencia, en el nuevo modelo
  `riesgos.SeguimientoTratamientoRiesgo`. `ArchivoAdjuntoTratamiento` ahora cuelga de
  `SeguimientoTratamientoRiesgo` (campo `seguimiento`, antes `tratamiento` apuntaba
  directo a `TratamientoRiesgo`).
- **Compatibilidad hacia atrás pensada a propósito**: para no tener que reescribir
  `RiesgosPage.tsx` (que ya mostraba, por cada riesgo, el estado/nivel residual/
  evidencias del "tratamiento más reciente" — criterio `ultimoTratamientoDe()`, ver
  sección 5), `TratamientoRiesgo` expone `estado` (ahora **agregado** sobre todos sus
  seguimientos, mismo criterio que `ActividadObjetivo.estado_ejecucion`: Vencido si
  alguno quedó vencido, Pendiente si falta alguno, Completado solo si todos lo están)
  y las propiedades `riesgo_residual`/`nivel_de_riesgo_residual`/`archivos_adjuntos`
  como **pass-through al último seguimiento** (el de mayor id — mismo criterio
  "último gana" que ya usaba el frontend). Gracias a esto, `RiesgosPage.tsx` y
  `RiesgoDetalleModal.tsx` casi no necesitaron cambios de lógica, solo de columnas.
- **`TratamientoRiesgo` gana las mismas propiedades de periodicidad** que
  `Indicador`/`ActividadObjetivo`: `periodo_actual`, `seguimiento_periodo_actual`,
  `seguimiento_al_dia`, `periodos_pendientes`, `periodos_atrasados_adicionales`
  (reutilizando `apps.core.periodicidad`, sección 11 — sin duplicar la lógica de
  mes de gracia/backlog una tercera vez).
- **Migración de datos** (`backend/apps/riesgos/migrations/
  0024_seguimiento_tratamiento_riesgo.py`, escrita a mano, mismo patrón que la de
  Objetivos en la sección 10): por cada `TratamientoRiesgo` existente se crea un
  primer `SeguimientoTratamientoRiesgo`, calculando su `periodo` a partir del año/mes
  de `fecha_limite` (o de `creado_en` si no tenía), copiando `fecha_cierre` y los
  residuales ya cargados tal cual. `fecha_proximo_seguimiento` no tiene equivalente
  directo en el nuevo esquema (reemplazado por periodo/periodo_actual) — si tenía
  valor, se preserva como texto dentro de `notas` para no perder el dato. Los
  archivos adjuntos existentes se reasignan a ese primer seguimiento. Backup de la
  BD tomado antes (vía `backend/scripts/backup_sgsi.ps1`, el mecanismo ya
  establecido — ver sección 5) y verificado antes/después: 25 tratamientos → 25
  seguimientos creados (1 por tratamiento), 32 archivos reasignados, 0 huérfanos.
- **Backend**: nuevo `SeguimientoTratamientoRiesgoViewSet` en
  `apps/riesgos/views.py`, registrado en `apps/riesgos/urls.py` como
  `/seguimientos-tratamiento-riesgo/` (filtra por `tratamiento`).
  `excel_builder_matriz.py` (Matriz de Riesgos FO-440-14) actualizado para leer
  plazo/residuales/fecha de seguimiento del "último seguimiento" del tratamiento en
  vez de directo del tratamiento. `admin.py` simplificado (se quitó el widget
  personalizado de subida múltiple de archivos del admin de `TratamientoRiesgo`, ya
  que esa comodidad ahora vive en el formulario normal de la aplicación, igual que
  en Objetivos) y se agregó `SeguimientoTratamientoRiesgoAdmin`.
  Probado con `curl` + JWT: crear un segundo seguimiento sin evidencia para un
  tratamiento que ya estaba `Completado` (con su único seguimiento con evidencia)
  hace que `estado` pase a `Pendiente` y `seguimientos_count` pase de 1 a 2; al
  eliminar ese seguimiento de prueba, vuelve a `Completado`.
- **Frontend**: `TratamientoFormModal.tsx` quedó solo con los campos de la plantilla
  (opción, acción, recursos, responsables, evidencias esperadas, frecuencia) — ya no
  pide fechas, residuales ni evidencias. Nuevos componentes
  `SeguimientoTratamientoFormModal.tsx` (formulario de una revisión: año +
  sub-periodo según la frecuencia, plazo, fecha de seguimiento, notas, residuales con
  cálculo en vivo del riesgo/nivel residual, evidencias — igual que
  `objetivos/components/SeguimientoActividadFormModal.tsx`) y
  `GestionarSeguimientosTratamientoModal.tsx` (tabla de revisiones de un
  tratamiento, con botón "Agregar seguimiento"). `GestionarTratamientoModal.tsx`
  quitó las columnas "Fecha límite"/"Riesgo residual" propias y agregó "Frecuencia"
  y "Seguimiento" (botón "Gestionar (n)"). Nuevo archivo
  `frontend/src/features/riesgos/periodos.ts` (copia exacta del de Objetivos,
  tipado para `FrecuenciaTratamiento`).
- **Pendientes del dashboard extendidas a Riesgos**: `usePendientesSeguimiento()`
  (sección 11) ahora también recorre `Riesgo.tratamientos[]` y agrega los
  tratamientos con `seguimiento_al_dia === false` a la lista de pendientes (permiso
  `riesgos.view_tratamientoriesgo`); el badge del menú lateral del item "Riesgos" y
  el panel del Dashboard ya los muestran igual que a Indicadores/Objetivos.
- **Pendiente para el usuario** (no es código, es administración, mismo caso que ya
  quedó anotado para `SeguimientoActividadObjetivo` en la sección 10): los roles/
  grupos de Django que no sean superusuario necesitan que se les asignen a mano,
  desde `/admin/auth/group/`, los permisos nuevos de
  `riesgos.seguimientotratamientoriesgo` (add/change/delete/view) — verificado que
  hoy ningún grupo (`Auditor de prueba`, `Consulta`, `Gestion`, `LIMITADO`, etc.) los
  tiene todavía.
- Verificado: `npx tsc --noEmit -p .` y `npx oxlint` limpios en todos los archivos
  tocados (los únicos warnings de `oxlint` en todo el frontend son preexistentes en
  archivos no tocados en este cambio); backend reiniciado y probado con `curl` + JWT.

## 13. Incidentes: botón "Descargar Excel" con la plantilla oficial MT-860-09 (2026-12-14, a pedido del usuario)

- El usuario pidió un botón de descarga de Excel en el módulo de Incidentes, "así
  como se hizo en el de Activos", usando el formato oficial
  "MT-860-09-Matriz de incidentes V 1.0" (archivo que dejó en la raíz del repo).
- Investigación previa (subagente `Explore`) encontró que **Activos no es en
  realidad el patrón a clonar**: su botón genera el .xlsx 100% en el frontend con
  SheetJS (`XLSX.json_to_sheet`), sin plantilla ni backend. El patrón que sí aplica
  (porque hay que rellenar un formato institucional real) es el ya usado en
  **Riesgos** (`excel_builder_matriz.py` + `@action` + descarga por blob), igual que
  Auditorías/Documentos/Controles. Se implementó siguiendo ese patrón.
- **Backend**:
  - Se copió el archivo de la raíz a
    `backend/apps/incidentes/excel_templates/MT-860-09-Matriz de incidentes V 1.0.xlsx`
    (nueva carpeta, mismo criterio que las demás apps con plantilla propia).
  - Nuevo `backend/apps/incidentes/excel_builder_matriz.py`: `load_workbook` de la
    plantilla, hoja `'Matriz de accidentes y eventos'`, `FILA_INICIO = 6`,
    `FILAS_PREARMADAS = 9` (filas 6 a 14, con C:D combinada para la fecha). Por cada
    `Incidente` escribe B=`codigo` (mismo criterio que la columna "No." de
    `IncidentesPage.tsx`, que ya usa `codigo` como número de fila), C=`fecha`
    (`DD/MM/YYYY`), E=`hora` (`HH:MM`), F=`nombre_evento`, G=`descripcion`,
    H=`get_tipo_display()`, I=`fuente`, J=`responsable.nombre_completo`,
    K=`registrado_por.nombre_completo`. Si hay más de 9 incidentes, clona estilo y
    merge C:D de la fila 14 para las filas adicionales (mismo mecanismo que
    `riesgos/excel_builder_matriz.py`). Admite filtrar por `tipo` (querystring
    repetida `?tipo=EVENTO&tipo=INCIDENTE`), opcional.
  - Nueva acción `@action(detail=False, methods=['get'], url_path='matriz-xlsx')` en
    `IncidenteViewSet` (`backend/apps/incidentes/views.py`), expuesta por el router
    en `/api/v1/incidentes/matriz-xlsx/`, hereda los permisos del ViewSet
    (`IsAuthenticated, DjangoModelPermissions`). Responde `HttpResponse` con
    content-type de xlsx y `Content-Disposition: attachment;
    filename="MT-860-09_Matriz_de_incidentes.xlsx"`.
  - Verificado generando el archivo real contra los 26 incidentes existentes en
    producción (17 filas extra clonadas desde la fila 14, merges correctos) y
    probado el endpoint en caliente con `curl` + JWT tras reiniciar
    `waitress-serve.exe` (HTTP 200, content-type correcto).
- **Frontend**: `descargarMatrizIncidentes()` en
  `frontend/src/features/incidentes/api.ts` (reutiliza el helper compartido
  `shared/api/descargarArchivo.ts`, igual que Riesgos); botón "Descargar Excel" en
  `IncidentesPage.tsx` junto a "Nuevo registro".
- Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/features/incidentes`
  solo muestra el mismo warning preexistente de `exhaustive-deps` en
  `IncidentesPage.tsx` (ya existía antes de este cambio, no introducido por él).
- **Actualización 2026-12-15, a pedido del usuario**: se agregó
  `DescargarMatrizIncidentesModal.tsx` (mismo patrón que
  `DescargarMatrizRiesgosModal.tsx`) con un `Select` multi-selección de **Tipo**
  (Evento/Incidente) — sin elegir nada, descarga todo. El endpoint ya soportaba
  `?tipo=` desde el principio, así que no hubo cambios de backend. El botón
  "Descargar Excel" de `IncidentesPage.tsx` ahora abre este modal en vez de
  descargar directo.

## 14. Indicadores: botón "Descargar Excel" con la plantilla oficial MT-440-16 (2026-12-15, a pedido del usuario)

- Mismo patrón que Riesgos/Incidentes (rellenar la plantilla institucional real con
  openpyxl, no generar el .xlsx desde cero).
- **Backend**:
  - Se copió `MT-440-16-Matriz de Indicadores del SGSI V 1.0.xlsx` (raíz del repo) a
    `backend/apps/indicadores/excel_templates/`.
  - Nuevo `backend/apps/indicadores/excel_builder_matriz.py`: hoja
    `'Matriz de Indicadores SGSI'`, `FILA_INICIO = 8`, `FILAS_PREARMADAS = 11` (filas
    8 a 18, sin merges propios por fila a diferencia de Riesgos/Incidentes). Por cada
    `Indicador` escribe B=`codigo`, C=`get_tipo_display()`, D=`nombre`, E=`objetivo`,
    F=`unidad_medida`, G=`descripcion`, H=`formula`, I=`get_frecuencia_display()`,
    J=`responsable_medicion`, K=`meta`, L=`fuente_datos`, M=`responsable_analisis`,
    N=`analisis`, O=`accion`. Si hay más de 11 indicadores, clona estilo de la fila
    18 para las filas adicionales. Admite filtrar por `tipo` y/o `frecuencia`
    (querystring repetida), ambos opcionales.
  - Nueva acción `@action(detail=False, methods=['get'], url_path='matriz-xlsx')` en
    `IndicadorViewSet`, expuesta en `/api/v1/indicadores/matriz-xlsx/`, mismos
    permisos del ViewSet. `Content-Disposition: attachment;
    filename="MT-440-16_Matriz_de_indicadores.xlsx"`.
  - Verificado generando el archivo real contra los 11 indicadores existentes en
    producción (encajan exactamente en las 11 filas prearmadas, sin filas extra) y
    probado el endpoint en caliente con `curl` + JWT tras reiniciar
    `waitress-serve.exe` (HTTP 200; filtro `?tipo=EFICACIA` devolvió correctamente
    solo los 6 indicadores de ese tipo).
- **Frontend**: `descargarMatrizIndicadores(filtros)` en
  `frontend/src/features/indicadores/api.ts` (reutiliza `shared/api/
  descargarArchivo.ts`); nuevo `DescargarMatrizIndicadoresModal.tsx` con `Select`
  multi-selección de **Tipo de indicador** y **Frecuencia** (ambos opcionales, igual
  criterio que Riesgos); botón "Descargar Excel" en `IndicadoresPage.tsx` junto a
  "Nuevo indicador".
- Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/features/indicadores`
  solo muestra el mismo warning preexistente de `exhaustive-deps` en
  `IndicadoresPage.tsx` (ya existía antes de este cambio, no introducido por él).

## 15. Bug: "Seguimiento pendiente" no se quitaba al cargar un seguimiento adelantado (2026-12-16, reportado por el usuario)

- El usuario cargó el seguimiento 2026 del indicador C1 (frecuencia Anual) y la
  columna "Estado de seguimiento" seguía mostrando "Seguimiento pendiente" (y
  "Cumplimiento" seguía en "—") a pesar de tener datos reales cargados.
- **Causa raíz**: `calcular_periodo_actual('ANUAL')` para "hoy" = 2026-12-16 da
  `'2025'` (el periodo "2026" todavía no termina, así que ni siquiera entra en su mes
  de gracia hasta después de cerrar el año — no es exigible todavía). El indicador
  C1 se creó en agosto de 2026, así que el periodo `'2025'` nunca aplicó para él
  (`periodos_pendientes` ya daba `[]`, correctamente, nada se debía). Pero
  `seguimiento_periodo_actual`/`seguimiento_al_dia` solo buscaban una coincidencia
  **exacta** con `periodo_actual` ('2025'), y el único seguimiento cargado era
  '2026' (adelantado) — no había match, entonces seguía marcando "pendiente" pese a
  no deber nada.
- **Fix** (aplicado igual en los 3 módulos que comparten este patrón —
  `apps/indicadores/models.py: Indicador`, `apps/objetivos/models.py:
  ActividadObjetivo`, `apps/riesgos/models.py: TratamientoRiesgo`):
  `seguimiento_periodo_actual` ahora, si no encuentra coincidencia exacta pero
  `periodos_pendientes` está vacío (nada atrasado), toma el seguimiento más
  reciente como vigente en su lugar (en Riesgos se reutilizó la propiedad ya
  existente `ultimo_seguimiento`). Si no hay ningún seguimiento todavía, sigue
  mostrando "pendiente" igual que antes (no cambia el comportamiento de un
  indicador/actividad/tratamiento recién creado sin nada cargado).
- Verificado contra los 3 módulos con datos reales de producción: C1 pasó a
  `seguimiento_al_dia=True` / `cumplimiento_actual='POR_DEBAJO'` (el valor real
  cargado); los demás indicadores sin ningún seguimiento (A2, A3, A4, C2, D1, D2,
  E1, E2) siguen correctamente en `False` (nada cambia para ellos); todas las
  actividades de Objetivos y tratamientos de Riesgos con al menos un seguimiento
  pasaron a `al_dia=True` (todas tenían `periodos_pendientes=[]`, mismo patrón del
  bug). Backend reiniciado.

## 16. Bug: indicador con meta de "tendencia" (no numérica) no mostraba Cumplimiento aunque el resultado fuera 0 (2026-12-17, reportado por el usuario)

- El indicador E2 ("Uso seguro activos tecnológicos") tiene meta
  `'Tendencia ↓ (disminución respecto al año anterior)'` — sin ningún número — y el
  usuario cargó el seguimiento 2026 con resultado `0` (sin casos de mal uso). La
  columna "Cumplimiento" seguía mostrando "—" en vez de "Cumple".
- **Causa raíz**: `SeguimientoIndicador.estado_cumplimiento`
  (`apps/indicadores/models.py`) solo comparaba el resultado contra
  `Indicador.meta_numerica`, que extrae un número de la meta con una regex; como la
  meta de E2 no tiene ningún dígito, `meta_numerica` da `None` y la comparación
  nunca se hacía, cualquiera fuera el resultado.
- **Fix**: cuando la meta no es numérica pero describe una tendencia a la baja
  (contiene `↓` o "disminu..."), un resultado de `0` ahora se evalúa como `CUMPLE`
  directamente — no existe un valor más bajo posible, así que la meta de
  "disminución" ya está satisfecha sin necesitar comparar contra el periodo
  anterior. Para cualquier otro caso no numérico (resultado > 0 sin punto de
  comparación, o meta de tendencia al alza `↑`) se mantiene en `None` ("—"), igual
  que antes — no hay suficiente información para decidir.
- Verificado: `python manage.py check` limpio; `E2.cumplimiento_actual` pasó de
  `None` a `'CUMPLE'` con el seguimiento real cargado (resultado 0.0). Es el único
  indicador en producción con meta no numérica, así que el resto del comportamiento
  no cambia. Backend reiniciado.
- **Seguimiento (mismo día, a pedido del usuario)**: "cuando coloque la medición del
  siguiente año, sí debe compararla con este [el actual]". Se agregó
  `SeguimientoIndicador.seguimiento_periodo_anterior` (busca, entre los demás
  seguimientos del mismo indicador, el de periodo inmediatamente anterior con
  resultado cargado — comparando los strings de periodo directamente, ya que todos
  los formatos de `formatear_periodo` tienen el año como prefijo de igual longitud,
  así que el orden alfabético ya es el orden cronológico). `estado_cumplimiento`
  ahora, para metas de tendencia a la baja con resultado distinto de 0, compara
  contra ese periodo anterior: si bajó → Cumple; si subió o se mantuvo igual → Por
  debajo; si no hay periodo anterior con resultado cargado, sigue en "—" (no hay con
  qué comparar todavía). El caso resultado=0 sigue siendo Cumple siempre (no existe
  piso más bajo), sin importar el periodo anterior.
- Verificado con datos simulados en shell contra el indicador E2 real: periodo
  siguiente con resultado mayor al anterior (ej. subir de 0 a 2) → `POR_DEBAJO`;
  resultado en 0 otra vez → `CUMPLE`. Backend reiniciado.

## 17. Objetivos: botón "Descargar Excel" con la plantilla oficial FO-860-16 (2026-12-18, a pedido del usuario)

- A diferencia de las matrices planas de Riesgos/Incidentes/Indicadores (muchas filas
  iguales en una sola hoja), la plantilla oficial
  `FO-860-16 FICHA TECNICA DE PLANIFICACION DE OBJETIVOS DEL SGSI.xlsx` trae **una
  hoja completa por objetivo** ("Objetivo 1".."Objetivo 5"), cada una con su propia
  cantidad de filas de actividades pre-armadas (6, 8, 5, 4 y 4 respectivamente — ya
  coincidían casi exacto con la cantidad real de actividades de cada uno de los 5
  objetivos existentes en producción: 5, 8, 4, 4 y 3).
- **Backend**: nuevo `backend/apps/objetivos/excel_builder_ficha.py` +
  `backend/apps/objetivos/excel_templates/FO-860-16 ...xlsx` (copia de la plantilla).
  `generar_ficha_objetivos_xlsx(objetivos_ids=None)`: por cada `Objetivo` (filtrado
  opcionalmente por id), llena la sección 1 (Objetivo, Componente de la política,
  Procesos asociados, Responsables de seguimiento, Indicador de desempeño, Meta del
  indicador) y la tabla de actividades de la sección 2 (actividad, responsables,
  recursos, periodicidad vía `get_periodo_display()`, estado de ejecución — este
  último resuelto a mano contra `ActividadObjetivo.EstadoEjecucion(...).label` porque
  `estado_ejecucion` es una `@property` calculada, no un campo con choices, así que
  Django no le genera un `get_FOO_display()`).
  - **Actualización (mismo día)**: el bloque trimestral "PERIODO" (Actividades
    realizadas/planificadas/% de avance) sí se calcula ahora — el usuario pidió
    reconsiderarlo tras la primera versión, que lo dejaba en blanco. Se le presentaron
    3 opciones de diseño (snapshot al trimestre actual / año completo con reparto fijo
    por periodicidad / año completo con conteo exacto por ocurrencia) y eligió la del
    medio. `generar_ficha_objetivos_xlsx(objetivos_ids=None, anio=None)` ahora recibe
    también un año (por defecto el actual) y, por cada objetivo, calcula para cada uno
    de los 4 trimestres de ese año: `planificadas` = cuántas de sus actividades le
    correspondían ese trimestre según `TRIMESTRES_POR_PERIODICIDAD` (Mensual y
    Trimestral: los 4 trimestres; Semestral: solo los de cierre de cada semestre, Q2 y
    Q4; Anual o sin periodicidad: solo Q4); `realizadas` = cuántas de esas ya tienen,
    para ese trimestre, al menos un seguimiento completado (con soporte cargado). La
    fila "Meta" del bloque se sigue dejando sin tocar (sin valor de respaldo, llenado
    manual).
    - Una actividad creada después de que un trimestre ya cerró no se le exige ese
      trimestre (mismo criterio que `periodos_pendientes`) — **salvo que de todas
      formas ya tenga un seguimiento cargado para ese trimestre** (dato retroactivo o
      adelantado): en ese caso sí cuenta. Se detectó este caso con datos reales (las
      24 actividades de producción se crearon el 2026-08-26, después del cierre del
      Q2 2026, pero varias ya tenían un seguimiento completado de periodo '2026-S1',
      que cae en Q2) — sin este ajuste, esos seguimientos reales quedaban invisibles
      en el reporte. Es el mismo tipo de corrección que la de la sección 15
      (`seguimiento_periodo_actual`): no ignorar una medición ya hecha solo porque el
      registro en el sistema es más nuevo que el periodo que describe.
    - Mapeo de columnas: trimestre 1→columna B, 2→D, 3→F, 4→H (las mismas que ya
      trae la plantilla, escribiendo siempre en la celda superior-izquierda de cada
      combinado). Los encabezados de cada columna también se actualizan con el año
      elegido (ej. "Segundo trimestre 2026") en vez de quedar fijos en "2025".
    - Nuevo parámetro de query `?anio=<año>` en el endpoint; nuevo selector "Año del
      avance trimestral" (`InputNumber`, por defecto el año actual) en
      `DescargarFichaObjetivosModal.tsx`.
  - Si un objetivo tiene más actividades que filas pre-armadas en su hoja, **no se
    insertan filas nuevas**: se probó con `ws.insert_rows()` (openpyxl 3.1.5) y NO
    reubica los merges existentes, lo que desalinearía toda la plantilla. En su
    lugar, las actividades sobrantes se concatenan (con salto de línea) dentro de la
    última fila disponible.
  - Si hay más objetivos que hojas de plantilla (más de 5), se clona la última hoja
    con `wb.copy_worksheet()` (que sí preserva los merges correctamente) para cada
    objetivo adicional. Si hay menos de 5, se eliminan las hojas sobrantes.
  - Nuevo endpoint `GET /objetivos/ficha-xlsx/?objetivo=<id>&objetivo=<id>...` (sin
    ningún `objetivo`, exporta todos).
- **Frontend**: `descargarFichaObjetivos(filtros)` en
  `frontend/src/features/objetivos/api.ts`; nuevo `DescargarFichaObjetivosModal.tsx`
  con un `Select` multi-selección de **Objetivos** (vacío = todos) y un `InputNumber`
  de **Año** (para el avance trimestral); botón "Descargar Excel" en
  `ObjetivosPage.tsx` junto a "Nuevo objetivo".
- Verificado: `python manage.py check` limpio; probado el generador directamente en
  shell contra los 5 objetivos reales (cada hoja quedó con los datos correctos y
  ninguna activó el caso de "actividades sobrantes", ya que todas calzan en su hoja);
  simulado también con datos sintéticos el caso de más objetivos que hojas (7 objetivos
  → clona 2 hojas nuevas "Objetivo 6"/"Objetivo 7" sin tocar el diccionario global de
  estructura) y el de filtro parcial. Verificado el cálculo trimestral contra los
  datos reales: antes del ajuste de "seguimiento retroactivo" los 2026-S1 completados
  no se contaban (porque las actividades se crearon después de que cerró ese
  trimestre); después del ajuste sí — confirmado trimestre por trimestre contra cada
  actividad real (`_anio_trimestre_de_periodo` mapeado a mano por actividad y
  comparado con el resultado del generador). Probado el endpoint real con `curl` +
  JWT, sin filtro (devuelve las 5 hojas), con `?objetivo=1&objetivo=3` (devuelve solo
  esas 2) y con `?anio=2026` (bloque trimestral correcto). `npx tsc --noEmit -p .`
  limpio; `npx oxlint src/features/objetivos` solo muestra el mismo warning
  preexistente de `exhaustive-deps` en `ObjetivosPage.tsx` (ya existía antes de este
  cambio). Backend

## 18. Mejora visual del frontend + saneamiento de seguridad de dependencias (2026-12-18, a pedido del usuario)

El usuario pidió mejorar la parte visual del aplicativo ("que se vea agradable,
mejor experiencia, amigable"), abierto a agregar tecnología nueva siempre que fuera
segura y se adaptara al proyecto. Antes de tocar nada se guardó un punto de
restauración: commit **Ajuste18** en `main` + rama `backup/antes-rediseno-visual-2026-12-18`
apuntando a ese mismo commit.

Se le preguntó al usuario el alcance (confirmado): **base primero, iterar después**
(tema/layout/componentes compartidos en vez de rediseñar las ~25 páginas una por
una), **mantener la paleta institucional** (verde azulado + naranja de ANAS WAYUU)
refinándola, y **sí agregar modo oscuro** con un interruptor en el header.

### Auditoría de seguridad de dependencias (antes de agregar nada nuevo)
- `npm audit` reveló 3 vulnerabilidades **preexistentes** (no introducidas en esta
  sesión): `vite` 8.3.5 — **crítica**, "Network-exposed development server permits
  remote code execution" (GHSA-p4f5-76q4-ffq7, rango `>=8.3.0 <8.3.7`) — relevante
  porque `vite.config.ts` ya expone el server en la red (`server: { host: true }`,
  para que otros equipos de la red local entren por IP); y `react-router`/
  `react-router-dom` 7.18.2 — varias **altas** (ReDoS, ataque CSRF cross-scheme,
  prototype pollution) y moderadas (XSS, open redirect).
- Se corrigieron subiendo versiones exactas: `vite` → `8.4.4`, `react-router-dom` →
  `7.18.8`. `npm audit` después: **0 vulnerabilidades**.

### Tecnología nueva agregada (vetada antes de instalar)
- `@fontsource-variable/inter@5.3.2` — fuente tipográfica Inter autoalojada
  (variable, un solo archivo cubre todos los pesos), licencia OFL-1.1, publicada por
  el proyecto Fontsource (muy usado, sin dependencias de runtime). Se eligió sobre
  Google Fonts vía CDN a propósito: autoalojada significa **cero peticiones de red a
  terceros** en tiempo de ejecución — nada que notifique a Google qué usuario entra a
  este sistema interno de salud, y sigue funcionando si ese CDN externo cae o está
  bloqueado en la red de la entidad.

### Cambios de base (tema, layout, limpieza)
- `frontend/src/shared/theme/colorScheme.tsx` (nuevo): `ColorSchemeProvider` +
  `useColorScheme()` — maneja `'light' | 'dark'`, persistido en
  `localStorage['sgsi_color_scheme']`, con fallback a `prefers-color-scheme` del
  sistema operativo en la primera visita. También sincroniza
  `document.documentElement.dataset.theme` para el CSS global (scrollbar).
- `frontend/src/shared/theme/ThemeRoot.tsx` (nuevo): centraliza el `ConfigProvider`
  de antd — antes vivía inline en `main.tsx` con un único tema fijo. Ahora alterna
  `theme.defaultAlgorithm`/`theme.darkAlgorithm` de antd según `useColorScheme()`
  (antd recalcula automáticamente todos los tokens de superficie/contraste/texto de
  cada componente, sin tener que redefinir manualmente los colores de cada uno).
  Mantiene la marca (verde institucional como `colorPrimary`, sidebar/header en
  `tealDark`) y suma `borderRadius: 8`, la tipografía Inter, y colores de fondo
  dedicados para modo oscuro (`BRAND.bgDark`/`BRAND.surfaceDark`, nuevos en
  `shared/theme/brand.ts`).
- `frontend/src/main.tsx`: ahora monta `<ColorSchemeProvider><ThemeRoot>...` en vez
  del `ConfigProvider` fijo de antes; importa la fuente autoalojada.
- `frontend/src/shared/layout/Shell.tsx`: nuevo botón de alternar modo claro/oscuro
  en el header (ícono sol/luna de `@ant-design/icons`, con `Tooltip`), sombra sutil
  en el header, y el avatar del usuario pasa a usar el naranja institucional en vez
  del gris por defecto de antd.
- `frontend/src/index.css`: reescrito — se eliminaron variables CSS y reglas
  (`h1`/`h2`/`.counter`/colores de "código") que eran puro sobrante de la plantilla
  por defecto de `create-vite` y que **nadie más usaba** (confirmado con `grep`) —
  salvo dos excepciones encontradas: `Typography.Title level={2}` en `LoginPage.tsx`
  y `CambiarPasswordPage.tsx` sí heredaban, sin que nadie lo hubiera pedido, el
  `font-size: 24px`/tracking de esas reglas muertas (efecto colateral accidental, ya
  limpio). Se agregó scrollbar fina y consistente (clara/oscura según
  `data-theme`) y un reset mínimo (`box-sizing`). Se conservaron intactas las
  clases que sí se usan: `.app-content`, `.previsualizar-excel`,
  `.login-brand-panel`.
- Eliminados `frontend/src/App.css` y `frontend/src/assets/{hero.png,react.svg,vite.svg}`
  — sobrantes de la plantilla de `create-vite`, confirmado con `grep` que nada los
  importaba.
- Verificado: `npm audit` en 0 tras las subidas de versión; `npx tsc --noEmit -p .`
  limpio; `npx oxlint src` sin advertencias nuevas (el único warning nuevo,
  `colorScheme.tsx` exportando componente+hook en el mismo archivo, es el mismo
  patrón ya aceptado en `AuthContext.tsx`, que tiene la misma advertencia
  preexistente). Frontend reiniciado tras el cambio de dependencias; confirmado que
  Vite sirve `main.tsx` y el CSS de la fuente sin error 200/200.

### Pendiente para una próxima iteración (no se tocó en esta tanda)
Quedó fuera a propósito, según el alcance acordado ("base primero"): rediseño
específico de cada página individual (Riesgos, Indicadores, Objetivos, Auditorías,
Dashboard, etc.) — todas heredan ya la mejora de tema/tipografía/modo oscuro al
estar construidas sobre los mismos componentes de antd, pero no se revisó el layout
particular de ninguna.
  reiniciado.

## 19. Corrección de legibilidad en modo oscuro (texto/fondos "chrome" con color fijo)

Tras activar el modo oscuro (sección 18), el usuario reportó con capturas de
pantalla que varios textos quedaban ilegibles (letras oscuras sobre fondo oscuro) en
las tarjetas KPI de varios módulos y en las gráficas del dashboard. Causa: varios
componentes fijaban colores de texto/fondo "chrome" (no semánticos) con valores hex
literales en vez de usar los tokens de tema de antd, así que no reaccionaban al
cambiar el algoritmo claro/oscuro.

Se corrigió, sin tocar en ningún caso los colores semánticos de estado/nivel
(`COLOR_NIVEL_RIESGO`, `COLOR_ESTADO_HALLAZGO`, paletas de las gráficas, etc., que
deliberadamente no se tematizan):

- **13 gráficas del dashboard** (`features/dashboard/components/Grafica*.tsx`,
  echarts): texto de leyenda/ejes, número central grande, subtítulo y bordes de
  tabla pasaron de hex fijo a `coloresTextoGrafica(scheme)`, nuevo helper en
  `frontend/src/shared/theme/chartColors.ts`.
- **Tarjetas KPI duplicadas** en 5 páginas (`ActivosPage`, `RevisionesActivosPage`,
  `HallazgosPage`, `RiesgosPage`, `DocumentosPage`): el número grande y la etiqueta
  pasaron de `#1a1a1a`/`#4a4944` a `token.colorText`/`token.colorTextSecondary`
  (`theme.useToken()` de antd); en los desgloses por criticidad/nivel, el texto de
  cada chip pasó de `#65645f` a `token.colorTextSecondary`.
- **Cajas de ayuda/resumen con fondo gris fijo** sobre texto de antd (que sí cambia
  con el tema): `ActivoFormModal`, `AplicabilidadFormModal`,
  `SeguimientoFormModal` (indicadores), `DocumentoFormModal`,
  `DetalleRevisionDireccionDrawer` — fondo `#f0f0f0`/`#f5f5f5`/`#fafafa` → 
  `token.colorFillTertiary`, borde `#d9d9d9`/`#e1e0d9` → `token.colorBorderSecondary`.
- **`AuditoriaDetalleDrawer`**: pestañas de checklist (texto y borde inferior) y la
  caja resumen de hallazgo asignado, mismo criterio (`token.colorText`,
  `token.colorBorderSecondary`, `token.colorFillTertiary`).
- **`MapaCalorRiesgosModal`** (riesgos): encabezado de tabla y etiqueta
  "Probabilidad \ Impacto" — mismo helper `coloresTextoGrafica` que las gráficas del
  dashboard, por ser el mismo patrón de tabla con colores "chrome" fijos.
- **4 modales de "Descargar Excel/Ficha"** (Riesgos, Incidentes, Indicadores,
  Objetivos): el texto de ayuda (`<p style={{ color: '#65645f' }}>`) pasó a
  `<Typography.Paragraph type="secondary">`, que ya es theme-aware por sí solo.

Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src` sin advertencias nuevas
respecto a las ya aceptadas antes de este cambio. No se hizo verificación visual en
navegador (no hay herramienta de captura de pantalla disponible en esta sesión) —
solo verificación estática de tipos/lint.

**Caso adicional reportado por el usuario con capturas de pantalla** (caja
"Propósito del documento" en las 4 páginas de Revisión del Anexo A — Organizacionales,
Personas, Físicos, Tecnológicos): el texto quedaba invisible porque el recuadro
usaba `background: BRAND.bg` (un verde claro fijo, pensado para modo claro) mientras
el `Typography.Text` de adentro, sin `type="secondary"`, sí seguía el token de texto
de antd — en oscuro eso es texto casi blanco sobre un fondo que seguía siendo claro.
Corregido en `frontend/src/features/seguimientoAnexoA/components/EncabezadoRevisionAnexoA.tsx`
(compartido por las 4 páginas): el fondo del recuadro pasó de `BRAND.bg` a
`token.colorFillTertiary`. Se revisaron los demás usos de `background: BRAND.bg`
(paneles de `LoginPage`/`CambiarPasswordPage`) y de `background: BRAND.tealDark`
(encabezados de tablas en el Anexo A) — todos esos sí tienen su texto emparejado con
un color fijo explícito (blanco), por lo que no tienen este problema y se dejaron
intactos.

## 20. Mejora visual de botones y menú principal

El usuario pidió mejorar el estilo de los botones y del menú lateral en todo el
aplicativo. Al ser tokens centralizados de antd (no estilos sueltos por página), el
cambio en `frontend/src/shared/theme/ThemeRoot.tsx` se propaga automáticamente a
todos los botones y al menú de todas las páginas, sin tocar cada una:

- **Botones** (`components.Button` en `ThemeRoot.tsx`): `fontWeight: 500` (antes
  heredaba el peso normal de antd), altura un poco más generosa
  (`controlHeight`/`LG`/`SM`: 34/42/28 px) y más padding horizontal (18/22 px), sombra
  sutil solo en los botones primarios (`primaryShadow`) y ninguna en los
  secundarios/por defecto (`defaultShadow: 'none'`, para no verse "pesados" cuando
  hay varios uno al lado del otro, como en casi todos los formularios del sistema).
- **Menú lateral** (`components.Menu` en `ThemeRoot.tsx`): los ítems pasan de bloques
  rectangulares pegados al borde a "píldoras" redondeadas con margen
  (`itemBorderRadius`/`subMenuItemBorderRadius: 8`, `itemMarginInline: 10`,
  `itemMarginBlock: 4`), un poco más de alto (`itemHeight: 42`) y más separación entre
  ícono y texto (`iconMarginInlineEnd: 12`); el hover pasa de un verde sólido fijo a
  una superposición translúcida blanca (`darkItemHoverBg: 'rgba(255,255,255,0.08)'`)
  que se nota igual de bien si el panel se reutilizara alguna vez para otro color de
  marca; los submenús (Seguimiento Anexo A, Auditoría Interna, Gestión de Usuarios)
  tienen un fondo ligeramente distinto (`darkSubMenuItemBg`) para notar la jerarquía
  a simple vista.
- **Hover del header**: los 2 botones de ícono (colapsar sidebar, alternar
  claro/oscuro) y el disparador del menú de usuario no podían depender de los tokens
  claro/oscuro de antd porque el header se queda siempre en `tealDark` fijo en ambos
  modos — se les agregaron las clases `.shell-header-icon-btn`/
  `.shell-header-user-trigger` en `frontend/src/index.css`, con un hover translúcido
  blanco que sí se nota sobre ese fondo fijo.

### Segunda pasada (el usuario reportó que, en pantalla, los cambios se veían "casi
iguales" — los ajustes de la primera pasada eran reales pero demasiado sutiles para
notarse a simple vista)

- **Botones, mucho más marcados**: `fontWeight: 600` (antes 500), `borderRadius: 10`
  propio del botón (antes heredaba el 8 global), y sobre todo — los botones
  `type="default"` (la mayoría de los botones de acción del sistema, ej. "Descargar
  matriz", "Ver mapa de calor") dejan de verse grises/genéricos: ahora llevan borde y
  texto en el teal institucional en reposo, no solo al pasar el mouse (antes ya se
  ponían teal en hover por comportamiento estándar de antd, pero en reposo eran
  grises). En modo oscuro se usa un teal más claro, nuevo en la paleta
  (`BRAND.tealAccentDark = '#5EEAD4'`), porque el teal institucional normal
  (`#12746A`) da un contraste de solo ~3:1 contra los fondos oscuros del sistema —
  insuficiente para texto — mientras que este tono más claro da >11:1. El botón
  primario (teal sólido, ej. "+ Nuevo riesgo") suma una sombra con tinte teal más
  visible (`primaryShadow`) en vez de una sombra gris genérica.
- **Micro-interacción en todos los botones** (`frontend/src/index.css`): un
  desplazamiento vertical sutil (`translateY(-1px)`) al pasar el mouse sobre
  cualquier botón de la app, con una transición suave — no cambia color/semántica,
  solo da una sensación más "táctil" al pasar el mouse.
- **Menú lateral reorganizado en 2 secciones con título**, en vez del separador fino
  de la primera pasada (mucho menos notorio): los ítems de módulos del SGSI quedan
  bajo el título "MÓDULOS SGSI" y Backups/Seguridad bajo "ADMINISTRACIÓN"
  (`type: 'group'` de antd Menu, con los tokens `darkGroupTitleColor`/
  `groupTitleFontSize`/`groupTitleLineHeight` en `ThemeRoot.tsx`). En
  `frontend/src/shared/layout/Shell.tsx`: `NAV_ITEMS` se separó en `NAV_ITEMS` (resto
  de módulos) y el nuevo arreglo `NAV_ITEMS_ADMINISTRACION` (Backups/Seguridad); el
  campo `divider?: boolean` que se había agregado en la primera pasada se revirtió
  por quedar sin uso. Los íconos del menú también crecieron un poco (`iconSize: 17`,
  antes 16).

Verificado (ambas pasadas): `npx tsc --noEmit -p .` limpio; `npx oxlint src/shared`
sin advertencias nuevas (solo la ya aceptada de `colorScheme.tsx`). No se hizo
verificación visual en navegador (sin herramienta de captura en esta sesión) — solo
verificación estática; el usuario fue quien detectó, mirando la app en vivo, que la
primera pasada no se notaba lo suficiente. El usuario confirmó que la segunda pasada
sí mejoró.

### Tercera pasada — iconografía, colapsar/expandir y submenús

El usuario pidió seguir afinando puntualmente el menú lateral en 3 frentes, elegidos
de una lista que se le ofreció:

- **Iconografía de los submenús**: los ítems hijos de "Seguimiento Anexo A",
  "Auditoría Interna" y "Gestión de Usuarios" tenían `icon: null` (se veían "vacíos"
  a la izquierda del texto, sin alinear con sus padres que sí tienen ícono). Se les
  asignó ícono propio a los 11 ítems hijos en `frontend/src/shared/layout/Shell.tsx`
  (`NAV_ITEMS`): Organizacionales → `ApartmentOutlined`, Personas →
  `IdcardOutlined`, Físicos → `HomeOutlined`, Tecnológicos → `LaptopOutlined`;
  Matriz de Priorización → `OrderedListOutlined`, Programa Anual →
  `CalendarOutlined`, Auditorías → `AuditOutlined`, Hallazgos de auditoría →
  `FlagOutlined`; Empleados → `UserOutlined`, Usuarios → `UserSwitchOutlined`, Roles
  → `LockOutlined`.
- **Colapsar/expandir**: se detectó que `collapsedWidth={0}` estaba fijo siempre —
  es decir, al darle clic al botón de colapsar en escritorio el sidebar
  desaparecía por completo (ancho 0), en vez de quedar en modo "solo íconos" como es
  el comportamiento esperado de un sidebar colapsable; ese ancho 0 solo tiene sentido
  para el colapso automático en pantallas angostas (`breakpoint="lg"`, pensado para
  ocultarlo del todo en móvil). Se agregó el estado `esMovil` (con
  `onBreakpoint={setEsMovil}`) para distinguir ambos casos:
  `collapsedWidth={esMovil ? 0 : 80}` — en escritorio ahora sí queda una franja de
  80px con solo los íconos (y tooltips nativos de antd al pasar el mouse); en móvil
  se sigue ocultando del todo como antes.
- **Submenús desplegados**: además de los íconos nuevos, se agregó el token
  `darkPopupBg: BRAND.tealDark` en `ThemeRoot.tsx` para que el submenú flotante que
  aparece cuando el sidebar está en modo solo-íconos (80px) combine con la marca en
  vez de usar el gris oscuro por defecto del algoritmo dark de antd.

Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/shared` sin advertencias
nuevas. No se hizo verificación visual en navegador.

### Cuarta pasada — ancho del sidebar (etiquetas truncadas)

El usuario reportó (con capturas) que varias etiquetas del menú no se alcanzaban a
leer completas: el ítem padre "Seguimiento Anexo A" se veía como "Seguimiento An."
y, al expandirlo, sus hijos como "Organizacio" en vez de "Organizacionales"; lo
mismo le pasaba a "Gestión de Usuarios". Causa: el `Sider` no tenía un `width`
explícito, así que usaba el default de antd (200px), insuficiente para esos textos
más largos sumados al ícono, el margen del ítem y la flecha de expandir/colapsar
submenú — y los hijos pierden aún más espacio por la indentación extra del nivel.

Ajustes en `frontend/src/shared/layout/Shell.tsx` y
`frontend/src/shared/theme/ThemeRoot.tsx`:
- `Sider`: `width={248}` (antes 200, implícito).
- Tokens de `Menu`: `itemMarginInline` 10→8, `iconSize` 17→16,
  `iconMarginInlineEnd` 12→10 — para recuperar unos px adicionales de espacio para
  el texto sin que los íconos se vean demasiado pequeños.

Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/shared` sin advertencias
nuevas; HMR aplicado sin errores. No se hizo verificación visual en navegador.

## 21. Empleados: conteo visible y marcar inactivo desde la tabla (2026-12-18, a pedido del usuario)

El usuario pidió, viendo la página de Empleados: (a) mostrar la cantidad de
empleados en la parte superior, y (b) poder marcar cuando un empleado ya no está en
la entidad. El modelo `accounts.Empleado` ya tenía el campo `activo` (booleano,
default `True`) desde antes, y el formulario de edición (`EmpleadoFormModal.tsx`) ya
permitía cambiarlo — pero requería abrir "Editar" cada vez, y la cantidad total
nunca se mostraba (solo aparecía un "X de Y" al filtrar por texto).

Cambios, solo en `frontend/src/features/accounts/pages/EmpleadosPage.tsx` (sin
cambios de backend, el campo y el endpoint ya existían):
- Título de la tarjeta ahora muestra siempre `Tag`s con el total de empleados y,
  si hay alguno, la cantidad de inactivos (`{empleados.length} en total` / `{N}
  inactivo(s)`).
- La columna "Activo" pasó de un `Tag` de solo lectura a un `Switch` interactivo
  (visible solo con permiso `accounts.change_empleado`; sin el permiso se sigue
  viendo el `Tag` como antes). Al cambiarlo pide confirmación con `Popconfirm`
  (con una nota de que el empleado sigue apareciendo en registros existentes, solo
  deja de poder elegirse en asignaciones nuevas) y guarda con una nueva mutación
  `cambiarActivoMutation` que reutiliza `actualizarEmpleado` (el mismo endpoint PUT
  que ya usaba el formulario de edición, reenviando nombre/cargo/correo actuales
  más el `activo` invertido).

Nota para una posible siguiente iteración (no se hizo ahora, para no ampliar el
alcance sin pedirlo): ningún selector de empleados en el resto del aplicativo
(`opcionesEmpleados` en Riesgos, Auditorías, Documentos, Revisión por la Dirección,
Seguimiento Anexo A, Incidentes) filtra por `activo` — es decir, un empleado
marcado inactivo todavía aparece como opción al asignar responsable/revisor en
esas pantallas. Si se quiere que un empleado inactivo deje de ofrecerse como
opción nueva (manteniendo las asignaciones ya existentes), habría que agregar ese
filtro en cada uno de esos componentes.

Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/features/accounts` sin
advertencias nuevas (mismo patrón preexistente de `exhaustive-deps` en `useMemo`);
HMR aplicado sin errores. No se hizo verificación visual en navegador.

### Segunda parte: ya no ofrecer empleados inactivos en asignaciones nuevas

Confirmado por el usuario como seguimiento directo de lo anterior. Se creó
`frontend/src/shared/utils/opcionesEmpleados.ts` con un helper
`construirOpcionesEmpleados(empleados, idsAsignados)` que arma las opciones de un
`<Select>` de empleados excluyendo a los marcados `activo: false`, pero
**conservando** a cualquiera que ya esté asignado en el registro que se está
editando (para no "perder" una asignación existente solo porque esa persona ya no
está activa — el usuario solo pidió dejar de ofrecerlos en asignaciones *nuevas*).

Se reemplazó el `.map()` manual que construía `opcionesEmpleados` por este helper
en los 10 componentes que tienen selectores de Empleado, pasando como
`idsAsignados` los campos de persona ya existentes en el registro editado (así,
si por ejemplo el auditor líder de una auditoría ya cerrada fue marcado inactivo
después, su nombre no desaparece del formulario):

- `riesgos/components/RiesgoFormModal.tsx` — `propietarios_riesgo`
- `riesgos/components/TratamientoFormModal.tsx` — `responsables`
- `auditorias/components/SeguimientoFormModal.tsx` — `responsables`
- `documentos/components/DocumentoFormModal.tsx` — `propietarios` + `aprobadores`
- `incidentes/components/IncidenteFormModal.tsx` — `responsable` + `registrado_por`
- `seguimientoAnexoA/components/RevisionAnexoAFormModal.tsx` — `revisor` +
  `responsable`
- `seguimientoAnexoA/components/RevisionPersonasFormModal.tsx` — `revisor` +
  `responsable_talento_humano` + `responsable_tecnologia`
- `revisionDireccion/components/NuevaRevisionDireccionModal.tsx` — sin ids previos
  (siempre es un registro nuevo)
- `revisionDireccion/components/DetalleRevisionDireccionDrawer.tsx` — `preside` +
  `asistentes` (el selector de responsable del formulario de "agregar compromiso"
  reutiliza la misma lista ya filtrada; no hace falta preservar nada ahí porque
  siempre crea un compromiso nuevo)
- `auditoriaInterna/components/AuditoriaDetalleDrawer.tsx` — `auditor_lider` +
  `equipo_auditor` + `aprobado_por` (el selector de auditor de "agregar sesión" usa
  la misma lista filtrada, por la misma razón que el compromiso de arriba)

No se tocó el backend: el campo `Empleado.activo` y el endpoint `/empleados/` ya
existían.

Verificado: `npx tsc --noEmit -p .` limpio en todo el proyecto; `npx oxlint` sobre
los 7 directorios de features tocados sin advertencias nuevas (mismos
`exhaustive-deps` preexistentes); HMR aplicado sin errores en los 9 archivos
editados. No se hizo verificación visual en navegador.

### Tercera parte: fecha de inactivación

El usuario pidió poder registrar (o indicar manualmente) la fecha en la que un
empleado dejó de estar activo en la entidad, en vez de solo guardar el booleano
`activo`.

Backend:
- `backend/apps/accounts/models.py`: se agregó `Empleado.fecha_inactivo`
  (`DateField`, `null=True, blank=True`, `db_column='fechaInactivo'`). Migración
  `0009_empleado_fecha_inactivo` generada y aplicada contra la base real en Docker.
- `backend/apps/accounts/serializers.py` (`EmpleadoSerializer`): se agregó el campo
  a `fields` y un `validate()` que mantiene la consistencia sin depender de que el
  frontend lo calcule bien: si `activo=True`, fuerza `fecha_inactivo=None`
  (limpia cualquier fecha vieja); si `activo=False` y no llegó una fecha explícita
  (ni ya tenía una guardada), la completa con la fecha de hoy
  (`timezone.localdate()`). Si el cliente sí manda una fecha específica junto con
  `activo=False`, esa fecha explícita se respeta tal cual (así se puede "colocarla
  al momento de realizar la inactividad", como pidió el usuario, incluso con una
  fecha distinta a hoy).
- Se reinició `waitress-serve.exe` (cambio de backend, no recarga solo) y se
  verificó con `curl` que `/api/v1/empleados/` sigue respondiendo (401 sin token,
  como se espera).

Frontend:
- `frontend/src/features/accounts/types.ts`: `Empleado.fecha_inactivo: string |
  null` y `EmpleadoInput.fecha_inactivo?: string | null`.
- `frontend/src/features/accounts/components/EmpleadoFormModal.tsx`: cuando el
  radio "¿Activo en la organización?" está en "No", aparece un `DatePicker`
  adicional ("Fecha de inactivación", con nota de que si se deja vacía se registra
  la de hoy); se oculta cuando está en "Sí" (el valor se limpia en el backend de
  todas formas).
- `frontend/src/features/accounts/pages/EmpleadosPage.tsx`: el switch rápido de la
  columna "Activo en la entidad" ahora, al desactivar, abre un modal pidiendo la
  fecha de inactivación (prellenada con hoy) en vez de solo pedir confirmación;
  al reactivar sigue siendo un `Popconfirm` simple (sin fecha, ya que el backend
  la limpia solo). Se agregó una columna nueva "Fecha de inactivación" en la
  tabla.

Verificado: `npx tsc --noEmit -p .` limpio; `npx oxlint src/features/accounts` sin
advertencias nuevas (mismos `exhaustive-deps` preexistentes); migración aplicada
sin error; backend reiniciado y respondiendo. No se hizo verificación visual en
navegador.
