"""
=== CONFIGURACIÓN ADMIN CATÁLOGOS ===
App: catalog

PROPÓSITO: Gestión simple de especialidades médicas
- Interface intuitiva para agregar/editar especialidades
- Datos maestros del sistema
"""

from django.contrib import admin
from .models import Especialidad


@admin.register(Especialidad)
class EspecialidadAdmin(admin.ModelAdmin):
    """
    Configuración admin para Especialidades Médicas
    
    ENFOQUE: Gestión simple y clara de datos maestros
    """
    
    list_display = ['nombre', 'activa', 'count_medicos_activos', 'fecha_creacion']
    list_filter = ['activa', 'fecha_creacion']
    search_fields = ['nombre', 'descripcion']
    list_editable = ['activa']  # Permite editar desde la lista
    
    fieldsets = [
        (None, {
            'fields': ('nombre', 'descripcion', 'activa')
        }),
    ]
    
    readonly_fields = ['fecha_creacion']
    
    # Ordenamiento por defecto
    ordering = ['nombre']
    
    # ACADÉMICO: Método personalizado para mostrar estadísticas
    @admin.display(description='Médicos Activos')
    def count_medicos_activos(self, obj):
        """Muestra cantidad de médicos activos en esta especialidad"""
        try:
            return obj.count_medicos_activos()
        except:
            return 0
