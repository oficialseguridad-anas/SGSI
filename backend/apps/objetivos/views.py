from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

from apps.core.views import DescargaArchivoMixin

from .excel_builder_ficha import generar_ficha_objetivos_xlsx
from .models import ActividadObjetivo, ArchivoAdjuntoActividad, Objetivo, SeguimientoActividadObjetivo
from .serializers import (
    ActividadObjetivoSerializer,
    ArchivoAdjuntoActividadSerializer,
    ObjetivoSerializer,
    SeguimientoActividadObjetivoSerializer,
)


class ObjetivoViewSet(viewsets.ModelViewSet):
    queryset = Objetivo.objects.prefetch_related(
        'procesos_asociados', 'indicadores', 'actividades', 'actividades__seguimientos__archivos_adjuntos'
    ).all()
    serializer_class = ObjetivoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    search_fields = ['objetivo', 'componente_politica', 'responsables_seguimiento']

    @action(detail=False, methods=['get'], url_path='ficha-xlsx')
    def ficha_xlsx(self, request):
        objetivos_ids = request.query_params.getlist('objetivo')
        anio = request.query_params.get('anio')
        buffer = generar_ficha_objetivos_xlsx(objetivos_ids=objetivos_ids, anio=int(anio) if anio else None)
        respuesta = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        respuesta['Content-Disposition'] = 'attachment; filename="FO-860-16_Ficha_tecnica_objetivos.xlsx"'
        return respuesta


class ActividadObjetivoViewSet(viewsets.ModelViewSet):
    queryset = ActividadObjetivo.objects.select_related('objetivo').prefetch_related(
        'seguimientos__archivos_adjuntos'
    ).all()
    serializer_class = ActividadObjetivoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['objetivo']


class SeguimientoActividadObjetivoViewSet(viewsets.ModelViewSet):
    queryset = SeguimientoActividadObjetivo.objects.select_related('actividad').prefetch_related(
        'archivos_adjuntos'
    ).all()
    serializer_class = SeguimientoActividadObjetivoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['actividad']


class ArchivoAdjuntoActividadViewSet(DescargaArchivoMixin, viewsets.ModelViewSet):
    queryset = ArchivoAdjuntoActividad.objects.select_related('seguimiento').all()
    serializer_class = ArchivoAdjuntoActividadSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['seguimiento']
