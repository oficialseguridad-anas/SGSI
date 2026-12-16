from django.db import models
from django.utils import timezone

from apps.activos.models import Activo
from apps.core.models import TimeStampedModel
from apps.core.periodicidad import calcular_periodo_actual, calcular_periodos_exigidos
from apps.core.validators import validar_extension_archivo, validar_tamano_archivo


class NivelProbabilidad(models.IntegerChoices):
    """Escala cualitativa de probabilidad (frecuencia estimada de ocurrencia)."""

    MUY_RARA = 1, 'Muy Rara'
    IMPROBABLE = 2, 'Improbable'
    POSIBLE = 3, 'Posible'
    PROBABLE = 4, 'Probable'
    CASI_SEGURO = 5, 'Casi Seguro'


class NivelImpacto(models.IntegerChoices):
    """Escala cualitativa de impacto (afectación sobre confidencialidad/integridad/disponibilidad)."""

    INSIGNIFICANTE = 1, 'Insignificante'
    MENOR = 5, 'Menor'
    MODERADO = 10, 'Moderado'
    MAYOR = 15, 'Mayor'
    CATASTROFICO = 20, 'Catastrófico'


class Amenaza(TimeStampedModel):
    class Origen(models.TextChoices):
        HUMANA_INTENCIONAL = 'HUMANA_INTENCIONAL', 'Humana intencional'
        HUMANA_NO_INTENCIONAL = 'HUMANA_NO_INTENCIONAL', 'Humana no intencional'
        TECNICA = 'TECNICA', 'Técnica'
        AMBIENTAL = 'AMBIENTAL', 'Ambiental / natural'

    nombre = models.CharField(max_length=150, unique=True)
    descripcion = models.TextField(blank=True)
    origen = models.CharField(max_length=25, choices=Origen.choices)

    class Meta:
        verbose_name = 'amenaza'
        verbose_name_plural = 'amenazas'
        ordering = ['nombre']
        db_table = 'amenaza'

    def __str__(self):
        return self.nombre


class Riesgo(TimeStampedModel):
    class NivelDeRiesgo(models.TextChoices):
        BAJO = 'BAJO', 'Bajo'
        MEDIO = 'MEDIO', 'Medio'
        ALTO = 'ALTO', 'Alto'
        CRITICO = 'CRITICO', 'Crítico'

    codigo = models.CharField(max_length=20, unique=True)
    activos = models.ManyToManyField(
        Activo, related_name='riesgos', verbose_name='Activos afectados', db_table='riesgoActivos'
    )
    amenaza = models.ForeignKey(Amenaza, on_delete=models.PROTECT, related_name='riesgos', db_column='amenazaId')
    descripcion = models.TextField(blank=True, verbose_name='Justificación')
    probabilidad = models.PositiveSmallIntegerField(choices=NivelProbabilidad.choices, verbose_name='Probabilidad')
    impacto = models.PositiveSmallIntegerField(choices=NivelImpacto.choices, verbose_name='Impacto')
    riesgo_inherente = models.PositiveSmallIntegerField(
        editable=False, default=0, verbose_name='Riesgo inherente', db_column='riesgoInherente'
    )
    propietarios_riesgo = models.ManyToManyField(
        'accounts.Empleado',
        blank=True,
        related_name='riesgos_propios',
        verbose_name='Propietarios del riesgo',
        db_table='riesgoPropietariosEmpleado',
    )
    controles = models.ManyToManyField(
        'controles.Control', blank=True, related_name='riesgos', db_table='riesgoControles'
    )
    esta_activo = models.BooleanField(default=True, verbose_name='¿Riesgo activo?', db_column='estaActivo')
    fecha_identificacion = models.DateField(auto_now_add=True, db_column='fechaIdentificacion')

    class Meta:
        verbose_name = 'riesgo'
        verbose_name_plural = 'riesgos'
        ordering = ['codigo']
        db_table = 'riesgo'

    def __str__(self):
        return self.codigo

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = self._siguiente_codigo()
        self.riesgo_inherente = self.probabilidad * self.impacto
        super().save(*args, **kwargs)

    @staticmethod
    def _siguiente_codigo():
        """Siguiente código secuencial (R-001, R-002, ...) según los ya existentes."""
        max_num = 0
        ancho = 3
        for codigo in Riesgo.objects.values_list('codigo', flat=True):
            numero = codigo.rsplit('-', 1)[-1]
            if numero.isdigit():
                max_num = max(max_num, int(numero))
                ancho = max(ancho, len(numero))
        return f'R-{str(max_num + 1).zfill(ancho)}'

    # Matriz de riesgo (probabilidad, impacto) -> nivel, tal como está definida en la
    # matriz de referencia de la entidad. No es un simple umbral sobre el producto:
    # p.ej. (Casi Seguro, Mayor) = 5x15 = 75 se clasifica igual como Crítico, no Alto,
    # porque así lo define la matriz de referencia (celda marcada en rojo con "76").
    _MATRIZ_NIVEL_DE_RIESGO = {
        (1, 1): 'BAJO', (1, 5): 'BAJO', (1, 10): 'BAJO', (1, 15): 'MEDIO', (1, 20): 'MEDIO',
        (2, 1): 'BAJO', (2, 5): 'BAJO', (2, 10): 'MEDIO', (2, 15): 'MEDIO', (2, 20): 'ALTO',
        (3, 1): 'BAJO', (3, 5): 'BAJO', (3, 10): 'MEDIO', (3, 15): 'ALTO', (3, 20): 'ALTO',
        (4, 1): 'BAJO', (4, 5): 'MEDIO', (4, 10): 'ALTO', (4, 15): 'ALTO', (4, 20): 'CRITICO',
        (5, 1): 'BAJO', (5, 5): 'MEDIO', (5, 10): 'ALTO', (5, 15): 'CRITICO', (5, 20): 'CRITICO',
    }

    @property
    def nivel_de_riesgo(self):
        """Nivel de riesgo según la matriz de referencia (probabilidad x impacto)."""
        return self.NivelDeRiesgo(self._MATRIZ_NIVEL_DE_RIESGO[(self.probabilidad, self.impacto)])


class TratamientoRiesgo(TimeStampedModel):
    """Tratamiento planeado para un riesgo. Es la "plantilla": qué se va a hacer y cada
    cuánto se le hace seguimiento (frecuencia). El seguimiento real — con su propio
    plazo, evidencia y reevaluación del riesgo residual — se registra aparte, una vez
    por cada ocurrencia del periodo, en SeguimientoTratamientoRiesgo (mismo patrón que
    Indicador/SeguimientoIndicador y ActividadObjetivo/SeguimientoActividadObjetivo:
    un tratamiento con frecuencia Semestral/Trimestral/Mensual se revisa varias veces
    al año y cada revisión necesita su propia evidencia, no una sola compartida)."""

    class Opcion(models.TextChoices):
        MITIGAR = 'MITIGAR', 'Mitigar'
        TRANSFERIR = 'TRANSFERIR', 'Transferir'
        EVITAR = 'EVITAR', 'Evitar'
        ACEPTAR = 'ACEPTAR', 'Aceptar'

    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        VENCIDO = 'VENCIDO', 'Vencido'
        COMPLETADO = 'COMPLETADO', 'Completado'

    class Frecuencia(models.TextChoices):
        MENSUAL = 'MENSUAL', 'Mensual'
        TRIMESTRAL = 'TRIMESTRAL', 'Trimestral'
        SEMESTRAL = 'SEMESTRAL', 'Semestral'
        ANUAL = 'ANUAL', 'Anual'

    riesgo = models.ForeignKey(Riesgo, on_delete=models.CASCADE, related_name='tratamientos', db_column='riesgoId')
    opcion = models.CharField(max_length=15, choices=Opcion.choices, verbose_name='Opción de tratamiento')
    accion_mitigacion = models.TextField(
        blank=True, verbose_name='Acción de mitigación', db_column='accionMitigacion'
    )
    recursos_necesarios = models.TextField(
        blank=True, verbose_name='Recursos necesarios', db_column='recursosNecesarios'
    )
    responsables = models.ManyToManyField(
        'accounts.Empleado',
        blank=True,
        related_name='tratamientos_asignados',
        verbose_name='Responsables',
        db_table='tratamientoRiesgoResponsablesEmpleado',
    )
    evidencias_esperadas = models.TextField(
        blank=True, verbose_name='Evidencias esperadas', db_column='evidenciasEsperadas'
    )
    frecuencia = models.CharField(
        max_length=15, choices=Frecuencia.choices, blank=True,
        verbose_name='Frecuencia de seguimiento', db_column='frecuencia',
    )

    class Meta:
        verbose_name = 'tratamiento de riesgo'
        verbose_name_plural = 'tratamientos de riesgo'
        ordering = ['riesgo', 'id']
        db_table = 'tratamientoRiesgo'

    def __str__(self):
        return f'{self.riesgo} - {self.get_opcion_display()}'

    @property
    def estado(self):
        """Estado agregado de todas las ocurrencias (seguimientos) de este tratamiento:
        Vencido si alguna ocurrencia quedó sin evidencia después de su plazo (lo más
        urgente de mostrar); si no, Pendiente si queda alguna ocurrencia todavía sin
        completar; Completado solo si todas las ocurrencias registradas ya tienen
        evidencia. Sin ningún seguimiento registrado, queda Pendiente (mismo criterio
        que ActividadObjetivo.estado_ejecucion)."""
        estados = [s.estado for s in self.seguimientos.all()]
        if not estados:
            return self.Estado.PENDIENTE
        if self.Estado.VENCIDO in estados:
            return self.Estado.VENCIDO
        if self.Estado.PENDIENTE in estados:
            return self.Estado.PENDIENTE
        return self.Estado.COMPLETADO

    @property
    def ultimo_seguimiento(self):
        """El seguimiento más recientemente creado (mayor id) — mismo criterio de
        "último" que ya usa el frontend para decidir qué tratamiento mostrar de un
        riesgo con varios (ver ultimoTratamientoDe() en RiesgosPage.tsx)."""
        return max(self.seguimientos.all(), key=lambda s: s.id, default=None)

    @property
    def riesgo_residual(self):
        """Riesgo residual de la revisión más reciente, o None si todavía no se ha
        registrado ninguna."""
        seguimiento = self.ultimo_seguimiento
        return seguimiento.riesgo_residual if seguimiento else None

    @property
    def nivel_de_riesgo_residual(self):
        """Nivel de riesgo residual de la revisión más reciente, según la misma matriz
        de referencia usada en Riesgo."""
        seguimiento = self.ultimo_seguimiento
        return seguimiento.nivel_de_riesgo_residual if seguimiento else None

    @property
    def archivos_adjuntos(self):
        """Evidencias de la revisión más reciente — se expone a este nivel solo para
        que la vista de "último tratamiento de un riesgo" (RiesgosPage.tsx) pueda
        seguir mostrando directamente sus soportes sin tener que abrir el detalle de
        seguimientos."""
        seguimiento = self.ultimo_seguimiento
        return seguimiento.archivos_adjuntos.all() if seguimiento else ArchivoAdjuntoTratamiento.objects.none()

    @property
    def periodo_actual(self):
        """Periodo cuya revisión se exige a día de hoy, según la frecuencia — mismo
        criterio que Indicador.periodo_actual / ActividadObjetivo.periodo_actual (ver
        apps.core.periodicidad.calcular_periodo_actual). Un tratamiento sin frecuencia
        definida (frecuencia == '') se trata como Anual."""
        return calcular_periodo_actual(self.frecuencia)

    @property
    def seguimiento_periodo_actual(self):
        """El seguimiento registrado para el periodo actualmente exigido, o None si falta.

        Si no hay ningún periodo pendiente (ver `periodos_pendientes` — por ejemplo,
        porque el tratamiento se creó después de que ese periodo ya hubiera vencido, o
        porque ya se registró un seguimiento adelantado de un periodo posterior), se
        toma como vigente el seguimiento más reciente en su lugar: no tiene sentido
        seguir pidiendo un periodo que no se debe, ni ignorar un registro ya hecho por
        adelantado solo porque todavía no coincide exactamente con el periodo actual."""
        periodo_actual = self.periodo_actual
        for seguimiento in self.seguimientos.all():
            if seguimiento.periodo == periodo_actual:
                return seguimiento
        if not self.periodos_pendientes:
            return self.ultimo_seguimiento
        return None

    @property
    def seguimiento_al_dia(self):
        """True si ya existe un seguimiento registrado para el periodo actualmente exigido."""
        return self.seguimiento_periodo_actual is not None

    @property
    def periodos_pendientes(self):
        """Todos los periodos exigidos desde que existe el tratamiento hasta el periodo
        actual (inclusive) que todavía no tienen seguimiento registrado, no solo el más
        reciente. Sirve para detectar un backlog de varias revisiones atrasadas."""
        periodos_exigidos = calcular_periodos_exigidos(self.frecuencia, self.creado_en.date())
        periodos_registrados = set(self.seguimientos.values_list('periodo', flat=True))
        return [p for p in periodos_exigidos if p not in periodos_registrados]

    @property
    def periodos_atrasados_adicionales(self):
        """Cantidad de periodos atrasados además del periodo actual (que ya se muestra
        aparte vía seguimiento_al_dia/periodo_actual) — un contador de backlog sin
        enumerar cada periodo individualmente."""
        total_pendientes = len(self.periodos_pendientes)
        if not self.seguimiento_al_dia:
            return max(total_pendientes - 1, 0)
        return total_pendientes


class SeguimientoTratamientoRiesgo(TimeStampedModel):
    """Registro de una ocurrencia concreta de la revisión de un tratamiento (ej. el
    semestre 1 de 2026 de un tratamiento Semestral), con su propio plazo, evidencia y
    reevaluación del riesgo residual — igual que SeguimientoActividadObjetivo para
    ActividadObjetivo."""

    tratamiento = models.ForeignKey(
        TratamientoRiesgo, on_delete=models.CASCADE, related_name='seguimientos', db_column='tratamientoId',
        verbose_name='Tratamiento',
    )
    periodo = models.CharField(max_length=50, verbose_name='Periodo')
    plazo = models.DateField(null=True, blank=True, verbose_name='Fecha límite (plazo)', db_column='plazo')
    fecha_cierre = models.DateField(
        null=True, blank=True, verbose_name='Fecha de seguimiento', db_column='fechaCierre'
    )
    notas = models.TextField(blank=True, verbose_name='Notas')
    probabilidad_residual = models.PositiveSmallIntegerField(
        choices=NivelProbabilidad.choices, null=True, blank=True, db_column='probabilidadResidual'
    )
    impacto_residual = models.PositiveSmallIntegerField(
        choices=NivelImpacto.choices, null=True, blank=True, db_column='impactoResidual'
    )
    riesgo_residual = models.PositiveSmallIntegerField(
        editable=False, null=True, blank=True, verbose_name='Riesgo residual', db_column='riesgoResidual'
    )

    class Meta:
        verbose_name = 'seguimiento de tratamiento de riesgo'
        verbose_name_plural = 'seguimientos de tratamiento de riesgo'
        db_table = 'seguimientoTratamientoRiesgo'
        ordering = ['tratamiento', 'plazo']

    def __str__(self):
        return f'{self.tratamiento_id} - {self.periodo}'

    def save(self, *args, **kwargs):
        if self.probabilidad_residual and self.impacto_residual:
            self.riesgo_residual = self.probabilidad_residual * self.impacto_residual
        super().save(*args, **kwargs)

    @property
    def estado(self):
        """Se calcula solo: Completado si ya tiene alguna evidencia adjunta; si no,
        Vencido cuando el plazo ya pasó, o Pendiente en cualquier otro caso."""
        if self.archivos_adjuntos.exists():
            return TratamientoRiesgo.Estado.COMPLETADO
        if self.plazo and self.plazo < timezone.localdate():
            return TratamientoRiesgo.Estado.VENCIDO
        return TratamientoRiesgo.Estado.PENDIENTE

    @property
    def nivel_de_riesgo_residual(self):
        """Nivel de riesgo residual de esta revisión, según la misma matriz de
        referencia usada en Riesgo."""
        if not self.probabilidad_residual or not self.impacto_residual:
            return None
        return Riesgo.NivelDeRiesgo(
            Riesgo._MATRIZ_NIVEL_DE_RIESGO[(self.probabilidad_residual, self.impacto_residual)]
        )


def ruta_soporte_tratamiento(instance, nombre_archivo):
    """riesgos/tratamientos/<año actual>/<código del riesgo>/<archivo> — se usa el año
    de la subida (no el de creación del seguimiento), y el código del riesgo en vez de
    su id porque es el identificador que usan las personas para ubicar la evidencia."""
    anio = timezone.localdate().year
    codigo = instance.seguimiento.tratamiento.riesgo.codigo
    return f'riesgos/tratamientos/{anio}/{codigo}/{nombre_archivo}'


class ArchivoAdjuntoTratamiento(models.Model):
    """Uno de los posibles varios archivos adjuntos como evidencia de un seguimiento de tratamiento."""

    seguimiento = models.ForeignKey(
        SeguimientoTratamientoRiesgo, on_delete=models.CASCADE, related_name='archivos_adjuntos',
        db_column='seguimientoId',
    )
    archivo = models.FileField(
        upload_to=ruta_soporte_tratamiento, verbose_name='Archivo', max_length=255,
        validators=[validar_extension_archivo, validar_tamano_archivo],
    )
    subido_en = models.DateTimeField(auto_now_add=True, db_column='subidoEn')

    class Meta:
        verbose_name = 'archivo adjunto'
        verbose_name_plural = 'archivos adjuntos'
        ordering = ['-subido_en']
        db_table = 'archivoAdjuntoTratamiento'

    def __str__(self):
        return self.archivo.name
