from django.db import migrations, models


def copiar_propietarios_y_responsables(apps, schema_editor):
    """Traduce cada propietario de riesgo / responsable de tratamiento (hasta ahora un
    Usuario) a su Empleado vinculado — mismo criterio que
    incidentes/migrations/0002_responsable_empleado_en_vez_de_usuario.py. Para cuando
    corre esta migración, accounts/0008_seed_empleados_desde_usuarios ya garantiza que
    todo Usuario tiene su Empleado asociado."""
    Riesgo = apps.get_model('riesgos', 'Riesgo')
    TratamientoRiesgo = apps.get_model('riesgos', 'TratamientoRiesgo')

    for riesgo in Riesgo.objects.prefetch_related('propietarios_riesgo').all():
        for usuario in riesgo.propietarios_riesgo.all():
            if usuario.empleado_id:
                riesgo.propietarios_riesgo_empleado.add(usuario.empleado_id)

    for tratamiento in TratamientoRiesgo.objects.prefetch_related('responsables').all():
        for usuario in tratamiento.responsables.all():
            if usuario.empleado_id:
                tratamiento.responsables_empleado.add(usuario.empleado_id)


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_seed_empleados_desde_usuarios'),
        ('riesgos', '0022_remove_tratamientoriesgo_descripcion'),
    ]

    operations = [
        migrations.AddField(
            model_name='riesgo',
            name='propietarios_riesgo_empleado',
            field=models.ManyToManyField(
                blank=True,
                db_table='riesgoPropietariosEmpleado',
                related_name='riesgos_propios',
                to='accounts.empleado',
                verbose_name='Propietarios del riesgo',
            ),
        ),
        migrations.AddField(
            model_name='tratamientoriesgo',
            name='responsables_empleado',
            field=models.ManyToManyField(
                blank=True,
                db_table='tratamientoRiesgoResponsablesEmpleado',
                related_name='tratamientos_asignados',
                to='accounts.empleado',
                verbose_name='Responsables',
            ),
        ),
        migrations.RunPython(copiar_propietarios_y_responsables, migrations.RunPython.noop),
        migrations.RemoveField(model_name='riesgo', name='propietarios_riesgo'),
        migrations.RemoveField(model_name='tratamientoriesgo', name='responsables'),
        migrations.RenameField(
            model_name='riesgo', old_name='propietarios_riesgo_empleado', new_name='propietarios_riesgo'
        ),
        migrations.RenameField(
            model_name='tratamientoriesgo', old_name='responsables_empleado', new_name='responsables'
        ),
    ]
