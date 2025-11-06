"""
=== URLS API REST ===
App: appointments  

PROPÓSITO: Endpoints API para integración con frontend
- Rutas automáticas generadas por DRF Router
- Documentación automática con Swagger

ESTRUCTURA URLs:
- /api/agenda/          → Gestión de slots médicos
- /api/citas/           → Gestión de citas médicas
- /api/docs/            → Documentación interactiva
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import AgendaViewSet, CitaViewSet

# Router automático para ViewSets
router = DefaultRouter()
router.register(r'agenda', AgendaViewSet)
router.register(r'citas', CitaViewSet)

urlpatterns = [
    # Incluir todas las rutas del router
    path('', include(router.urls)),
]