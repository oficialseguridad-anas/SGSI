"""Genera la Matriz de Riesgos Por Activo (FO-440-14) como un .xlsx real, rellenando
la plantilla institucional oficial (excel_templates/MT-440-14-Matriz de Riesgos Por
Activo V 1.0.xlsx — copia exacta del formato que el usuario aportó) con los `Riesgo`
actuales — mismo criterio que ya se usó para el Listado Maestro de Documentos y el
Informe de Auditoría Interna: se regenera en caliente en cada descarga, no hay archivo
"congelado" que se desactualice.

Una fila por Riesgo (no por Activo ni por Tratamiento): un riesgo puede afectar varios
activos (se listan todos, uno por línea, en la celda combinada B:C — igual criterio que
la columna "Activos" en RiesgosPage.tsx) y hoy siempre tiene un único TratamientoRiesgo,
pero si llegara a tener varios se usa el más reciente (mayor id) y si no tiene ninguno
las columnas de tratamiento quedan en blanco — mismo criterio de "último tratamiento"
que ya usa `ultimoTratamientoDe()` en RiesgosPage.tsx, para que el estado de
tratamiento exportado coincida siempre con el que se ve filtrado en pantalla.

Soporta filtrar por nivel de riesgo y estado de tratamiento (ver
`generar_matriz_riesgos_xlsx`) — a pedido del usuario, para no tener que descargar
siempre el universo completo.

La plantilla trae pre-armadas 25 filas de datos (6 a 30), cada una con la celda B:C ya
combinada y su propio estilo por columna. Si hay más de 25 riesgos, se clona el estilo
y la combinación B:C de la fila 30 para cada fila adicional (mismo patrón que
`_copiar_estilo_fila` en excel_builder_informe.py, pero sin bloques multi-fila: aquí
cada fila es independiente, así que no hace falta desarmar/rearmar merges existentes)."""
import io
from copy import copy
from pathlib import Path

import openpyxl

from .models import Riesgo

RUTA_TEMPLATE = (
    Path(__file__).resolve().parent / 'excel_templates' / 'MT-440-14-Matriz de Riesgos Por Activo V 1.0.xlsx'
)

HOJA = 'Evaluacion - Tratamiento'
FILA_INICIO = 6
FILAS_PREARMADAS = 25  # filas 6..30
COLUMNAS = range(2, 22)  # B..U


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


def _ultimo_tratamiento(riesgo):
    return max(riesgo.tratamientos.all(), key=lambda t: t.id, default=None)


def _ultimo_seguimiento(tratamiento):
    return max(tratamiento.seguimientos.all(), key=lambda s: s.id, default=None)


def _estado_tratamiento(riesgo):
    """Mismo criterio que la UI (ver ultimoTratamientoDe()?.estado ?? 'SIN_TRATAMIENTO'
    en RiesgosPage.tsx): el estado del último tratamiento, o 'SIN_TRATAMIENTO' si el
    riesgo todavía no tiene ninguno."""
    tratamiento = _ultimo_tratamiento(riesgo)
    return tratamiento.estado if tratamiento else 'SIN_TRATAMIENTO'


def _escribir_fila(ws, fila, riesgo):
    tratamiento = _ultimo_tratamiento(riesgo)

    ws.cell(row=fila, column=2, value='\n'.join(a.nombre for a in riesgo.activos.all()))  # B (combinada con C)
    ws.cell(row=fila, column=4, value=riesgo.amenaza.nombre)  # D
    ws.cell(row=fila, column=5, value=riesgo.impacto)  # E
    ws.cell(row=fila, column=6, value=riesgo.probabilidad)  # F
    ws.cell(row=fila, column=7, value=riesgo.riesgo_inherente)  # G
    ws.cell(row=fila, column=8, value=riesgo.nivel_de_riesgo.value)  # H
    ws.cell(row=fila, column=10, value=riesgo.descripcion)  # J
    ws.cell(row=fila, column=11, value=', '.join(c.codigo for c in riesgo.controles.all()))  # K
    ws.cell(row=fila, column=14, value='\n'.join(u.nombre_completo for u in riesgo.propietarios_riesgo.all()))  # N

    if tratamiento:
        seguimiento = _ultimo_seguimiento(tratamiento)
        ws.cell(row=fila, column=9, value=tratamiento.get_opcion_display())  # I
        ws.cell(row=fila, column=12, value=tratamiento.accion_mitigacion)  # L
        ws.cell(row=fila, column=13, value=tratamiento.recursos_necesarios)  # M
        celda_plazo = ws.cell(row=fila, column=15, value=seguimiento.plazo if seguimiento else None)  # O
        celda_plazo.number_format = 'DD/MM/YYYY'
        ws.cell(row=fila, column=16, value=seguimiento.impacto_residual if seguimiento else None)  # P
        ws.cell(row=fila, column=17, value=seguimiento.probabilidad_residual if seguimiento else None)  # Q
        ws.cell(row=fila, column=18, value=seguimiento.riesgo_residual if seguimiento else None)  # R
        nivel_residual = seguimiento.nivel_de_riesgo_residual if seguimiento else None
        ws.cell(row=fila, column=19, value=nivel_residual.value if nivel_residual else '')  # S
        ws.cell(row=fila, column=20, value=tratamiento.evidencias_esperadas)  # T
        celda_seguimiento = ws.cell(row=fila, column=21, value=seguimiento.fecha_cierre if seguimiento else None)  # U
        celda_seguimiento.number_format = 'DD/MM/YYYY'


def generar_matriz_riesgos_xlsx(niveles=None, estados=None):
    """Devuelve un BytesIO con el .xlsx de la matriz, listo para servir como descarga.

    `niveles`: valores de Riesgo.NivelDeRiesgo ('BAJO'/'MEDIO'/'ALTO'/'CRITICO').
    `estados`: valores de TratamientoRiesgo.Estado más 'SIN_TRATAMIENTO' — ver
    `_estado_tratamiento`. Ambos son opcionales; sin ninguno, se exporta todo."""
    wb = openpyxl.load_workbook(str(RUTA_TEMPLATE))
    ws = wb[HOJA]

    queryset = Riesgo.objects.select_related('amenaza').prefetch_related(
        'activos', 'controles', 'propietarios_riesgo', 'tratamientos__seguimientos'
    ).order_by('codigo')

    riesgos = list(queryset)
    if niveles:
        riesgos = [r for r in riesgos if r.nivel_de_riesgo.value in niveles]
    if estados:
        riesgos = [r for r in riesgos if _estado_tratamiento(r) in estados]

    filas_extra = max(0, len(riesgos) - FILAS_PREARMADAS)
    if filas_extra:
        fila_plantilla_extra = FILA_INICIO + FILAS_PREARMADAS - 1  # fila 30
        for i in range(filas_extra):
            fila_nueva = FILA_INICIO + FILAS_PREARMADAS + i
            _copiar_estilo_fila(ws, fila_plantilla_extra, fila_nueva)
            ws.merge_cells(start_row=fila_nueva, start_column=2, end_row=fila_nueva, end_column=3)

    for indice, riesgo in enumerate(riesgos):
        _escribir_fila(ws, FILA_INICIO + indice, riesgo)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
