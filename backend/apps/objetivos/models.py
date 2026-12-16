from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel
from apps.core.periodicidad import calcular_periodo_actual, calcular_periodos_exigidos
from apps.core.validators import validar_extension_archivo, validar_tamano_archivo


class Objetivo(TimeStampedModel):
    """Objetivos del SGSI (ISO/IEC 27001:2022, cláusula 6.2), enlazados a procesos e indicadores."""

    objetivo = models.TextField(verbose_name='Objetivo')
    componente_politica = models.TextField(
        blank=True,
        verbose_name='Componente de la política al cual contribuye',
        db_column='componentePolitica',
    )
    procesos_asociados = models.ManyToManyField(
        'activos.Proceso',
        blank=True,
        related_name='objetivos',
        verbose_name='Procesos asociados',
        db_table='objetivoProcesos',
    )
    responsables_seguimiento = models.TextField(
        blank=True, verbose_name='Responsables de seguimiento', db_column='responsablesSeguimiento'
    )
    indicador_desempeno = models.TextField(
        blank=True, verbose_name='Indicador de desempeño', db_column='indicadorDesempeno'
    )
    indicadores = models.ManyToManyField(
        'indicadores.Indicador',
        blank=True,
        related_name='objetivos',
        verbose_name='Indicadores relacionados',
        db_table='objetivoIndicadores',
    )
    meta_indicador = models.TextField(blank=True, verbose_name='Meta del indicador', db_column='metaIndicador')

    class Meta:
        verbose_name = 'objetivo'
        verbose_name_plural = 'objetivos'
        db_table = 'objetivo'
        ordering = ['id']

    def __str__(self):
        return self.objetivo[:80]


class ActividadObjetivo(TimeStampedModel):
    """Actividad planeada para el cumplimiento de un objetivo del SGSI. Es la "plantilla":
    qué hay que hacer y cada cuánto (periodo). El seguimiento real — con su propia fecha
    límite y soportes — se registra aparte, una vez por cada ocurrencia del periodo, en
    SeguimientoActividadObjetivo (mismo patrón que Indicador/SeguimientoIndicador: aquí
    también una actividad Semestral/Trimestral/Mensual ocurre varias veces al año y cada
    una necesita su propia evidencia, no una sola compartida)."""

    class EstadoEjecucion(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        VENCIDA = 'VENCIDA', 'Vencida'
        COMPLETADA = 'COMPLETADA', 'Completada'

    class Periodo(models.TextChoices):
        MENSUAL = 'MENSUAL', 'Mensual'
        TRIMESTRAL = 'TRIMESTRAL', 'Trimestral'
        SEMESTRAL = 'SEMESTRAL', 'Semestral'
        ANUAL = 'ANUAL', 'Anual'

    objetivo = models.ForeignKey(
        Objetivo, on_delete=models.CASCADE, related_name='actividades', db_column='objetivoId',
        verbose_name='Objetivo',
    )
    actividad = models.TextField(verbose_name='Actividad')
    responsables = models.TextField(blank=True, verbose_name='Responsables')
    recursos = models.TextField(blank=True, verbose_name='Recursos')
    periodo = models.CharField(max_length=15, choices=Periodo.choices, blank=True, verbose_name='Periodo')

    class Meta:
        verbose_name = 'actividad de objetivo'
        verbose_name_plural = 'actividades de objetivos'
        db_table = 'actividadObjetivo'
        ordering = ['objetivo', 'id']

    def __str__(self):
        return self.actividad[:80]

    @property
    def estado_ejecucion(self):
        """Estado agregado de todas las ocurrencias (seguimientos) de esta actividad:
        Vencida si alguna ocurrencia quedó sin soporte después de su plazo (lo más urgente
        de mostrar); si no, Pendiente si queda alguna ocurrencia todavía sin completar;
        Completada solo si todas las ocurrencias registradas ya tienen soporte. Sin ningún
        seguimiento registrado, queda Pendiente."""
        estados = [s.estado for s in self.seguimientos.all()]
        if not estados:
            return self.EstadoEjecucion.PENDIENTE
        if self.EstadoEjecucion.VENCIDA in estados:
            return self.EstadoEjecucion.VENCIDA
        if self.EstadoEjecucion.PENDIENTE in estados:
            return self.EstadoEjecucion.PENDIENTE
        return self.EstadoEjecucion.COMPLETADA

    @property
    def periodo_actual(self):
        """Periodo cuya ocurrencia se exige a día de hoy, según la periodicidad — mismo
        criterio que `Indicador.periodo_actual` en indicadores (ver
        `apps.core.periodicidad.calcular_periodo_actual`). Una actividad sin periodicidad
        definida (`periodo == ''`) se trata como Anual."""
        return calcular_periodo_actual(self.periodo)

    @property
    def seguimiento_periodo_actual(self):
        """El seguimiento registrado para el periodo actualmente exigido, o None si falta.

        Si no hay ningún periodo pendiente (ver `periodos_pendientes` — por ejemplo,
        porque la actividad se creó después de que ese periodo ya hubiera vencido, o
        porque ya se registró un seguimiento adelantado de un periodo posterior), se
        toma como vigente el seguimiento más reciente en su lugar: no tiene sentido
        seguir pidiendo un periodo que no se debe, ni ignorar un registro ya hecho por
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
        """True si ya existe un seguimiento registrado para el periodo actualmente exigido."""
        return self.seguimiento_periodo_actual is not None

    @property
    def periodos_pendientes(self):
        """Todos los periodos exigidos desde que existe la actividad hasta el periodo
        actual (inclusive) que todavía no tienen seguimiento registrado, no solo el más
        reciente. Sirve para detectar un backlog de varias ocurrencias atrasadas."""
        periodos_exigidos = calcular_periodos_exigidos(self.periodo, self.creado_en.date())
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


class SeguimientoActividadObjetivo(TimeStampedModel):
    """Registro de una ocurrencia concreta de una actividad (ej. el semestre 1 de 2026 de
    una actividad Semestral), con su propia fecha límite, notas y soportes — igual que
    SeguimientoIndicador para Indicador."""

    actividad = models.ForeignKey(
        ActividadObjetivo, on_delete=models.CASCADE, related_name='seguimientos', db_column='actividadId',
        verbose_name='Actividad',
    )
    periodo = models.CharField(max_length=50, verbose_name='Periodo')
    plazo = models.DateField(null=True, blank=True, verbose_name='Plazo')
    notas = models.TextField(blank=True, verbose_name='Notas')

    class Meta:
        verbose_name = 'seguimiento de actividad de objetivo'
        verbose_name_plural = 'seguimientos de actividad de objetivo'
        db_table = 'seguimientoActividadObjetivo'
        ordering = ['actividad', 'plazo']

    def __str__(self):
        return f'{self.actividad_id} - {self.periodo}'

    @property
    def estado(self):
        """Se calcula solo: Completada si ya tiene algún soporte adjunto; si no, Vencida
        cuando el plazo ya pasó, o Pendiente en cualquier otro caso."""
        if self.archivos_adjuntos.exists():
            return ActividadObjetivo.EstadoEjecucion.COMPLETADA
        if self.plazo and self.plazo < timezone.localdate():
            return ActividadObjetivo.EstadoEjecucion.VENCIDA
        return ActividadObjetivo.EstadoEjecucion.PENDIENTE


def ruta_soporte_actividad(instance, nombre_archivo):
    """objetivos/actividades/<año actual>/objetivo-<id del objetivo>/<archivo> — se usa el
    año de la subida (no el del plazo del seguimiento), y el id del objetivo porque no
    existe un código de negocio para objetivos, a diferencia de riesgos/indicadores."""
    anio = timezone.localdate().year
    objetivo_id = instance.seguimiento.actividad.objetivo_id
    return f'objetivos/actividades/{anio}/objetivo-{objetivo_id}/{nombre_archivo}'


class ArchivoAdjuntoActividad(models.Model):
    """Uno de los posibles varios archivos adjuntos como soporte de un seguimiento de actividad."""

    seguimiento = models.ForeignKey(
        SeguimientoActividadObjetivo, on_delete=models.CASCADE, related_name='archivos_adjuntos',
        db_column='seguimientoId',
    )
    archivo = models.FileField(
        upload_to=ruta_soporte_actividad, verbose_name='Archivo', max_length=255,
        validators=[validar_extension_archivo, validar_tamano_archivo],
    )
    subido_en = models.DateTimeField(auto_now_add=True, db_column='subidoEn')

    class Meta:
        verbose_name = 'archivo adjunto'
        verbose_name_plural = 'archivos adjuntos'
        ordering = ['-subido_en']
        db_table = 'archivoAdjuntoActividad'

    def __str__(self):
        return self.archivo.name
