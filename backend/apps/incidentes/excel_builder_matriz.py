"""Genera la Matriz de Incidentes y Eventos de Seguridad de la Información (MT-860-09)
como un .xlsx real, rellenando la plantilla institucional oficial
(excel_templates/MT-860-09-Matriz de incidentes V 1.0.xlsx) con los `Incidente`
actuales — mismo criterio que ya se usa para la Matriz de Riesgos Por Activo: se
regenera en caliente en cada descarga, no hay archivo "congelado" que se desactualice.

La plantilla trae pre-armadas 9 filas de datos (6 a 14), cada una con la celda C:D ya
combinada (fecha) y su propio estilo por columna. Si hay más de 9 incidentes, se clona
el estilo y la combinación C:D de la fila 14 para cada fila adicional (mismo patrón que
`_copiar_estilo_fila` en riesgos/excel_builder_matriz.py)."""
import io
from copy import copy
from pathlib import Path

import openpyxl

from .models import Incidente

RUTA_TEMPLATE = (
    Path(__file__).resolve().parent / 'excel_templates' / 'MT-860-09-Matriz de incidentes V 1.0.xlsx'
)

HOJA = 'Matriz de accidentes y eventos'
FILA_INICIO = 6
FILAS_PREARMADAS = 9  # filas 6..14
COLUMNAS = range(2, 12)  # B..K


def _copiar_estilo_fila(ws, fila_origen, fila_destino):
    if fila_origen in ws.row_dimensions:
        ws.row_dimensions[fila_destino].height = ws.row_dimensions[fila_origen].height
    for col in COLUMNAS:
        co = ws.cell(row=fila_origen, column=col)
        cd = ws.cell(row=fila_destino, column=col)
        cd.font = copy(co.font)
        cd.fill = copy(co.fill)
        cd.border = copy(co.border)
        cd.alignment = copy(co.alignment)
        cd.number_format = co.number_format


def _escribir_fila(ws, fila, incidente):
    ws.cell(row=fila, column=2, value=incidente.codigo)  # B
    celda_fecha = ws.cell(row=fila, column=3, value=incidente.fecha)  # C (combinada con D)
    celda_fecha.number_format = 'DD/MM/YYYY'
    celda_hora = ws.cell(row=fila, column=5, value=incidente.hora)  # E
    celda_hora.number_format = 'HH:MM'
    ws.cell(row=fila, column=6, value=incidente.nombre_evento)  # F
    ws.cell(row=fila, column=7, value=incidente.descripcion)  # G
    ws.cell(row=fila, column=8, value=incidente.get_tipo_display())  # H
    ws.cell(row=fila, column=9, value=incidente.fuente)  # I
    ws.cell(row=fila, column=10, value=incidente.responsable.nombre_completo)  # J
    ws.cell(row=fila, column=11, value=incidente.registrado_por.nombre_completo)  # K


def generar_matriz_incidentes_xlsx(tipos=None):
    """Devuelve un BytesIO con el .xlsx de la matriz, listo para servir como descarga.

    `tipos`: valores de Incidente.Tipo ('EVENTO'/'INCIDENTE'). Opcional; sin ninguno,
    se exporta todo."""
    wb = openpyxl.load_workbook(str(RUTA_TEMPLATE))
    ws = wb[HOJA]

    queryset = Incidente.objects.select_related('responsable', 'registrado_por').order_by('fecha', 'hora')

    incidentes = list(queryset)
    if tipos:
        incidentes = [i for i in incidentes if i.tipo in tipos]

    filas_extra = max(0, len(incidentes) - FILAS_PREARMADAS)
    if filas_extra:
        fila_plantilla_extra = FILA_INICIO + FILAS_PREARMADAS - 1  # fila 14
        for i in range(filas_extra):
            fila_nueva = FILA_INICIO + FILAS_PREARMADAS + i
            _copiar_estilo_fila(ws, fila_plantilla_extra, fila_nueva)
            ws.merge_cells(start_row=fila_nueva, start_column=3, end_row=fila_nueva, end_column=4)

    for indice, incidente in enumerate(incidentes):
        _escribir_fila(ws, FILA_INICIO + indice, incidente)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
