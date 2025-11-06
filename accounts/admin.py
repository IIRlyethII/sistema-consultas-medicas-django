"""
=== CONFIGURACIÓN ADMIN USUARIOS ===
App: accounts

PROPÓSITO: Interface administrativa clara y funcional para gestión de usuarios
- Configuración optimizada para demo académico
- Filtros y búsquedas útiles para evaluación
- Campos organizados de forma intuitiva
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Paciente, Medico


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """
    Configuración admin para modelo Usuario personalizado
    
    HEREDA: UserAdmin de Django (funcionalidad completa de usuarios)
    AGREGA: Campos específicos del dominio médico
    """
    
    # Campos mostrados en lista principal
    list_display = ['username', 'get_full_name', 'email', 'rol', 'is_active', 'fecha_registro']
    
    # Filtros laterales para búsqueda rápida
    list_filter = ['rol', 'is_active', 'is_staff', 'fecha_registro']
    
    # Búsqueda por texto
    search_fields = ['username', 'first_name', 'last_name', 'email', 'documento_identidad']
    
    # Campos ordenables
    ordering = ['-fecha_registro']
    
    # Organización de campos en formulario de edición
    fieldsets = list(UserAdmin.fieldsets) + [
        ('Información Adicional', {
            'fields': ('documento_identidad', 'telefono', 'rol')
        }),
    ]
    
    # Campos en formulario de creación
    add_fieldsets = list(UserAdmin.add_fieldsets) + [
        ('Información Adicional', {
            'fields': ('email', 'first_name', 'last_name', 'documento_identidad', 'telefono', 'rol')
        }),
    ]
    
    # ACADÉMICO: Acciones personalizadas para demo
    actions = ['activar_usuarios', 'desactivar_usuarios']
    
    @admin.action(description="Activar usuarios seleccionados")
    def activar_usuarios(self, request, queryset):
        """Acción para activar usuarios masivamente"""
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} usuarios activados correctamente.')
    
    @admin.action(description="Desactivar usuarios seleccionados")
    def desactivar_usuarios(self, request, queryset):
        """Acción para desactivar usuarios masivamente"""
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} usuarios desactivados correctamente.')


@admin.register(Paciente)  
class PacienteAdmin(admin.ModelAdmin):
    """
    Configuración admin para Pacientes
    
    ENFOQUE: Vista simplificada con información relevante
    """
    
    list_display = ['get_nombre_completo', 'edad', 'prevision', 'get_email', 'get_telefono']
    list_filter = ['prevision', 'fecha_nacimiento']
    search_fields = ['usuario__first_name', 'usuario__last_name', 'usuario__email', 'usuario__documento_identidad']
    
    # Campos readonly calculados
    readonly_fields = ['edad']
    
    # Organización de campos
    fieldsets = [
        ('Información Personal', {
            'fields': ('usuario', 'fecha_nacimiento', 'direccion')
        }),
        ('Información Médica', {
            'fields': ('prevision',)
        }),
    ]
    
    # OPTIMIZACIÓN: Reducir queries N+1 con select_related
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('usuario')
    
    # Métodos para mostrar información del usuario relacionado
    @admin.display(description='Nombre Completo', ordering='usuario__first_name')
    def get_nombre_completo(self, obj):
        return obj.usuario.get_full_name()
    
    @admin.display(description='Email', ordering='usuario__email')
    def get_email(self, obj):
        return obj.usuario.email
    
    @admin.display(description='Teléfono')
    def get_telefono(self, obj):
        return obj.usuario.telefono


@admin.register(Medico)
class MedicoAdmin(admin.ModelAdmin):
    """
    Configuración admin para Médicos
    
    ENFOQUE: Información profesional y especialidad
    """
    
    list_display = ['get_nombre_completo', 'especialidad', 'numero_colegiado', 'get_email', 'get_activo']
    list_filter = ['especialidad', 'usuario__is_active']
    search_fields = ['usuario__first_name', 'usuario__last_name', 'numero_colegiado', 'especialidad__nombre']
    
    fieldsets = [
        ('Información Personal', {
            'fields': ('usuario',)
        }),
        ('Información Profesional', {
            'fields': ('especialidad', 'numero_colegiado')
        }),
    ]
    
    # OPTIMIZACIÓN: Reducir queries con select_related
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('usuario', 'especialidad')
    
    # Métodos de visualización
    @admin.display(description='Médico', ordering='usuario__first_name')
    def get_nombre_completo(self, obj):
        return f"Dr. {obj.usuario.get_full_name()}"
    
    @admin.display(description='Email')
    def get_email(self, obj):
        return obj.usuario.email
    
    @admin.display(description='Activo', boolean=True)
    def get_activo(self, obj):
        return obj.usuario.is_active
