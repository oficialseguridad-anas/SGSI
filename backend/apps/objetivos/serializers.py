from rest_framework import serializers

from .models import ActividadObjetivo, ArchivoAdjuntoActividad, Objetivo, SeguimientoActividadObjetivo


class ArchivoAdjuntoActividadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArchivoAdjuntoActividad
        fields = ['id', 'seguimiento', 'archivo', 'subido_en']
        read_only_fields = ['id', 'subido_en']


class SeguimientoActividadObjetivoSerializer(serializers.ModelSerializer):
    archivos_adjuntos = ArchivoAdjuntoActividadSerializer(many=True, read_only=True)
    estado = serializers.ChoiceField(choices=ActividadObjetivo.EstadoEjecucion.choices, read_only=True)

    class Meta:
        model = SeguimientoActividadObjetivo
        fields = [
            'id', 'actividad', 'periodo', 'plazo', 'notas', 'estado', 'archivos_adjuntos',
            'creado_en', 'actualizado_en',
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en']


class ActividadObjetivoSerializer(serializers.ModelSerializer):
    estado_ejecucion = serializers.ChoiceField(choices=ActividadObjetivo.EstadoEjecucion.choices, read_only=True)
    seguimientos_count = serializers.IntegerField(source='seguimientos.count', read_only=True)
    periodo_actual = serializers.CharField(read_only=True)
    seguimiento_al_dia = serializers.BooleanField(read_only=True)
    periodos_atrasados_adicionales = serializers.IntegerField(read_only=True)

    class Meta:
        model = ActividadObjetivo
        fields = [
            'id', 'objetivo', 'actividad', 'responsables', 'recursos', 'periodo',
            'estado_ejecucion', 'seguimientos_count', 'periodo_actual', 'seguimiento_al_dia',
            'periodos_atrasados_adicionales', 'creado_en', 'actualizado_en',
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en']


class ObjetivoSerializer(serializers.ModelSerializer):
    procesos_nombres = serializers.SerializerMethodField()
    indicadores_codigos = serializers.SerializerMethodField()
    indicadores_nombres = serializers.SerializerMethodField()
    actividades = ActividadObjetivoSerializer(many=True, read_only=True)

    class Meta:
        model = Objetivo
        fields = [
            'id', 'objetivo', 'componente_politica', 'procesos_asociados', 'procesos_nombres',
            'responsables_seguimiento', 'indicador_desempeno', 'indicadores', 'indicadores_codigos',
            'indicadores_nombres', 'meta_indicador', 'actividades', 'creado_en', 'actualizado_en',
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en']

    def get_procesos_nombres(self, obj):
        return [p.nombre for p in obj.procesos_asociados.all()]

    def get_indicadores_codigos(self, obj):
        return [i.codigo for i in obj.indicadores.all()]

    def get_indicadores_nombres(self, obj):
        return [i.nombre for i in obj.indicadores.all()]
