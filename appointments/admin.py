"""
=== CONFIGURACIÓN ADMIN CITAS Y AGENDA ===
App: appointments

PROPÓSITO: Gestión completa de citas médicas y agenda
- Interface clara para administrar citas
- Filtros útiles para búsqueda rápida
- Acciones administrativas importantes
"""

from django.contrib import admin
from django.utils import timezone
from .models import Agenda, Cita


@admin.register(Agenda)
class AgendaAdmin(admin.ModelAdmin):
    """
    Configuración admin para Slots de Agenda
    
    ENFOQUE: Gestión de disponibilidad médica
    """
    
    list_display = ['medico', 'fecha', 'hora_inicio', 'hora_fin', 'duracion_minutos', 'disponible']
    list_filter = ['disponible', 'fecha', 'medico__especialidad']
    search_fields = ['medico__usuario__first_name', 'medico__usuario__last_name']
    list_editable = ['disponible']
    date_hierarchy = 'fecha'
    
    fieldsets = [
        ('Información Básica', {
            'fields': ('medico', 'fecha')
        }),
        ('Horario', {
            'fields': ('hora_inicio', 'hora_fin')
        }),
        ('Estado', {
            'fields': ('disponible', 'observaciones')
        }),
    ]
    
    readonly_fields = ['duracion_minutos', 'fecha_creacion', 'fecha_modificacion']
    
    # Ordenamiento por defecto
    ordering = ['-fecha', 'hora_inicio']
    
    # OPTIMIZACIÓN: Reducir queries N+1
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('medico__usuario', 'medico__especialidad')


@admin.register(Cita)  
class CitaAdmin(admin.ModelAdmin):
    """
    Configuración admin para Citas Médicas
    
    ENFOQUE: Gestión completa del flujo de citas
    """
    
    list_display = [
        'get_paciente_nombre', 'get_medico_nombre', 'fecha', 'hora_inicio', 
        'estado', 'canal_reserva', 'fecha_creacion'
    ]
    
    list_filter = [
        'estado', 'canal_reserva', 'fecha', 
        'medico__especialidad', 'fecha_creacion'
    ]
    
    search_fields = [
        'paciente__usuario__first_name', 'paciente__usuario__last_name',
        'medico__usuario__first_name', 'medico__usuario__last_name',
        'motivo_consulta'
    ]
    
    list_editable = ['estado']
    date_hierarchy = 'fecha'
    
    fieldsets = [
        ('Información de la Cita', {
            'fields': ('paciente', 'medico', 'fecha', 'hora_inicio')
        }),
        ('Estado y Canal', {
            'fields': ('estado', 'canal_reserva')
        }),
        ('Detalles', {
            'fields': ('motivo_consulta', 'observaciones')
        }),
        ('Auditoría', {
            'fields': ('fecha_creacion', 'fecha_modificacion'),
            'classes': ('collapse',)  # Sección colapsable
        }),
    ]
    
    readonly_fields = ['fecha_creacion', 'fecha_modificacion']
    
    # Ordenamiento por defecto (más recientes primero)
    ordering = ['-fecha', '-hora_inicio']
    
    # OPTIMIZACIÓN: Reducir queries N+1
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'paciente__usuario', 'medico__usuario', 'medico__especialidad'
        )
    
    # Métodos de visualización
    @admin.display(description='Paciente', ordering='paciente__usuario__first_name')
    def get_paciente_nombre(self, obj):
        return obj.paciente.usuario.get_full_name()
    
    @admin.display(description='Médico', ordering='medico__usuario__first_name')
    def get_medico_nombre(self, obj):
        return f"Dr. {obj.medico.usuario.get_full_name()}"
    
    # ACADÉMICO: Acciones personalizadas útiles
    actions = ['confirmar_citas', 'cancelar_citas', 'marcar_atendidas']
    
    @admin.action(description="Confirmar citas seleccionadas")
    def confirmar_citas(self, request, queryset):
        """Confirma citas seleccionadas masivamente"""
        count = queryset.filter(estado='PENDIENTE').update(estado='CONFIRMADA')
        self.message_user(request, f'{count} citas confirmadas correctamente.')
    
    @admin.action(description="Cancelar citas seleccionadas")
    def cancelar_citas(self, request, queryset):
        """Cancela citas seleccionadas"""
        count = queryset.filter(estado__in=['PENDIENTE', 'CONFIRMADA']).update(estado='CANCELADA')
        self.message_user(request, f'{count} citas canceladas correctamente.')
    
    @admin.action(description="Marcar como atendidas")
    def marcar_atendidas(self, request, queryset):
        """Marca citas como atendidas"""
        count = queryset.filter(estado='CONFIRMADA').update(estado='ATENDIDA')
        self.message_user(request, f'{count} citas marcadas como atendidas.')
