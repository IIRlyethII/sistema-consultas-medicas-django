"""
=== CONFIGURACIÓN ADMIN NOTIFICACIONES ===
App: notifications

PROPÓSITO: Monitoreo de envío de notificaciones
- Vista de cola de emails y SMS
- Seguimiento de éxitos y fallos
- Herramientas de reintentos
"""

from django.contrib import admin
from .models import Notificacion


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    """
    Configuración admin para Notificaciones
    
    ENFOQUE: Monitoreo y troubleshooting de comunicaciones
    """
    
    list_display = [
        'tipo', 'destinatario_email', 'canal', 'estado', 
        'intentos', 'fecha_creacion', 'fecha_envio'
    ]
    
    list_filter = [
        'tipo', 'canal', 'estado', 'fecha_creacion',
        'cita__medico__especialidad'
    ]
    
    search_fields = [
        'destinatario_email', 'asunto', 'cita__paciente__usuario__first_name',
        'cita__paciente__usuario__last_name'
    ]
    
    readonly_fields = [
        'fecha_creacion', 'fecha_envio', 'fecha_procesado'
    ]
    
    fieldsets = [
        ('Información Básica', {
            'fields': ('cita', 'tipo', 'canal')
        }),
        ('Destinatario', {
            'fields': ('destinatario_email', 'destinatario_telefono')
        }),
        ('Contenido', {
            'fields': ('asunto', 'mensaje')
        }),
        ('Control de Envío', {
            'fields': ('estado', 'intentos', 'max_intentos', 'error_detalle')
        }),
        ('Timestamps', {
            'fields': ('fecha_creacion', 'fecha_envio', 'fecha_procesado'),
            'classes': ('collapse',)
        }),
    ]
    
    # Ordenamiento por defecto (más recientes primero)
    ordering = ['-fecha_creacion']
    
    # Filtros de fecha jerárquicos
    date_hierarchy = 'fecha_creacion'
    
    # OPTIMIZACIÓN: Reducir queries N+1
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'cita__paciente__usuario', 'cita__medico__usuario'
        )
    
    # ACADÉMICO: Acciones útiles para gestión
    actions = ['reintentar_envio', 'marcar_como_enviado']
    
    @admin.action(description="Reintentar notificaciones fallidas")
    def reintentar_envio(self, request, queryset):
        """Reintenta envío de notificaciones fallidas"""
        count = 0
        for notif in queryset.filter(estado='FALLIDO'):
            if notif.puede_reintentar():
                notif.estado = 'PENDIENTE'
                notif.save()
                count += 1
        self.message_user(request, f'{count} notificaciones preparadas para reintento.')
    
    @admin.action(description="Marcar como enviadas")
    def marcar_como_enviado(self, request, queryset):
        """Marca notificaciones como enviadas manualmente"""
        count = queryset.filter(estado='PENDIENTE').update(estado='ENVIADO')
        self.message_user(request, f'{count} notificaciones marcadas como enviadas.')
