import django.db.models.deletion
from django.db import migrations, models


def _formatear_periodo(periodo_actividad, anio, mes):
    """Da formato de periodo a un (año, mes), según el periodo de la actividad — mismo
    formato que Indicador._formatear_periodo / construirPeriodo en el frontend (ej.
    '2026-04', '2026-T3', '2026-S1', '2026')."""
    if periodo_actividad == 'MENSUAL':
        return f'{anio}-{mes:02d}'
    if periodo_actividad == 'TRIMESTRAL':
        return f'{anio}-T{(mes - 1) // 3 + 1}'
    if periodo_actividad == 'SEMESTRAL':
        return f'{anio}-S{1 if mes <= 6 else 2}'
    return str(anio)


def crear_seguimientos_desde_plazo(apps, schema_editor):
    """Cada ActividadObjetivo existente tenía un único plazo y un único juego de
    soportes. Se traduce a un primer SeguimientoActividadObjetivo (la primera
    ocurrencia), usando el año/mes del plazo para calcular el periodo — si no tenía
    plazo, se usa el año en que se creó la actividad. Los soportes que ya tenía se
    reasignan a ese seguimiento (ver _reasignar_archivos_adjuntos más abajo)."""
    ActividadObjetivo = apps.get_model('objetivos', 'ActividadObjetivo')
    SeguimientoActividadObjetivo = apps.get_model('objetivos', 'SeguimientoActividadObjetivo')

    for actividad in ActividadObjetivo.objects.all():
        if actividad.plazo:
            anio, mes = actividad.plazo.year, actividad.plazo.month
        else:
            anio, mes = actividad.creado_en.year, actividad.creado_en.month
        periodo = _formatear_periodo(actividad.periodo, anio, mes)
        seguimiento = SeguimientoActividadObjetivo.objects.create(
            actividad=actividad, periodo=periodo, plazo=actividad.plazo,
        )
        ActividadObjetivo.objects.filter(pk=actividad.pk).update(_seguimiento_migrado_id=seguimiento.pk)


def reasignar_archivos_adjuntos(apps, schema_editor):
    ArchivoAdjuntoActividad = apps.get_model('objetivos', 'ArchivoAdjuntoActividad')
    ActividadObjetivo = apps.get_model('objetivos', 'ActividadObjetivo')

    seguimiento_por_actividad = dict(
        ActividadObjetivo.objects.values_list('pk', '_seguimiento_migrado_id')
    )
    for archivo in ArchivoAdjuntoActividad.objects.all():
        archivo.seguimiento_id = seguimiento_por_actividad[archivo.actividad_id]
        archivo.save(update_fields=['seguimiento'])


class Migration(migrations.Migration):

    dependencies = [
        ('objetivos', '0007_alter_archivoadjuntoactividad_archivo'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='actividadobjetivo',
            options={
                'ordering': ['objetivo', 'id'],
                'verbose_name': 'actividad de objetivo',
                'verbose_name_plural': 'actividades de objetivos',
            },
        ),
        migrations.CreateModel(
            name='SeguimientoActividadObjetivo',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('creado_en', models.DateTimeField(auto_now_add=True, db_column='creadoEn')),
                ('actualizado_en', models.DateTimeField(auto_now=True, db_column='actualizadoEn')),
                ('periodo', models.CharField(max_length=50, verbose_name='Periodo')),
                ('plazo', models.DateField(blank=True, null=True, verbose_name='Plazo')),
                ('notas', models.TextField(blank=True, verbose_name='Notas')),
                ('actividad', models.ForeignKey(
                    db_column='actividadId', on_delete=django.db.models.deletion.CASCADE,
                    related_name='seguimientos', to='objetivos.actividadobjetivo', verbose_name='Actividad',
                )),
            ],
            options={
                'verbose_name': 'seguimiento de actividad de objetivo',
                'verbose_name_plural': 'seguimientos de actividad de objetivo',
                'db_table': 'seguimientoActividadObjetivo',
                'ordering': ['actividad', 'plazo'],
            },
        ),
        # Campo temporal: guarda, en cada ActividadObjetivo, el id del seguimiento recién
        # creado para ella, para poder reasignar después los archivos adjuntos que
        # apuntaban a la actividad. Se elimina al final de esta misma migración.
        migrations.AddField(
            model_name='actividadobjetivo',
            name='_seguimiento_migrado_id',
            field=models.BigIntegerField(null=True),
        ),
        migrations.RunPython(crear_seguimientos_desde_plazo, migrations.RunPython.noop),
        migrations.AddField(
            model_name='archivoadjuntoactividad',
            name='seguimiento',
            field=models.ForeignKey(
                null=True, db_column='seguimientoId', on_delete=django.db.models.deletion.CASCADE,
                related_name='archivos_adjuntos', to='objetivos.seguimientoactividadobjetivo',
            ),
        ),
        migrations.RunPython(reasignar_archivos_adjuntos, migrations.RunPython.noop),
        migrations.RemoveField(model_name='archivoadjuntoactividad', name='actividad'),
        migrations.AlterField(
            model_name='archivoadjuntoactividad',
            name='seguimiento',
            field=models.ForeignKey(
                db_column='seguimientoId', on_delete=django.db.models.deletion.CASCADE,
                related_name='archivos_adjuntos', to='objetivos.seguimientoactividadobjetivo',
            ),
        ),
        migrations.RemoveField(model_name='actividadobjetivo', name='_seguimiento_migrado_id'),
        migrations.RemoveField(model_name='actividadobjetivo', name='plazo'),
    ]
