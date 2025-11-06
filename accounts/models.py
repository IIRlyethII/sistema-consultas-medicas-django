"""
=== MODELOS DE USUARIOS Y AUTENTICACIÓN ===
App: accounts

PROPÓSITO: Gestionar usuarios del sistema médico con roles diferenciados
- Usuario base (hereda de AbstractUser de Django)
- Paciente (perfil extendido para pacientes)  
- Médico (perfil extendido para profesionales)

PRINCIPIOS APLICADOS:
- ✅ Herencia de Django AbstractUser (buena práctica)
- ✅ Separación de responsabilidades por rol
- ✅ Relaciones 1:1 para perfiles extendidos
- ✅ Validaciones de negocio en modelos
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class Usuario(AbstractUser):
    """
    Usuario base del sistema con roles diferenciados
    
    EXTIENDE: AbstractUser de Django (incluye username, email, password, etc.)
    AGREGA: Campos específicos del dominio médico
    """
    
    # Opciones de rol en el sistema
    ROL_CHOICES = [
        ('PACIENTE', 'Paciente'),
        ('MEDICO', 'Médico'),
        ('ADMIN', 'Administrador'),
    ]
    
    # Campos específicos del dominio
    documento_identidad = models.CharField(
        max_length=20, 
        unique=True,
        help_text="RUT chileno o documento de identidad"
    )
    
    telefono = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\+?56\d{8,9}$', 'Formato: +56912345678')],
        help_text="Teléfono con código país (+56)"
    )
    
    rol = models.CharField(
        max_length=10,
        choices=ROL_CHOICES,
        default='PACIENTE',
        help_text="Rol determina permisos en el sistema"
    )
    
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp automático de registro"
    )
    
    # OPTIMIZACIÓN: Agregar campos de auditoría
    # ultima_actividad = models.DateTimeField(null=True, blank=True)
    # intentos_login_fallidos = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        # Índice compuesto para búsquedas frecuentes
        indexes = [
            models.Index(fields=['rol', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({dict(self.ROL_CHOICES).get(self.rol, self.rol)})"
    
    def es_paciente(self):
        """Helper para verificar rol de paciente"""
        return self.rol == 'PACIENTE'
    
    def es_medico(self):
        """Helper para verificar rol de médico"""
        return self.rol == 'MEDICO'


class Paciente(models.Model):
    """
    Perfil extendido para usuarios tipo Paciente
    
    RELACIÓN: 1:1 con Usuario
    PROPÓSITO: Información médica específica de pacientes
    """
    
    usuario = models.OneToOneField(
        Usuario, 
        on_delete=models.CASCADE,
        primary_key=True,
        help_text="Relación 1:1 con Usuario base"
    )
    
    fecha_nacimiento = models.DateField(
        help_text="Para cálculo de edad y validaciones"
    )
    
    direccion = models.TextField(
        max_length=200,
        help_text="Dirección completa para emergencias"
    )
    
    prevision = models.CharField(
        max_length=50,
        choices=[
            ('FONASA', 'FONASA'),
            ('ISAPRE', 'ISAPRE'), 
            ('PARTICULAR', 'Particular'),
        ],
        default='FONASA',
        help_text="Sistema de salud del paciente"
    )
    
    # OPTIMIZACIÓN: Campos adicionales médicos
    # alergias = models.TextField(blank=True)
    # medicamentos_actuales = models.TextField(blank=True)
    # contacto_emergencia = models.CharField(max_length=100, blank=True)
    
    class Meta:
        verbose_name = "Paciente"
        verbose_name_plural = "Pacientes"
    
    def clean(self):
        """Validaciones de negocio para pacientes"""
        from datetime import date
        from django.core.exceptions import ValidationError
        
        # Validar edad mínima de 18 años
        if self.fecha_nacimiento:
            edad = self.edad
            if edad < 18:
                raise ValidationError({
                    'fecha_nacimiento': f'El paciente debe ser mayor de 18 años. Edad actual: {edad} años'
                })
            
            # Validar fecha de nacimiento no sea futura
            if self.fecha_nacimiento > date.today():
                raise ValidationError({
                    'fecha_nacimiento': 'La fecha de nacimiento no puede ser futura'
                })
    
    def __str__(self):
        return f"Paciente: {self.usuario.get_full_name()}"
    
    @property
    def edad(self):
        """Calcula edad actual del paciente"""
        from datetime import date
        today = date.today()
        return today.year - self.fecha_nacimiento.year - (
            (today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
        )


class Medico(models.Model):
    """
    Perfil extendido para usuarios tipo Médico
    
    RELACIÓN: 1:1 con Usuario, N:1 con Especialidad
    PROPÓSITO: Información profesional de médicos
    """
    
    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        primary_key=True,
        help_text="Relación 1:1 con Usuario base"
    )
    
    numero_colegiado = models.CharField(
        max_length=20,
        unique=True,
        help_text="Número registro Colegio Médico"
    )
    
    especialidad = models.ForeignKey(
        'catalog.Especialidad',  # Forward reference a otra app
        on_delete=models.PROTECT,  # No eliminar si tiene médicos
        help_text="Especialidad médica principal"
    )
    
    # OPTIMIZACIÓN: Campos profesionales adicionales
    # anos_experiencia = models.PositiveIntegerField(default=0)
    # hospital_principal = models.CharField(max_length=100, blank=True)
    # disponible_urgencias = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Médico" 
        verbose_name_plural = "Médicos"
        indexes = [
            models.Index(fields=['especialidad']),  # Búsquedas por especialidad
        ]
    
    def __str__(self):
        return f"Dr. {self.usuario.get_full_name()} - {self.especialidad}"
