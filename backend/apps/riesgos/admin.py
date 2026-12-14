from django.contrib import admin

from .models import ArchivoAdjuntoTratamiento, Amenaza, Riesgo, SeguimientoTratamientoRiesgo, TratamientoRiesgo


@admin.register(Amenaza)
class AmenazaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'origen']
    list_filter = ['origen']
    search_fields = ['nombre']


class TratamientoRiesgoInline(admin.TabularInline):
    model = TratamientoRiesgo
    extra = 0
    autocomplete_fields = ['responsables']


@admin.register(Riesgo)
class RiesgoAdmin(admin.ModelAdmin):
    list_display = [
        'codigo', 'lista_activos', 'amenaza', 'riesgo_inherente', 'nivel_de_riesgo_display',
        'esta_activo', 'lista_propietarios',
    ]
    list_filter = ['esta_activo', 'amenaza']
    search_fields = ['codigo', 'descripcion', 'activos__nombre']
    autocomplete_fields = ['activos', 'amenaza', 'propietarios_riesgo', 'controles']
    readonly_fields = ['riesgo_inherente']
    inlines = [TratamientoRiesgoInline]

    @admin.display(description='Activos afectados')
    def lista_activos(self, obj):
        return ', '.join(a.codigo for a in obj.activos.all())

    @admin.display(description='Propietarios del riesgo')
    def lista_propietarios(self, obj):
        return ', '.join(u.nombre_completo for u in obj.propietarios_riesgo.all())

    @admin.display(description='Nivel de riesgo')
    def nivel_de_riesgo_display(self, obj):
        return obj.nivel_de_riesgo.label


@admin.register(TratamientoRiesgo)
class TratamientoRiesgoAdmin(admin.ModelAdmin):
    list_display = ['riesgo', 'opcion', 'frecuencia', 'estado']
    list_filter = ['opcion', 'frecuencia']
    search_fields = ['riesgo__codigo']
    autocomplete_fields = ['riesgo', 'responsables']
    readonly_fields = ['estado']


@admin.register(SeguimientoTratamientoRiesgo)
class SeguimientoTratamientoRiesgoAdmin(admin.ModelAdmin):
    list_display = ['tratamiento', 'periodo', 'plazo', 'estado']
    list_filter = ['tratamiento__riesgo']
    search_fields = ['tratamiento__riesgo__codigo', 'periodo']
    autocomplete_fields = ['tratamiento']
    readonly_fields = ['riesgo_residual', 'nivel_de_riesgo_residual_display', 'estado']

    @admin.display(description='Nivel de riesgo residual')
    def nivel_de_riesgo_residual_display(self, obj):
        nivel = obj.nivel_de_riesgo_residual if obj and obj.pk else None
        return nivel.label if nivel else '—'


@admin.register(ArchivoAdjuntoTratamiento)
class ArchivoAdjuntoTratamientoAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'seguimiento', 'subido_en']
    autocomplete_fields = ['seguimiento']
    readonly_fields = ['subido_en']
