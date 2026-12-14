import django.db.models.deletion
from django.db import migrations, models


def _formatear_periodo(frecuencia, anio, mes):
    """Da formato de periodo a un (año, mes), según la frecuencia — mismo formato que
    apps.core.periodicidad.formatear_periodo / construirPeriodo en el frontend (ej.
    '2026-04', '2026-T3', '2026-S1', '2026')."""
    if frecuencia == 'MENSUAL':
        return f'{anio}-{mes:02d}'
    if frecuencia == 'TRIMESTRAL':
        return f'{anio}-T{(mes - 1) // 3 + 1}'
    if frecuencia == 'SEMESTRAL':
        return f'{anio}-S{1 if mes <= 6 else 2}'
    return str(anio)


def crear_seguimientos_desde_fechas(apps, schema_editor):
    """Cada TratamientoRiesgo existente tenía un único plazo, una única reevaluación
    residual y una única bolsa de evidencias. Se traduce a un primer
    SeguimientoTratamientoRiesgo (la primera revisión), usando el año/mes de
    fecha_limite para calcular el periodo — si no tenía fecha_limite, se usa el año en
    que se creó el tratamiento. Los residuales ya cargados se copian tal cual a esa
    primera revisión. fecha_proximo_seguimiento no tiene equivalente directo en el
    nuevo esquema (reemplazado por periodo/periodo_actual) — si tenía un valor, se dej
    deja registrado como texto en las notas para no perder el dato. Las evidencias que ya
    tenía se reasignan a ese seguimiento (ver reasignar_archivos_adjuntos más abajo)."""
    TratamientoRiesgo = apps.get_model('riesgos', 'TratamientoRiesgo')
    SeguimientoTratamientoRiesgo = apps.get_model('riesgos', 'SeguimientoTratamientoRiesgo')

    for tratamiento in TratamientoRiesgo.objects.all():
        if tratamiento.fecha_limite:
            anio, mes = tratamiento.fecha_limite.year, tratamiento.fecha_limite.month
        else:
            anio, mes = tratamiento.creado_en.year, tratamiento.creado_en.month
        periodo = _formatear_periodo(tratamiento.frecuencia, anio, mes)
        notas = ''
        if tratamiento.fecha_proximo_seguimiento:
            notas = (
                'Próximo seguimiento registrado antes del cambio a periodicidad: '
                f'{tratamiento.fecha_proximo_seguimiento.strftime("%d/%m/%Y")}.'
            )
        seguimiento = SeguimientoTratamientoRiesgo.objects.create(
            tratamiento=tratamiento,
            periodo=periodo,
            plazo=tratamiento.fecha_limite,
            fecha_cierre=tratamiento.fecha_cierre,
            notas=notas,
            probabilidad_residual=tratamiento.probabilidad_residual,
            impacto_residual=tratamiento.impacto_residual,
            riesgo_residual=tratamiento.riesgo_residual,
        )
        TratamientoRiesgo.objects.filter(pk=tratamiento.pk).update(_seguimiento_migrado_id=seguimiento.pk)


def reasignar_archivos_adjuntos(apps, schema_editor):
    ArchivoAdjuntoTratamiento = apps.get_model('riesgos', 'ArchivoAdjuntoTratamiento')
    TratamientoRiesgo = apps.get_model('riesgos', 'TratamientoRiesgo')

    seguimiento_por_tratamiento = dict(
        TratamientoRiesgo.objects.values_list('pk', '_seguimiento_migrado_id')
    )
    for archivo in ArchivoAdjuntoTratamiento.objects.all():
        archivo.seguimiento_id = seguimiento_por_tratamiento[archivo.tratamiento_id]
        archivo.save(update_fields=['seguimiento'])


class Migration(migrations.Migration):

    dependencies = [
        ('riesgos', '0023_usuario_a_empleado'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='tratamientoriesgo',
            options={
                'ordering': ['riesgo', 'id'],
                'verbose_name': 'tratamiento de riesgo',
                'verbose_name_plural': 'tratamientos de riesgo',
            },
        ),
        migrations.AddField(
            model_name='tratamientoriesgo',
            name='frecuencia',
            field=models.CharField(
                blank=True,
                choices=[
                    ('MENSUAL', 'Mensual'), ('TRIMESTRAL', 'Trimestral'),
                    ('SEMESTRAL', 'Semestral'), ('ANUAL', 'Anual'),
                ],
                db_column='frecuencia', max_length=15, verbose_name='Frecuencia de seguimiento',
            ),
        ),
        migrations.CreateModel(
            name='SeguimientoTratamientoRiesgo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('creado_en', models.DateTimeField(auto_now_add=True, db_column='creadoEn')),
                ('actualizado_en', models.DateTimeField(auto_now=True, db_column='actualizadoEn')),
                ('periodo', models.CharField(max_length=50, verbose_name='Periodo')),
                ('plazo', models.DateField(
                    blank=True, db_column='plazo', null=True, verbose_name='Fecha límite (plazo)',
                )),
                ('fecha_cierre', models.DateField(
                    blank=True, db_column='fechaCierre', null=True, verbose_name='Fecha de seguimiento',
                )),
                ('notas', models.TextField(blank=True, verbose_name='Notas')),
                ('probabilidad_residual', models.PositiveSmallIntegerField(
                    blank=True,
                    choices=[(1, 'Muy Rara'), (2, 'Improbable'), (3, 'Posible'), (4, 'Probable'), (5, 'Casi Seguro')],
                    db_column='probabilidadResidual', null=True,
                )),
                ('impacto_residual', models.PositiveSmallIntegerField(
                    blank=True,
                    choices=[(1, 'Insignificante'), (5, 'Menor'), (10, 'Moderado'), (15, 'Mayor'), (20, 'Catastrófico')],
                    db_column='impactoResidual', null=True,
                )),
                ('riesgo_residual', models.PositiveSmallIntegerField(
                    blank=True, db_column='riesgoResidual', editable=False, null=True, verbose_name='Riesgo residual',
                )),
                ('tratamiento', models.ForeignKey(
                    db_column='tratamientoId', on_delete=django.db.models.deletion.CASCADE,
                    related_name='seguimientos', to='riesgos.tratamientoriesgo', verbose_name='Tratamiento',
                )),
            ],
            options={
                'verbose_name': 'seguimiento de tratamiento de riesgo',
                'verbose_name_plural': 'seguimientos de tratamiento de riesgo',
                'db_table': 'seguimientoTratamientoRiesgo',
                'ordering': ['tratamiento', 'plazo'],
            },
        ),
        # Campo temporal: guarda, en cada TratamientoRiesgo, el id del seguimiento recién
        # creado para él, para poder reasignar después los archivos adjuntos que
        # apuntaban al tratamiento. Se elimina al final de esta misma migración.
        migrations.AddField(
            model_name='tratamientoriesgo',
            name='_seguimiento_migrado_id',
            field=models.BigIntegerField(null=True),
        ),
        migrations.RunPython(crear_seguimientos_desde_fechas, migrations.RunPython.noop),
        migrations.AddField(
            model_name='archivoadjuntotratamiento',
            name='seguimiento',
            field=models.ForeignKey(
                null=True, db_column='seguimientoId', on_delete=django.db.models.deletion.CASCADE,
                related_name='archivos_adjuntos', to='riesgos.seguimientotratamientoriesgo',
            ),
        ),
        migrations.RunPython(reasignar_archivos_adjuntos, migrations.RunPython.noop),
        migrations.RemoveField(model_name='archivoadjuntotratamiento', name='tratamiento'),
        migrations.AlterField(
            model_name='archivoadjuntotratamiento',
            name='seguimiento',
            field=models.ForeignKey(
                db_column='seguimientoId', on_delete=django.db.models.deletion.CASCADE,
                related_name='archivos_adjuntos', to='riesgos.seguimientotratamientoriesgo',
            ),
        ),
        migrations.RemoveField(model_name='tratamientoriesgo', name='_seguimiento_migrado_id'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='fecha_limite'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='fecha_cierre'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='fecha_proximo_seguimiento'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='probabilidad_residual'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='impacto_residual'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='riesgo_residual'),
    ]
