"""Genera la Matriz de Indicadores del SGSI (MT-440-16/FO-440-16) como un .xlsx real,
rellenando la plantilla institucional oficial
(excel_templates/MT-440-16-Matriz de Indicadores del SGSI V 1.0.xlsx) con los
`Indicador` actuales — mismo criterio que ya se usa para las matrices de Riesgos e
Incidentes: se regenera en caliente en cada descarga, no hay archivo "congelado" que
se desactualice.

La plantilla trae pre-armadas 11 filas de datos (8 a 18), sin merges propios por fila
(a diferencia de Riesgos/Incidentes, que sí combinan celdas en cada fila). Si hay más
de 11 indicadores, se clona el estilo de la fila 18 para cada fila adicional."""
import io
from copy import copy
from pathlib import Path

import openpyxl

from .models import Indicador

RUTA_TEMPLATE = (
    Path(__file__).resolve().parent / 'excel_templates' / 'MT-440-16-Matriz de Indicadores del SGSI V 1.0.xlsx'
)

HOJA = 'Matriz de Indicadores SGSI'
FILA_INICIO = 8
FILAS_PREARMADAS = 11  # filas 8..18
COLUMNAS = range(2, 16)  # B..O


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


def _escribir_fila(ws, fila, indicador):
    ws.cell(row=fila, column=2, value=indicador.codigo)  # B
    ws.cell(row=fila, column=3, value=indicador.get_tipo_display())  # C
    ws.cell(row=fila, column=4, value=indicador.nombre)  # D
    ws.cell(row=fila, column=5, value=indicador.objetivo)  # E
    ws.cell(row=fila, column=6, value=indicador.unidad_medida)  # F
    ws.cell(row=fila, column=7, value=indicador.descripcion)  # G
    ws.cell(row=fila, column=8, value=indicador.formula)  # H
    ws.cell(row=fila, column=9, value=indicador.get_frecuencia_display())  # I
    ws.cell(row=fila, column=10, value=indicador.responsable_medicion)  # J
    ws.cell(row=fila, column=11, value=indicador.meta)  # K
    ws.cell(row=fila, column=12, value=indicador.fuente_datos)  # L
    ws.cell(row=fila, column=13, value=indicador.responsable_analisis)  # M
    ws.cell(row=fila, column=14, value=indicador.analisis)  # N
    ws.cell(row=fila, column=15, value=indicador.accion)  # O


def generar_matriz_indicadores_xlsx(tipos=None, frecuencias=None):
    """Devuelve un BytesIO con el .xlsx de la matriz, listo para servir como descarga.

    `tipos`: valores de Indicador.Tipo. `frecuencias`: valores de Indicador.Frecuencia.
    Ambos son opcionales; sin ninguno, se exporta todo."""
    wb = openpyxl.load_workbook(str(RUTA_TEMPLATE))
    ws = wb[HOJA]

    queryset = Indicador.objects.order_by('codigo')

    indicadores = list(queryset)
    if tipos:
        indicadores = [i for i in indicadores if i.tipo in tipos]
    if frecuencias:
        indicadores = [i for i in indicadores if i.frecuencia in frecuencias]

    filas_extra = max(0, len(indicadores) - FILAS_PREARMADAS)
    if filas_extra:
        fila_plantilla_extra = FILA_INICIO + FILAS_PREARMADAS - 1  # fila 18
        for i in range(filas_extra):
            fila_nueva = FILA_INICIO + FILAS_PREARMADAS + i
            _copiar_estilo_fila(ws, fila_plantilla_extra, fila_nueva)

    for indice, indicador in enumerate(indicadores):
        _escribir_fila(ws, FILA_INICIO + indice, indicador)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
