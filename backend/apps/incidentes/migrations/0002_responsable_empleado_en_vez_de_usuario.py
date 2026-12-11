import django.db.models.deletion
from django.db import migrations, models


def copiar_usuario_a_empleado(apps, schema_editor):
    """Traduce cada responsable/registrado_por (hasta ahora un Usuario) a su Empleado
    vinculado. Si algún Usuario no tuviera Empleado asociado (no se da hoy: los 3
    usuarios usados en los incidentes existentes sí lo tienen), se crea uno a partir de
    sus propios datos para no perder el registro."""
    Incidente = apps.get_model('incidentes', 'Incidente')
    Usuario = apps.get_model('accounts', 'Usuario')
    Empleado = apps.get_model('accounts', 'Empleado')

    cache_usuario_a_empleado = {}

    def empleado_id_para(usuario_id):
        if usuario_id in cache_usuario_a_empleado:
            return cache_usuario_a_empleado[usuario_id]
        usuario = Usuario.objects.filter(id=usuario_id).first()
        empleado_id = usuario.empleado_id if usuario else None
        if not empleado_id:
            empleado = Empleado.objects.create(
                nombre_completo=usuario.nombre_completo if usuario else 'Desconocido',
                cargo=usuario.cargo if usuario else '',
                correo=usuario.email if usuario else '',
            )
            empleado_id = empleado.id
        cache_usuario_a_empleado[usuario_id] = empleado_id
        return empleado_id

    for incidente in Incidente.objects.all():
        incidente.responsable_empleado_id = empleado_id_para(incidente.responsable_id)
        incidente.registrado_por_empleado_id = empleado_id_para(incidente.registrado_por_id)
        incidente.save(update_fields=['responsable_empleado', 'registrado_por_empleado'])


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_seed_empleados_desde_usuarios'),
        ('incidentes', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='incidente',
            name='responsable_empleado',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='incidentes_responsable',
                to='accounts.empleado',
                verbose_name='Responsable',
                db_column='responsableEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='incidente',
            name='registrado_por_empleado',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='incidentes_registrados',
                to='accounts.empleado',
                verbose_name='Registro por',
                db_column='registradoPorEmpleadoIdTmp',
            ),
        ),
        migrations.RunPython(copiar_usuario_a_empleado, migrations.RunPython.noop),
        migrations.RemoveField(model_name='incidente', name='responsable'),
        migrations.RemoveField(model_name='incidente', name='registrado_por'),
        migrations.RenameField(model_name='incidente', old_name='responsable_empleado', new_name='responsable'),
        migrations.RenameField(
            model_name='incidente', old_name='registrado_por_empleado', new_name='registrado_por'
        ),
        migrations.AlterField(
            model_name='incidente',
            name='responsable',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='incidentes_responsable',
                to='accounts.empleado',
                verbose_name='Responsable',
                db_column='responsableId',
            ),
        ),
        migrations.AlterField(
            model_name='incidente',
            name='registrado_por',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='incidentes_registrados',
                to='accounts.empleado',
                verbose_name='Registro por',
                db_column='registradoPorId',
            ),
        ),
    ]
