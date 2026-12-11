from django.contrib import admin

from .models import ActividadObjetivo, ArchivoAdjuntoActividad, Objetivo, SeguimientoActividadObjetivo


@admin.register(Objetivo)
class ObjetivoAdmin(admin.ModelAdmin):
    list_display = ['__str__']
    search_fields = ['objetivo', 'componente_politica', 'responsables_seguimiento']
    filter_horizontal = ['procesos_asociados', 'indicadores']


@admin.register(ActividadObjetivo)
class ActividadObjetivoAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'objetivo', 'periodo', 'estado_ejecucion']
    list_filter = ['objetivo', 'periodo']
    search_fields = ['actividad', 'responsables']


@admin.register(SeguimientoActividadObjetivo)
class SeguimientoActividadObjetivoAdmin(admin.ModelAdmin):
    list_display = ['actividad', 'periodo', 'plazo', 'estado']
    list_filter = ['actividad__objetivo']
    search_fields = ['actividad__actividad', 'periodo']
    autocomplete_fields = ['actividad']


@admin.register(ArchivoAdjuntoActividad)
class ArchivoAdjuntoActividadAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'seguimiento', 'subido_en']
