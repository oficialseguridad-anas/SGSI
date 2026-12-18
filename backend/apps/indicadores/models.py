import re

from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel
from apps.core.periodicidad import calcular_periodo_actual, calcular_periodos_exigidos
from apps.core.validators import validar_extension_archivo, validar_tamano_archivo


class Indicador(TimeStampedModel):
    """Catálogo de indicadores de desempeño del SGSI (ISO/IEC 27001:2022, cláusula 9.1)."""

    class Tipo(models.TextChoices):
        EFICACIA = 'EFICACIA', 'Eficacia'
        CULTURA_RESULTADO = 'CULTURA_RESULTADO', 'Cultura / Resultado'
        PREVENTIVO_OPERATIVO = 'PREVENTIVO_OPERATIVO', 'Preventivo / Operativo'
        CONTINUIDAD_OPERATIVO = 'CONTINUIDAD_OPERATIVO', 'Continuidad / Operativo'

    class Frecuencia(models.TextChoices):
        MENSUAL = 'MENSUAL', 'Mensual'
        TRIMESTRAL = 'TRIMESTRAL', 'Trimestral'
        SEMESTRAL = 'SEMESTRAL', 'Semestral'
        ANUAL = 'ANUAL', 'Anual'

    codigo = models.CharField(max_length=10, unique=True, verbose_name='ID Indicador')
    tipo = models.CharField(max_length=25, choices=Tipo.choices, verbose_name='Tipo de indicador')
    nombre = models.CharField(max_length=200)
    objetivo = models.TextField(blank=True)
    unidad_medida = models.CharField(
        max_length=150, blank=True, verbose_name='Unidad de medida del indicador', db_column='unidadMedida'
    )
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    formula = models.TextField(blank=True, verbose_name='Fórmula')
    frecuencia = models.CharField(max_length=15, choices=Frecuencia.choices)
    responsable_medicion = models.CharField(
        max_length=200, blank=True, verbose_name='Responsable de la medición', db_column='responsableMedicion'
    )
    correo_propietario = models.CharField(
        max_length=300, blank=True, verbose_name='Correo propietario', db_column='correoPropietario'
    )
    meta = models.CharField(max_length=100, blank=True)
    fuente_datos = models.TextField(blank=True, verbose_name='Fuente de datos', db_column='fuenteDatos')
    responsable_analisis = models.CharField(
        max_length=200, blank=True, verbose_name='Responsable del análisis', db_column='responsableAnalisis'
    )
    analisis = models.TextField(blank=True, verbose_name='Análisis')
    accion = models.TextField(blank=True, verbose_name='Acción')

    class Meta:
        verbose_name = 'indicador'
        verbose_name_plural = 'indicadores'
        ordering = ['codigo']
        db_table = 'indicador'

    def __str__(self):
        return f'{self.codigo} - {self.nombre}'

    @property
    def periodo_actual(self):
        """Periodo cuya carga se exige a día de hoy, dando un mes de gracia tras completarse.

        Ver `apps.core.periodicidad.calcular_periodo_actual` para el detalle del criterio
        (compartido con `ActividadObjetivo.periodo_actual` en objetivos).
        """
        return calcular_periodo_actual(self.frecuencia)

    @property
    def seguimiento_periodo_actual(self):
        """El seguimiento cargado para el periodo actualmente exigido, o None si falta.

        Si no hay ningún periodo pendiente (ver `periodos_pendientes` — por ejemplo,
        porque el indicador se creó después de que ese periodo ya hubiera vencido, o
        porque ya se cargó un seguimiento adelantado de un periodo posterior), se toma
        como vigente el seguimiento más reciente en su lugar: no tiene sentido seguir
        pidiendo un periodo que no se debe, ni ignorar una medición ya hecha por
        adelantado solo porque todavía no coincide exactamente con el periodo actual."""
        periodo_actual = self.periodo_actual
        for seguimiento in self.seguimientos.all():
            if seguimiento.periodo == periodo_actual:
                return seguimiento
        if not self.periodos_pendientes:
            return max(self.seguimientos.all(), key=lambda s: s.id, default=None)
        return None

    @property
    def seguimiento_al_dia(self):
        """True si ya existe un seguimiento cargado para el periodo actual, según la frecuencia."""
        return self.seguimiento_periodo_actual is not None

    @property
    def periodos_pendientes(self):
        """Todos los periodos exigidos desde que existe el indicador hasta el periodo
        actual (inclusive) que todavía no tienen seguimiento cargado, no solo el más
        reciente. Sirve para detectar un backlog de varios periodos atrasados."""
        periodos_exigidos = calcular_periodos_exigidos(self.frecuencia, self.creado_en.date())
        periodos_registrados = set(self.seguimientos.values_list('periodo', flat=True))
        return [p for p in periodos_exigidos if p not in periodos_registrados]

    @property
    def periodos_atrasados_adicionales(self):
        """Cantidad de periodos atrasados además del periodo actual (que ya se muestra
        aparte vía `seguimiento_al_dia`/`periodo_actual`) — un contador de backlog sin
        enumerar cada periodo individualmente."""
        total_pendientes = len(self.periodos_pendientes)
        if not self.seguimiento_al_dia:
            return max(total_pendientes - 1, 0)
        return total_pendientes

    @property
    def cumplimiento_actual(self):
        """Estado de cumplimiento del seguimiento del periodo actual, o None si no está cargado."""
        seguimiento = self.seguimiento_periodo_actual
        return seguimiento.estado_cumplimiento if seguimiento else None

    @property
    def meta_numerica(self):
        """Extrae el valor numérico de la meta (ej. '=90%' -> 90.0, '≥90%' -> 90.0).

        Devuelve None si la meta no tiene un número reconocible (ej. 'Tendencia ?').
        """
        coincidencia = re.search(r'(\d+(?:[.,]\d+)?)', self.meta or '')
        if not coincidencia:
            return None
        return float(coincidencia.group(1).replace(',', '.'))

    # Reconoce fórmulas del tipo "(numerador / denominador)*100" (con "\" o "×" como
    # variantes de escritura vistas en los datos reales), capturando las etiquetas de
    # cada operando. Debe seguir la misma forma que `parsearFormulaRatio` en
    # frontend/src/features/indicadores/formula.ts.
    _REGEX_FORMULA_RATIO = re.compile(r'^\(\s*(.+?)\s*[/\\]\s*(.+?)\s*\)\s*[*×xX]\s*100\s*$')

    @property
    def formula_ratio(self):
        """Si la fórmula es una razón '(A / B)*100', devuelve (etiqueta_A, etiqueta_B); si no, None."""
        coincidencia = self._REGEX_FORMULA_RATIO.match((self.formula or '').strip())
        if not coincidencia:
            return None
        return coincidencia.group(1).strip(), coincidencia.group(2).strip()


def ruta_soporte_seguimiento(instance, nombre_archivo):
    """indicadores/seguimientos/<año actual>/<código del indicador>/<archivo> — se usa el
    año de la subida (no el del periodo del seguimiento), y el código del indicador porque
    es el identificador que usan las personas para ubicar la evidencia."""
    anio = timezone.localdate().year
    codigo = instance.indicador.codigo
    return f'indicadores/seguimientos/{anio}/{codigo}/{nombre_archivo}'


class SeguimientoIndicador(TimeStampedModel):
    """Registro de medición/seguimiento de un indicador para un periodo, según su frecuencia."""

    class EstadoCumplimiento(models.TextChoices):
        CUMPLE = 'CUMPLE', 'Cumple'
        POR_ENCIMA = 'POR_ENCIMA', 'Por encima'
        POR_DEBAJO = 'POR_DEBAJO', 'Por debajo'

    indicador = models.ForeignKey(
        Indicador, on_delete=models.CASCADE, related_name='seguimientos', db_column='indicadorId'
    )
    periodo = models.CharField(max_length=50, verbose_name='Periodo')
    fecha_cargue = models.DateField(verbose_name='Fecha de cargue', db_column='fechaCargue')
    numerador = models.FloatField(null=True, blank=True, verbose_name='Numerador')
    denominador = models.FloatField(null=True, blank=True, verbose_name='Denominador')
    resultado = models.FloatField(
        null=True, blank=True, verbose_name='Resultado (según fórmula del indicador)'
    )
    observaciones = models.TextField(blank=True, verbose_name='Observaciones')
    archivo_soporte = models.FileField(
        upload_to=ruta_soporte_seguimiento, blank=True, verbose_name='Archivo soporte',
        db_column='archivoSoporte', max_length=255,
        validators=[validar_extension_archivo, validar_tamano_archivo],
    )

    class Meta:
        verbose_name = 'seguimiento de indicador'
        verbose_name_plural = 'seguimientos de indicador'
        ordering = ['-fecha_cargue']
        db_table = 'seguimientoIndicador'

    def __str__(self):
        return f'{self.indicador.codigo} - {self.periodo}'

    @property
    def seguimiento_periodo_anterior(self):
        """El seguimiento más reciente del mismo indicador anterior a este periodo (o
        None si no hay ninguno), usado para evaluar metas de tendencia. Como todos los
        formatos de periodo ('2026', '2026-S1', '2026-T3', '2026-04' — ver
        `apps.core.periodicidad.formatear_periodo`) tienen el año como prefijo de igual
        longitud, comparar los strings de periodo ya da el orden cronológico correcto."""
        anteriores = [
            s for s in self.indicador.seguimientos.all()
            if s.pk != self.pk and s.resultado is not None and s.periodo < self.periodo
        ]
        return max(anteriores, key=lambda s: s.periodo, default=None)

    @property
    def estado_cumplimiento(self):
        """Compara `resultado` contra la meta numérica del indicador.

        Si la meta no es numérica (ej. 'Tendencia ↓ (disminución respecto al año
        anterior)'), se evalúa como tendencia: un resultado de 0 siempre cumple (no
        existe un valor más bajo posible), y si no es 0 se compara contra el periodo
        anterior — si bajó, cumple; si subió o se mantuvo igual, no. Sin un periodo
        anterior con el que comparar (y resultado distinto de 0), no hay forma de
        evaluar la tendencia todavía.
        """
        if self.resultado is None:
            return None
        meta = self.indicador.meta_numerica
        if meta is None:
            meta_texto = (self.indicador.meta or '').lower()
            es_tendencia_a_la_baja = '↓' in meta_texto or 'disminu' in meta_texto
            if not es_tendencia_a_la_baja:
                return None
            if self.resultado == 0:
                return self.EstadoCumplimiento.CUMPLE
            anterior = self.seguimiento_periodo_anterior
            if anterior is None:
                return None
            if self.resultado < anterior.resultado:
                return self.EstadoCumplimiento.CUMPLE
            return self.EstadoCumplimiento.POR_DEBAJO
        if self.resultado == meta:
            return self.EstadoCumplimiento.CUMPLE
        if self.resultado > meta:
            return self.EstadoCumplimiento.POR_ENCIMA
        return self.EstadoCumplimiento.POR_DEBAJO
