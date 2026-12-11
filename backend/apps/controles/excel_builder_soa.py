# -*- coding: utf-8 -*-
"""Genera la Declaración de Aplicabilidad (SOA, FO-860-08) como un .xlsx real,
rellenando la plantilla institucional oficial (excel_templates/MT-860-08-Matriz
Declaracion de Aplicabilidad NTC ISO IEC 27001  V 2.0.xlsx — copia exacta del formato
que el usuario aportó) con los 93 `AplicabilidadControl` actuales — mismo criterio que
ya se usó para el Listado Maestro de Documentos y la Matriz de Riesgos: se regenera en
caliente en cada descarga, no hay archivo "congelado" que se desactualice.

A diferencia de esos otros builders, acá no hace falta clonar filas: el catálogo de
`Control` es fijo (sembrado por migración, no editable en operación) y la plantilla ya
trae exactamente 93 filas de datos pre-armadas, una por control, agrupadas en 4
bloques con su propia fila de encabezado de categoría — igual agrupación que
`ControlesPage.tsx` (mismos 4 textos de `ENCABEZADO_CATEGORIA`). Basta con recorrer los
controles en el mismo orden numérico que usa esa página (`compararPorCodigo`, no el
orden alfabético de `Control.Meta.ordering`) y escribir cada uno en su fila fija."""
import io
from pathlib import Path

import openpyxl

from .models import AplicabilidadControl, Control

RUTA_TEMPLATE = (
    Path(__file__).resolve().parent
    / 'excel_templates'
    / 'MT-860-08-Matriz Declaracion de Aplicabilidad NTC ISO IEC 27001  V 2.0.xlsx'
)

HOJA = 'ISO IEC 27001'

ENCABEZADO_CATEGORIA = {
    Control.Categoria.ORGANIZACIONAL: '5. CONTROLES ORGANIZACIONALES',
    Control.Categoria.PERSONAS: '6. CONTROLES DE PERSONAS',
    Control.Categoria.FISICO: '7. CONTROLES FÍSICOS',
    Control.Categoria.TECNOLOGICO: '8. CONTROLES TECNOLÓGICOS',
}

# (fila del encabezado de categoría, primera fila de datos) por categoría, tal como
# vienen pre-armadas en la plantilla — ver inspección en ESTADO_PROYECTO.md.
BLOQUES = [
    (Control.Categoria.ORGANIZACIONAL, 7, 8),
    (Control.Categoria.PERSONAS, 45, 46),
    (Control.Categoria.FISICO, 54, 55),
    (Control.Categoria.TECNOLOGICO, 69, 70),
]

NOMBRE_ESTADO = dict(AplicabilidadControl.EstadoImplementacion.choices)


def _partes_codigo(codigo):
    mayor, _, menor = codigo.partition('.')
    try:
        return int(mayor), int(menor)
    except ValueError:
        return 0, 0


def _escribir_fila(ws, fila, aplicabilidad):
    control = aplicabilidad.control
    ws.cell(row=fila, column=2, value=control.codigo)  # B
    ws.cell(row=fila, column=3, value=control.nombre)  # C (combinada con D)
    ws.cell(row=fila, column=5, value=control.descripcion)  # E
    ws.cell(row=fila, column=6, value='Sí' if aplicabilidad.aplica else 'No')  # F
    ws.cell(row=fila, column=7, value=NOMBRE_ESTADO[aplicabilidad.estado_implementacion])  # G
    ws.cell(row=fila, column=8, value=aplicabilidad.justificacion)  # H
    ws.cell(row=fila, column=9, value=aplicabilidad.referencia_documento)  # I
    ws.cell(row=fila, column=10, value=aplicabilidad.observaciones)  # J


def generar_soa_xlsx():
    """Devuelve un BytesIO con el .xlsx de la Declaración de Aplicabilidad, listo para
    servir como descarga. Siempre exporta el universo completo de controles: a
    diferencia de la Matriz de Riesgos, acá no hay pedido de filtros."""
    wb = openpyxl.load_workbook(str(RUTA_TEMPLATE))
    ws = wb[HOJA]

    por_control = {
        a.control_id: a
        for a in AplicabilidadControl.objects.select_related('control').all()
    }

    for categoria, fila_encabezado, fila_inicio in BLOQUES:
        ws.cell(row=fila_encabezado, column=3, value=ENCABEZADO_CATEGORIA[categoria])

        controles = sorted(
            (c for c in por_control.values() if c.control.categoria == categoria),
            key=lambda a: _partes_codigo(a.control.codigo),
        )
        for indice, aplicabilidad in enumerate(controles):
            _escribir_fila(ws, fila_inicio + indice, aplicabilidad)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
