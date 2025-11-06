"""
=== MODELOS DE CATÁLOGOS Y DATOS MAESTROS ===
App: catalog

PROPÓSITO: Gestionar información de referencia del sistema médico
- Especialidades médicas (cardiología, pediatría, etc.)
- Datos maestros que no cambian frecuentemente

PRINCIPIOS APLICADOS:
- ✅ Modelos simples y enfocados
- ✅ Validaciones de unicidad
- ✅ Campos descriptivos para UX
- ✅ Prepared para extensibilidad futura
"""

from django.db import models


class Especialidad(models.Model):
    """
    Especialidades médicas disponibles en la clínica
    
    PROPÓSITO: Categorizar médicos y permitir búsqueda por especialidad
    EJEMPLOS: Cardiología, Pediatría, Dermatología, etc.
    """
    
    nombre = models.CharField(
        max_length=80,
        unique=True,
        help_text="Nombre completo de la especialidad médica"
    )
    
    descripcion = models.TextField(
        blank=True,
        help_text="Descripción detallada de la especialidad (opcional)"
    )
    
    activa = models.BooleanField(
        default=True,
        help_text="Especialidad disponible para nuevas citas"
    )
    
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp automático de creación"
    )
    
    # OPTIMIZACIÓN: Campos adicionales futuros
    # icono = models.CharField(max_length=50, blank=True)  # Para UI
    # color = models.CharField(max_length=7, default="#007bff")  # Hex color
    # orden = models.PositiveIntegerField(default=0)  # Para ordenamiento custom
    
    class Meta:
        verbose_name = "Especialidad"
        verbose_name_plural = "Especialidades"
        ordering = ['nombre']  # Orden alfabético por defecto
    
    def __str__(self):
        return self.nombre
    
    def count_medicos_activos(self):
        """Cuenta médicos activos en esta especialidad"""
        # Importar aquí para evitar circular import
        from accounts.models import Medico
        return Medico.objects.filter(especialidad=self, usuario__is_active=True).count()
    
    # OPTIMIZACIÓN: Método para estadísticas
    # def count_citas_mes_actual(self):
    #     """Cuenta citas del mes actual en esta especialidad"""
    #     from datetime import date
    #     today = date.today()
    #     return self.medico_set.filter(
    #         cita__fecha__year=today.year,
    #         cita__fecha__month=today.month
    #     ).count()
