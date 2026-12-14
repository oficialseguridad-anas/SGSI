from rest_framework import serializers

from .models import ArchivoAdjuntoTratamiento, Amenaza, Riesgo, SeguimientoTratamientoRiesgo, TratamientoRiesgo


class AmenazaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenaza
        fields = ['id', 'nombre', 'descripcion', 'origen']


class ArchivoAdjuntoTratamientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArchivoAdjuntoTratamiento
        fields = ['id', 'seguimiento', 'archivo', 'subido_en']
        read_only_fields = ['id', 'subido_en']


class SeguimientoTratamientoRiesgoSerializer(serializers.ModelSerializer):
    archivos_adjuntos = ArchivoAdjuntoTratamientoSerializer(many=True, read_only=True)
    nivel_de_riesgo_residual = serializers.SerializerMethodField()
    estado = serializers.ChoiceField(choices=TratamientoRiesgo.Estado.choices, read_only=True)

    class Meta:
        model = SeguimientoTratamientoRiesgo
        fields = [
            'id', 'tratamiento', 'periodo', 'plazo', 'fecha_cierre', 'notas',
            'probabilidad_residual', 'impacto_residual', 'riesgo_residual', 'nivel_de_riesgo_residual',
            'archivos_adjuntos', 'estado', 'creado_en', 'actualizado_en',
        ]
        read_only_fields = ['id', 'riesgo_residual', 'creado_en', 'actualizado_en']

    def get_nivel_de_riesgo_residual(self, obj):
        nivel = obj.nivel_de_riesgo_residual
        return nivel.value if nivel else None


class TratamientoRiesgoSerializer(serializers.ModelSerializer):
    responsables_nombres = serializers.SerializerMethodField()
    archivos_adjuntos = ArchivoAdjuntoTratamientoSerializer(many=True, read_only=True)
    riesgo_residual = serializers.IntegerField(read_only=True, allow_null=True)
    nivel_de_riesgo_residual = serializers.SerializerMethodField()
    estado = serializers.ChoiceField(choices=TratamientoRiesgo.Estado.choices, read_only=True)
    seguimientos_count = serializers.IntegerField(source='seguimientos.count', read_only=True)
    periodo_actual = serializers.CharField(read_only=True)
    seguimiento_al_dia = serializers.BooleanField(read_only=True)
    periodos_atrasados_adicionales = serializers.IntegerField(read_only=True)

    class Meta:
        model = TratamientoRiesgo
        fields = [
            'id', 'riesgo', 'opcion', 'accion_mitigacion', 'recursos_necesarios',
            'responsables', 'responsables_nombres', 'evidencias_esperadas', 'frecuencia',
            'archivos_adjuntos', 'riesgo_residual', 'nivel_de_riesgo_residual', 'estado',
            'seguimientos_count', 'periodo_actual', 'seguimiento_al_dia', 'periodos_atrasados_adicionales',
            'creado_en', 'actualizado_en',
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en']

    def get_nivel_de_riesgo_residual(self, obj):
        nivel = obj.nivel_de_riesgo_residual
        return nivel.value if nivel else None

    def get_responsables_nombres(self, obj):
        return [u.nombre_completo for u in obj.responsables.all()]


class RiesgoSerializer(serializers.ModelSerializer):
    activos_nombres = serializers.SerializerMethodField()
    amenaza_nombre = serializers.CharField(source='amenaza.nombre', read_only=True)
    amenaza_descripcion = serializers.CharField(source='amenaza.descripcion', read_only=True)
    propietarios_nombres = serializers.SerializerMethodField()
    nivel_de_riesgo = serializers.CharField(read_only=True)
    tratamientos = TratamientoRiesgoSerializer(many=True, read_only=True)

    class Meta:
        model = Riesgo
        fields = [
            'id', 'codigo', 'activos', 'activos_nombres', 'amenaza', 'amenaza_nombre', 'amenaza_descripcion',
            'descripcion', 'probabilidad', 'impacto', 'riesgo_inherente', 'nivel_de_riesgo',
            'propietarios_riesgo', 'propietarios_nombres', 'controles', 'esta_activo',
            'fecha_identificacion', 'tratamientos', 'creado_en', 'actualizado_en',
        ]
        read_only_fields = [
            'id', 'codigo', 'riesgo_inherente', 'fecha_identificacion', 'creado_en', 'actualizado_en',
        ]

    def get_activos_nombres(self, obj):
        return [f'{a.codigo} - {a.nombre}' for a in obj.activos.all()]

    def get_propietarios_nombres(self, obj):
        return [u.nombre_completo for u in obj.propietarios_riesgo.all()]

    def validate_activos(self, value):
        if not value:
            raise serializers.ValidationError('Selecciona al menos un activo.')
        return value
