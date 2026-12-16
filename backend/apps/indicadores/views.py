from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

from apps.core.views import DescargaArchivoMixin

from .excel_builder_matriz import generar_matriz_indicadores_xlsx
from .models import Indicador, SeguimientoIndicador
from .serializers import IndicadorSerializer, SeguimientoIndicadorSerializer


class IndicadorViewSet(viewsets.ModelViewSet):
    queryset = Indicador.objects.prefetch_related('seguimientos').all()
    serializer_class = IndicadorSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['tipo', 'frecuencia']
    search_fields = ['codigo', 'nombre', 'objetivo', 'descripcion']
    ordering_fields = ['codigo']

    @action(detail=False, methods=['get'], url_path='matriz-xlsx')
    def matriz_xlsx(self, request):
        tipos = request.query_params.getlist('tipo')
        frecuencias = request.query_params.getlist('frecuencia')
        buffer = generar_matriz_indicadores_xlsx(tipos=tipos, frecuencias=frecuencias)
        respuesta = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        respuesta['Content-Disposition'] = 'attachment; filename="MT-440-16_Matriz_de_indicadores.xlsx"'
        return respuesta


class SeguimientoIndicadorViewSet(DescargaArchivoMixin, viewsets.ModelViewSet):
    queryset = SeguimientoIndicador.objects.select_related('indicador').all()
    serializer_class = SeguimientoIndicadorSerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['indicador']
    ordering_fields = ['fecha_cargue']
    campo_archivo = 'archivo_soporte'
