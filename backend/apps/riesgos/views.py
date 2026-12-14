from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

from apps.core.views import DescargaArchivoMixin

from .excel_builder_matriz import generar_matriz_riesgos_xlsx
from .models import ArchivoAdjuntoTratamiento, Amenaza, Riesgo, SeguimientoTratamientoRiesgo, TratamientoRiesgo
from .serializers import (
    AmenazaSerializer,
    ArchivoAdjuntoTratamientoSerializer,
    RiesgoSerializer,
    SeguimientoTratamientoRiesgoSerializer,
    TratamientoRiesgoSerializer,
)


class AmenazaViewSet(viewsets.ModelViewSet):
    queryset = Amenaza.objects.all()
    serializer_class = AmenazaSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['origen']
    search_fields = ['nombre', 'descripcion']


class RiesgoViewSet(viewsets.ModelViewSet):
    queryset = Riesgo.objects.select_related('amenaza').prefetch_related(
        'activos', 'tratamientos__seguimientos__archivos_adjuntos', 'controles', 'propietarios_riesgo'
    ).all()
    serializer_class = RiesgoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['esta_activo', 'activos', 'amenaza', 'propietarios_riesgo']
    search_fields = ['codigo', 'descripcion', 'activos__nombre']
    ordering_fields = ['riesgo_inherente', 'fecha_identificacion', 'codigo']

    @action(detail=False, methods=['get'], url_path='matriz-xlsx')
    def matriz_xlsx(self, request):
        niveles = request.query_params.getlist('nivel')
        estados = request.query_params.getlist('estado')
        buffer = generar_matriz_riesgos_xlsx(niveles=niveles, estados=estados)
        respuesta = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        respuesta['Content-Disposition'] = 'attachment; filename="FO-440-14_Matriz_de_riesgos_por_activo.xlsx"'
        return respuesta


class TratamientoRiesgoViewSet(viewsets.ModelViewSet):
    queryset = TratamientoRiesgo.objects.select_related('riesgo').prefetch_related(
        'seguimientos__archivos_adjuntos', 'responsables'
    ).all()
    serializer_class = TratamientoRiesgoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['riesgo', 'opcion', 'responsables']
    ordering_fields = ['creado_en']


class SeguimientoTratamientoRiesgoViewSet(viewsets.ModelViewSet):
    queryset = SeguimientoTratamientoRiesgo.objects.select_related('tratamiento').prefetch_related(
        'archivos_adjuntos'
    ).all()
    serializer_class = SeguimientoTratamientoRiesgoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['tratamiento']
    ordering_fields = ['plazo']


class ArchivoAdjuntoTratamientoViewSet(DescargaArchivoMixin, viewsets.ModelViewSet):
    queryset = ArchivoAdjuntoTratamiento.objects.select_related('seguimiento').all()
    serializer_class = ArchivoAdjuntoTratamientoSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['seguimiento']
