"""
=== URLs PRINCIPALES DEL SISTEMA ===
clinicaProyect

ESTRUCTURA:
- /admin/              → Interface administrativa Django
- /api/                → APIs REST (Django REST Framework)  
- /api/appointments/   → APIs específicas de citas y agenda
- /api-auth/           → Autenticación de APIs (login/logout)
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions

urlpatterns = [
    # ✅ Interface administrativa
    path('admin/', admin.site.urls),
    
    # ✅ APIs REST - Appointments (citas y agenda)
    path('api/appointments/', include('appointments.api_urls')),
    
    # ✅ Autenticación para APIs (sesiones web)
    path('api-auth/', include('rest_framework.urls')),
]

# ✅ Configuración de títulos para el admin
admin.site.site_header = "🏥 Sistema de Consultas Médicas"
admin.site.site_title = "Clínica Admin"
admin.site.index_title = "Panel de Administración"
