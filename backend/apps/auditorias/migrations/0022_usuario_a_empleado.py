from django.db import migrations, models


def copiar_responsables(apps, schema_editor):
    """Traduce cada responsable de seguimiento de hallazgo (hasta ahora un Usuario) a su
    Empleado vinculado — mismo criterio que riesgos/migrations/0023_usuario_a_empleado.py
    e incidentes/migrations/0002_responsable_empleado_en_vez_de_usuario.py."""
    SeguimientoHallazgo = apps.get_model('auditorias', 'SeguimientoHallazgo')

    for seguimiento in SeguimientoHallazgo.objects.prefetch_related('responsables').all():
        for usuario in seguimiento.responsables.all():
            if usuario.empleado_id:
                seguimiento.responsables_empleado.add(usuario.empleado_id)


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_seed_empleados_desde_usuarios'),
        ('auditorias', '0021_corregir_elemento_checklist_2025'),
    ]

    operations = [
        migrations.AddField(
            model_name='seguimientohallazgo',
            name='responsables_empleado',
            field=models.ManyToManyField(
                blank=True,
                db_table='seguimientoHallazgoResponsablesEmpleado',
                related_name='seguimientos_hallazgo_asignados',
                to='accounts.empleado',
                verbose_name='Responsables',
            ),
        ),
        migrations.RunPython(copiar_responsables, migrations.RunPython.noop),
        migrations.RemoveField(model_name='seguimientohallazgo', name='responsables'),
        migrations.RenameField(
            model_name='seguimientohallazgo', old_name='responsables_empleado', new_name='responsables'
        ),
    ]
