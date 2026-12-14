from django.utils import timezone

# Duración de un periodo, en meses, según la frecuencia/periodicidad. Una frecuencia
# desconocida o vacía (ej. ActividadObjetivo.periodo = '' cuando no se definió
# periodicidad) se trata como Anual: una sola ocurrencia por año.
DURACION_MESES = {
    'MENSUAL': 1,
    'TRIMESTRAL': 3,
    'SEMESTRAL': 6,
    'ANUAL': 12,
}


def formatear_periodo(frecuencia, anio, mes):
    """Da formato de periodo a un (año, mes), según la frecuencia.

    Debe seguir exactamente el mismo formato que `construirPeriodo` en
    frontend/src/features/indicadores/periodos.ts y
    frontend/src/features/objetivos/periodos.ts (ej. '2026-04', '2026-T3', '2026-S1', '2026').
    """
    if frecuencia == 'MENSUAL':
        return f'{anio}-{mes:02d}'
    if frecuencia == 'TRIMESTRAL':
        return f'{anio}-T{(mes - 1) // 3 + 1}'
    if frecuencia == 'SEMESTRAL':
        return f'{anio}-S{1 if mes <= 6 else 2}'
    return str(anio)


def calcular_periodo_actual(frecuencia):
    """Periodo cuya carga se exige a día de hoy, dando un mes de gracia tras completarse.

    No es el periodo en curso (que ni siquiera ha terminado), sino el último periodo
    completado cuyo plazo de gracia (1 mes después de terminar) ya venció. Mientras un
    periodo recién completado esté dentro de su mes de gracia, sigue exigiéndose el
    periodo anterior a ese.

    Compartido entre Indicador (indicadores.frecuencia) y ActividadObjetivo
    (objetivos.periodo) — mismo criterio de "seguimiento al día" en ambos módulos.
    """
    hoy = timezone.localdate()
    duracion_meses = DURACION_MESES.get(frecuencia, 12)
    indice_mes_actual = hoy.year * 12 + (hoy.month - 1)
    indice_objetivo = indice_mes_actual - duracion_meses - 1
    anio_objetivo, mes_objetivo = divmod(indice_objetivo, 12)
    return formatear_periodo(frecuencia, anio_objetivo, mes_objetivo + 1)


def calcular_periodos_exigidos(frecuencia, fecha_inicio):
    """Lista ordenada de todos los periodos exigidos desde `fecha_inicio` (normalmente
    la fecha de creación del indicador/actividad) hasta el `periodo_actual` (según
    `calcular_periodo_actual`), ambos incluidos.

    Se usa para detectar un backlog de periodos atrasados (ej. varios semestres
    seguidos sin seguimiento), no solo el más reciente.
    """
    hoy = timezone.localdate()
    duracion_meses = DURACION_MESES.get(frecuencia, 12)
    indice_mes_actual = hoy.year * 12 + (hoy.month - 1)
    indice_objetivo = indice_mes_actual - duracion_meses - 1
    if indice_objetivo < 0:
        return []
    ordinal_actual = indice_objetivo // duracion_meses

    indice_inicio = fecha_inicio.year * 12 + (fecha_inicio.month - 1)
    ordinal_inicio = indice_inicio // duracion_meses

    periodos = []
    for ordinal in range(ordinal_inicio, ordinal_actual + 1):
        indice_periodo = ordinal * duracion_meses
        anio_periodo, mes_periodo = divmod(indice_periodo, 12)
        periodos.append(formatear_periodo(frecuencia, anio_periodo, mes_periodo + 1))
    return periodos
