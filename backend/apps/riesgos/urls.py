from rest_framework.routers import DefaultRouter

from .views import (
    ArchivoAdjuntoTratamientoViewSet,
    AmenazaViewSet,
    RiesgoViewSet,
    SeguimientoTratamientoRiesgoViewSet,
    TratamientoRiesgoViewSet,
)

router = DefaultRouter()
router.register('amenazas', AmenazaViewSet, basename='amenaza')
router.register('riesgos', RiesgoViewSet, basename='riesgo')
router.register('tratamientos-riesgo', TratamientoRiesgoViewSet, basename='tratamientoriesgo')
router.register(
    'seguimientos-tratamiento-riesgo', SeguimientoTratamientoRiesgoViewSet, basename='seguimientotratamientoriesgo'
)
router.register('archivos-adjuntos-tratamiento', ArchivoAdjuntoTratamientoViewSet, basename='archivoadjuntotratamiento')

urlpatterns = router.urls
