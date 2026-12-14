from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

from apps.core.views import DescargaArchivoMixin

from .excel_builder_matriz import generar_matriz_incidentes_xlsx
from .models import ArchivoAdjuntoIncidente, Incidente
from .serializers import ArchivoAdjuntoIncidenteSerializer, IncidenteSerializer


class IncidenteViewSet(viewsets.ModelViewSet):
    queryset = Incidente.objects.select_related('responsable', 'registrado_por').prefetch_related(
        'archivos_adjuntos'
    ).all()
    serializer_class = IncidenteSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['tipo', 'responsable', 'registrado_por']
    search_fields = ['codigo', 'nombre_evento', 'descripcion']
    ordering_fields = ['fecha', 'hora', 'codigo']

    @action(detail=False, methods=['get'], url_path='matriz-xlsx')
    def matriz_xlsx(self, request):
        tipos = request.query_params.getlist('tipo')
        buffer = generar_matriz_incidentes_xlsx(tipos=tipos)
        respuesta = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        respuesta['Content-Disposition'] = 'attachment; filename="MT-860-09_Matriz_de_incidentes.xlsx"'
        return respuesta


class ArchivoAdjuntoIncidenteViewSet(DescargaArchivoMixin, viewsets.ModelViewSet):
    queryset = ArchivoAdjuntoIncidente.objects.select_related('incidente').all()
    serializer_class = ArchivoAdjuntoIncidenteSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['incidente']
