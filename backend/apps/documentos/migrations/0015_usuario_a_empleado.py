from django.db import migrations, models


def copiar_propietario_y_aprobado_por(apps, schema_editor):
    """Traduce el propietario/aprobado-por de cada Documento (hasta ahora un Usuario,
    uno solo) a su Empleado vinculado, como primer (y por ahora único) integrante de
    las nuevas listas `propietarios`/`aprobadores` — mismo criterio de traducción que
    riesgos/migrations/0023_usuario_a_empleado.py."""
    Documento = apps.get_model('documentos', 'Documento')

    for documento in Documento.objects.all():
        if documento.propietario_id and documento.propietario.empleado_id:
            documento.propietarios.add(documento.propietario.empleado_id)
        if documento.aprobado_por_id and documento.aprobado_por.empleado_id:
            documento.aprobadores.add(documento.aprobado_por.empleado_id)


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_seed_empleados_desde_usuarios'),
        ('documentos', '0014_alter_documento_tipo'),
    ]

    operations = [
        migrations.AddField(
            model_name='documento',
            name='propietarios',
            field=models.ManyToManyField(
                blank=True, db_table='documentoPropietarios', related_name='documentos_propios', to='accounts.empleado'
            ),
        ),
        migrations.AddField(
            model_name='documento',
            name='aprobadores',
            field=models.ManyToManyField(
                blank=True, db_table='documentoAprobadores', related_name='documentos_aprobados', to='accounts.empleado'
            ),
        ),
        migrations.RunPython(copiar_propietario_y_aprobado_por, migrations.RunPython.noop),
        migrations.RemoveField(model_name='documento', name='propietario'),
        migrations.RemoveField(model_name='documento', name='aprobado_por'),
    ]
