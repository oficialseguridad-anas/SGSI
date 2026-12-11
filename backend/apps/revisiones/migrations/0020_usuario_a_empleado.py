import django.db.models.deletion
from django.db import migrations, models


def copiar_revisores_y_responsables(apps, schema_editor):
    """Traduce cada revisor/responsable de las revisiones del Anexo A y de Personas
    (hasta ahora un Usuario) a su Empleado vinculado — mismo criterio que
    incidentes/migrations/0002_responsable_empleado_en_vez_de_usuario.py."""
    RevisionOrganizacionales = apps.get_model('revisiones', 'RevisionOrganizacionales')
    RevisionFisicos = apps.get_model('revisiones', 'RevisionFisicos')
    RevisionTecnologicos = apps.get_model('revisiones', 'RevisionTecnologicos')
    RevisionPersonas = apps.get_model('revisiones', 'RevisionPersonas')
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

    for revision in RevisionOrganizacionales.objects.all():
        revision.revisor_empleado_id = empleado_id_para(revision.revisor_id)
        revision.responsable_empleado_id = empleado_id_para(revision.responsable_id)
        revision.save(update_fields=['revisor_empleado', 'responsable_empleado'])

    for revision in RevisionFisicos.objects.all():
        revision.revisor_empleado_id = empleado_id_para(revision.revisor_id)
        revision.responsable_empleado_id = empleado_id_para(revision.responsable_id)
        revision.save(update_fields=['revisor_empleado', 'responsable_empleado'])

    for revision in RevisionTecnologicos.objects.all():
        revision.revisor_empleado_id = empleado_id_para(revision.revisor_id)
        revision.responsable_empleado_id = empleado_id_para(revision.responsable_id)
        revision.save(update_fields=['revisor_empleado', 'responsable_empleado'])

    for revision in RevisionPersonas.objects.all():
        revision.revisor_empleado_id = empleado_id_para(revision.revisor_id)
        revision.responsable_talento_humano_empleado_id = empleado_id_para(revision.responsable_talento_humano_id)
        revision.responsable_tecnologia_empleado_id = empleado_id_para(revision.responsable_tecnologia_id)
        revision.save(
            update_fields=[
                'revisor_empleado',
                'responsable_talento_humano_empleado',
                'responsable_tecnologia_empleado',
            ]
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0008_seed_empleados_desde_usuarios'),
        ('revisiones', '0019_alter_respuestachecklistfisicos_resultado_and_more'),
    ]

    operations = [
        # --- Campos temporales (uno por cada FK a reemplazar) ---------------------
        migrations.AddField(
            model_name='revisionorganizacionales',
            name='revisor_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='%(class)s_como_revisor', to='accounts.empleado',
                verbose_name='Revisor / Oficial de Seguridad', db_column='revisorEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionorganizacionales',
            name='responsable_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_organizacionales_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Gestión de Procesos', db_column='responsableEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionfisicos',
            name='revisor_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='%(class)s_como_revisor', to='accounts.empleado',
                verbose_name='Revisor / Oficial de Seguridad', db_column='revisorEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionfisicos',
            name='responsable_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_fisicos_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Infraestructura y Recursos Físicos', db_column='responsableEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisiontecnologicos',
            name='revisor_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='%(class)s_como_revisor', to='accounts.empleado',
                verbose_name='Revisor / Oficial de Seguridad', db_column='revisorEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisiontecnologicos',
            name='responsable_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_tecnologicos_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Tecnología', db_column='responsableEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionpersonas',
            name='revisor_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_revisor', to='accounts.empleado',
                verbose_name='Revisor / Oficial de Seguridad', db_column='revisorEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionpersonas',
            name='responsable_talento_humano_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_talento_humano', to='accounts.empleado',
                verbose_name='Responsable de Talento Humano', db_column='responsableTalentoHumanoEmpleadoIdTmp',
            ),
        ),
        migrations.AddField(
            model_name='revisionpersonas',
            name='responsable_tecnologia_empleado',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_tecnologia', to='accounts.empleado',
                verbose_name='Responsable de Tecnología', db_column='responsableTecnologiaEmpleadoIdTmp',
            ),
        ),
        # --- Copiar datos -----------------------------------------------------------
        migrations.RunPython(copiar_revisores_y_responsables, migrations.RunPython.noop),
        # --- Quitar los campos viejos (Usuario) y renombrar los nuevos --------------
        migrations.RemoveField(model_name='revisionorganizacionales', name='revisor'),
        migrations.RemoveField(model_name='revisionorganizacionales', name='responsable'),
        migrations.RemoveField(model_name='revisionfisicos', name='revisor'),
        migrations.RemoveField(model_name='revisionfisicos', name='responsable'),
        migrations.RemoveField(model_name='revisiontecnologicos', name='revisor'),
        migrations.RemoveField(model_name='revisiontecnologicos', name='responsable'),
        migrations.RemoveField(model_name='revisionpersonas', name='revisor'),
        migrations.RemoveField(model_name='revisionpersonas', name='responsable_talento_humano'),
        migrations.RemoveField(model_name='revisionpersonas', name='responsable_tecnologia'),
        migrations.RenameField(model_name='revisionorganizacionales', old_name='revisor_empleado', new_name='revisor'),
        migrations.RenameField(
            model_name='revisionorganizacionales', old_name='responsable_empleado', new_name='responsable'
        ),
        migrations.RenameField(model_name='revisionfisicos', old_name='revisor_empleado', new_name='revisor'),
        migrations.RenameField(model_name='revisionfisicos', old_name='responsable_empleado', new_name='responsable'),
        migrations.RenameField(model_name='revisiontecnologicos', old_name='revisor_empleado', new_name='revisor'),
        migrations.RenameField(
            model_name='revisiontecnologicos', old_name='responsable_empleado', new_name='responsable'
        ),
        migrations.RenameField(model_name='revisionpersonas', old_name='revisor_empleado', new_name='revisor'),
        migrations.RenameField(
            model_name='revisionpersonas',
            old_name='responsable_talento_humano_empleado',
            new_name='responsable_talento_humano',
        ),
        migrations.RenameField(
            model_name='revisionpersonas',
            old_name='responsable_tecnologia_empleado',
            new_name='responsable_tecnologia',
        ),
        # --- Ajuste final: quitar null=True y fijar el db_column definitivo --------
        migrations.AlterField(
            model_name='revisionorganizacionales',
            name='revisor',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT, related_name='%(class)s_como_revisor',
                to='accounts.empleado', verbose_name='Revisor / Oficial de Seguridad', db_column='revisorId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionorganizacionales',
            name='responsable',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_organizacionales_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Gestión de Procesos', db_column='responsableId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionfisicos',
            name='revisor',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT, related_name='%(class)s_como_revisor',
                to='accounts.empleado', verbose_name='Revisor / Oficial de Seguridad', db_column='revisorId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionfisicos',
            name='responsable',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_fisicos_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Infraestructura y Recursos Físicos', db_column='responsableId',
            ),
        ),
        migrations.AlterField(
            model_name='revisiontecnologicos',
            name='revisor',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT, related_name='%(class)s_como_revisor',
                to='accounts.empleado', verbose_name='Revisor / Oficial de Seguridad', db_column='revisorId',
            ),
        ),
        migrations.AlterField(
            model_name='revisiontecnologicos',
            name='responsable',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_tecnologicos_como_responsable', to='accounts.empleado',
                verbose_name='Responsable de Tecnología', db_column='responsableId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionpersonas',
            name='revisor',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_revisor', to='accounts.empleado',
                verbose_name='Revisor / Oficial de Seguridad', db_column='revisorId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionpersonas',
            name='responsable_talento_humano',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_talento_humano', to='accounts.empleado',
                verbose_name='Responsable de Talento Humano', db_column='responsableTalentoHumanoId',
            ),
        ),
        migrations.AlterField(
            model_name='revisionpersonas',
            name='responsable_tecnologia',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='revisiones_personas_como_tecnologia', to='accounts.empleado',
                verbose_name='Responsable de Tecnología', db_column='responsableTecnologiaId',
            ),
        ),
    ]
