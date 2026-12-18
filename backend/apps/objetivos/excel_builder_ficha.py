"""Genera la Ficha Técnica de Planificación de Objetivos del SGSI (FO-860-16) como un
.xlsx real, rellenando la plantilla institucional oficial con los `Objetivo` actuales
— mismo criterio que las matrices de Riesgos/Incidentes/Indicadores: se regenera en
caliente en cada descarga, no hay archivo "congelado" que se desactualice.

A diferencia de esas matrices (una tabla con muchas filas iguales), esta plantilla
trae una hoja completa por objetivo ('Objetivo 1'..'Objetivo 5'), cada una con su
propia cantidad de filas de actividades pre-armadas. Por eso aquí NO se insertan
filas nuevas cuando un objetivo tiene más actividades que las pre-armadas en su hoja
(insertar filas en openpyxl no reubica los merges existentes y desalinearía la
plantilla): en ese caso las actividades sobrantes se agregan, concatenadas, dentro de
la última fila disponible.

Si hay más objetivos que hojas de plantilla, se clona la última hoja (con
`copy_worksheet`, que sí preserva los merges) para cada objetivo adicional. Si hay
menos, se eliminan las hojas que sobren.

El bloque trimestral "PERIODO" de cada hoja (Actividades realizadas/planificadas/%
de avance, para un año elegido) sí se calcula, con una convención fija de a qué
trimestre(s) le toca a cada periodicidad (ver `TRIMESTRES_POR_PERIODICIDAD`): Mensual
y Trimestral aplican en los 4 trimestres; Semestral solo en los trimestres de cierre
de cada semestre (Q2 y Q4); Anual (o sin periodicidad definida) solo en el de cierre
de año (Q4). La fila "Meta" de ese bloque no se toca — no existe ningún valor de
respaldo para ella en el modelo, queda para llenado manual.
"""
import calendar
import io
import re
from datetime import date
from pathlib import Path

import openpyxl
from django.utils import timezone

from .models import ActividadObjetivo, Objetivo

RUTA_TEMPLATE = (
    Path(__file__).resolve().parent / 'excel_templates'
    / 'FO-860-16 FICHA TECNICA DE PLANIFICACION DE OBJETIVOS DEL SGSI.xlsx'
)

FILA_INICIO_ACTIVIDADES = 17

# Fila donde empieza el bloque "PERIODO" en cada hoja de la plantilla original — define
# cuántas filas de actividades trae pre-armadas cada una (fila_periodo - 17), y a
# partir de dónde se escribe el avance trimestral (ver _escribir_avance_trimestral).
FILA_PERIODO_POR_HOJA = {
    'Objetivo 1': 23,
    'Objetivo 2': 25,
    'Objetivo 3': 22,
    'Objetivo 4': 21,
    'Objetivo 5': 21,
}

# A qué trimestre(s) del año le corresponde cada periodicidad (ver docstring del
# módulo). '' = sin periodicidad definida, tratada como Anual (mismo criterio que
# `apps.core.periodicidad`).
TRIMESTRES_POR_PERIODICIDAD = {
    'MENSUAL': (1, 2, 3, 4),
    'TRIMESTRAL': (1, 2, 3, 4),
    'SEMESTRAL': (2, 4),
    'ANUAL': (4,),
    '': (4,),
}

# Columna (B/D/F/H) donde empieza el merge de cada trimestre en el bloque "PERIODO".
COLUMNA_POR_TRIMESTRE = {1: 2, 2: 4, 3: 6, 4: 8}
NOMBRE_TRIMESTRE = {1: 'Primer', 2: 'Segundo', 3: 'Tercer', 4: 'Cuarto'}


def _nombre_estado_ejecucion(actividad):
    """`estado_ejecucion` es una propiedad calculada (no un campo con choices), así que
    no tiene un `get_FOO_display()` generado por Django — hay que resolver la
    etiqueta a mano contra el enum."""
    return ActividadObjetivo.EstadoEjecucion(actividad.estado_ejecucion).label


def _escribir_info_general(ws, objetivo):
    ws['C5'] = objetivo.objetivo
    ws['C6'] = objetivo.componente_politica
    ws['C7'] = ', '.join(p.nombre for p in objetivo.procesos_asociados.all())
    ws['C10'] = objetivo.responsables_seguimiento
    ws['C11'] = objetivo.indicador_desempeno
    ws['C13'] = objetivo.meta_indicador


def _escribir_fila_actividad(ws, fila, actividad):
    ws.cell(row=fila, column=1, value=actividad.actividad)  # A (A:E)
    ws.cell(row=fila, column=6, value=actividad.responsables)  # F (F:G)
    ws.cell(row=fila, column=8, value=actividad.recursos)  # H
    ws.cell(row=fila, column=9, value=actividad.get_periodo_display() or 'No definido')  # I
    ws.cell(row=fila, column=10, value=_nombre_estado_ejecucion(actividad))  # J


def _agregar_actividades_a_fila(ws, fila, actividades_sobrantes):
    columnas = {'actividad': 1, 'responsables': 6, 'recursos': 8, 'periodo': 9, 'estado': 10}
    acumulado = {clave: ws.cell(row=fila, column=col).value or '' for clave, col in columnas.items()}
    for actividad in actividades_sobrantes:
        valores = {
            'actividad': actividad.actividad,
            'responsables': actividad.responsables,
            'recursos': actividad.recursos,
            'periodo': actividad.get_periodo_display() or 'No definido',
            'estado': _nombre_estado_ejecucion(actividad),
        }
        for clave, valor in valores.items():
            acumulado[clave] = f'{acumulado[clave]}\n{valor}' if acumulado[clave] else valor
    for clave, col in columnas.items():
        ws.cell(row=fila, column=col, value=acumulado[clave])


def _escribir_actividades(ws, num_slots, actividades):
    visibles = actividades[:num_slots]
    sobrantes = actividades[num_slots:]
    for indice, actividad in enumerate(visibles):
        _escribir_fila_actividad(ws, FILA_INICIO_ACTIVIDADES + indice, actividad)
    if sobrantes and visibles:
        fila_ultima = FILA_INICIO_ACTIVIDADES + len(visibles) - 1
        _agregar_actividades_a_fila(ws, fila_ultima, sobrantes)


def _fin_de_trimestre(anio, trimestre):
    mes = trimestre * 3
    ultimo_dia = calendar.monthrange(anio, mes)[1]
    return date(anio, mes, ultimo_dia)


_REGEX_PERIODO_MENSUAL = re.compile(r'^(\d{4})-(\d{2})$')
_REGEX_PERIODO_TRIMESTRAL = re.compile(r'^(\d{4})-T(\d)$')
_REGEX_PERIODO_SEMESTRAL = re.compile(r'^(\d{4})-S(\d)$')
_REGEX_PERIODO_ANUAL = re.compile(r'^(\d{4})$')


def _anio_trimestre_de_periodo(periodicidad, periodo):
    """A qué (año, trimestre) corresponde el `periodo` de un seguimiento, según el
    mismo formato que genera `apps.core.periodicidad.formatear_periodo`. None si no
    se puede interpretar (dato inconsistente)."""
    if periodicidad == 'MENSUAL':
        coincidencia = _REGEX_PERIODO_MENSUAL.match(periodo or '')
        if not coincidencia:
            return None
        anio, mes = int(coincidencia.group(1)), int(coincidencia.group(2))
        return anio, (mes - 1) // 3 + 1
    if periodicidad == 'TRIMESTRAL':
        coincidencia = _REGEX_PERIODO_TRIMESTRAL.match(periodo or '')
        if not coincidencia:
            return None
        return int(coincidencia.group(1)), int(coincidencia.group(2))
    if periodicidad == 'SEMESTRAL':
        coincidencia = _REGEX_PERIODO_SEMESTRAL.match(periodo or '')
        if not coincidencia:
            return None
        anio, semestre = int(coincidencia.group(1)), int(coincidencia.group(2))
        return anio, 2 if semestre == 1 else 4
    coincidencia = _REGEX_PERIODO_ANUAL.match(periodo or '')
    if not coincidencia:
        return None
    return int(coincidencia.group(1)), 4


def _calcular_avance_trimestral(objetivo, anio):
    """Para cada trimestre (1..4) del año dado: `planificadas` = cuántas actividades
    del objetivo le correspondían ese trimestre según `TRIMESTRES_POR_PERIODICIDAD`;
    `realizadas` = cuántas de esas ya tienen, para ese trimestre, al menos un
    seguimiento completado (con soporte cargado).

    Una actividad creada después del cierre de un trimestre no se le exige ese
    trimestre (mismo criterio que `ActividadObjetivo.periodos_pendientes`) — salvo
    que de todas formas ya tenga un seguimiento registrado para ese trimestre (dato
    cargado adelantado o retroactivo): en ese caso si cuenta, igual que se corrigió
    para `seguimiento_periodo_actual` — no tiene sentido ignorar una medición ya
    hecha solo porque el registro de la actividad en el sistema es más reciente que
    el periodo que describe."""
    planificadas = {1: 0, 2: 0, 3: 0, 4: 0}
    realizadas = {1: 0, 2: 0, 3: 0, 4: 0}
    for actividad in objetivo.actividades.all():
        seguimientos_por_trimestre = {}
        for seguimiento in actividad.seguimientos.all():
            clave = _anio_trimestre_de_periodo(actividad.periodo, seguimiento.periodo)
            if clave is not None:
                seguimientos_por_trimestre.setdefault(clave, []).append(seguimiento)
        for trimestre in TRIMESTRES_POR_PERIODICIDAD.get(actividad.periodo, (4,)):
            seguimientos_trimestre = seguimientos_por_trimestre.get((anio, trimestre), [])
            ya_existia = _fin_de_trimestre(anio, trimestre) >= actividad.creado_en.date()
            if not ya_existia and not seguimientos_trimestre:
                continue
            planificadas[trimestre] += 1
            if any(
                s.estado == ActividadObjetivo.EstadoEjecucion.COMPLETADA for s in seguimientos_trimestre
            ):
                realizadas[trimestre] += 1
    return planificadas, realizadas


def _escribir_avance_trimestral(ws, fila_periodo, anio, planificadas, realizadas):
    for trimestre, columna in COLUMNA_POR_TRIMESTRE.items():
        ws.cell(row=fila_periodo, column=columna, value=f'{NOMBRE_TRIMESTRE[trimestre]} trimestre {anio}')
        ws.cell(row=fila_periodo + 1, column=columna, value=realizadas[trimestre])
        ws.cell(row=fila_periodo + 2, column=columna, value=planificadas[trimestre])
        total_planificadas = planificadas[trimestre]
        avance = round(realizadas[trimestre] / total_planificadas * 100, 1) if total_planificadas else None
        ws.cell(row=fila_periodo + 3, column=columna, value=f'{avance}%' if avance is not None else '—')
        # fila_periodo + 4 ("Meta") no se toca: sin valor de respaldo, llenado manual.


def generar_ficha_objetivos_xlsx(objetivos_ids=None, anio=None):
    """Devuelve un BytesIO con el .xlsx de la ficha técnica, listo para servir como
    descarga. `objetivos_ids`: ids de Objetivo a incluir; sin ninguno, se exportan
    todos (una hoja por cada uno). `anio`: año sobre el que se calcula el avance
    trimestral; sin indicar, el año actual."""
    wb = openpyxl.load_workbook(str(RUTA_TEMPLATE))
    anio = anio or timezone.localdate().year

    queryset = Objetivo.objects.prefetch_related('procesos_asociados', 'actividades').order_by('id')
    objetivos = list(queryset)
    if objetivos_ids:
        ids = {int(i) for i in objetivos_ids}
        objetivos = [o for o in objetivos if o.id in ids]

    filas_periodo = dict(FILA_PERIODO_POR_HOJA)
    cantidad_hojas = max(len(objetivos), 1)
    fila_periodo_ultima_plantilla = filas_periodo[wb.sheetnames[-1]]

    while len(wb.sheetnames) < cantidad_hojas:
        nueva = wb.copy_worksheet(wb[wb.sheetnames[-1]])
        nueva.title = f'Objetivo {len(wb.sheetnames)}'
        filas_periodo[nueva.title] = fila_periodo_ultima_plantilla

    for nombre_hoja in wb.sheetnames[cantidad_hojas:]:
        del wb[nombre_hoja]

    for objetivo, nombre_hoja in zip(objetivos, wb.sheetnames):
        ws = wb[nombre_hoja]
        fila_periodo = filas_periodo[nombre_hoja]
        num_slots = fila_periodo - FILA_INICIO_ACTIVIDADES
        _escribir_info_general(ws, objetivo)
        _escribir_actividades(ws, num_slots, list(objetivo.actividades.all()))
        planificadas, realizadas = _calcular_avance_trimestral(objetivo, anio)
        _escribir_avance_trimestral(ws, fila_periodo, anio, planificadas, realizadas)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
