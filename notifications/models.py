"""
=== MODELOS DE NOTIFICACIONES Y COMUNICACIONES ===
App: notifications  

PROPÓSITO: Gestionar envío de emails, SMS y notificaciones del sistema
- Notificacion: registro de envíos con trazabilidad
- Templates de mensajes para diferentes tipos

PRINCIPIOS APLICADOS:
- ✅ Trazabilidad completa de comunicaciones (auditoría)
- ✅ Reintentos automáticos para fallos
- ✅ Múltiples canales (email, SMS, push)
- ✅ Templates reutilizables
"""

from django.db import models


class Notificacion(models.Model):
    """
    Registro de notificaciones enviadas del sistema
    
    PROPÓSITO: Trazabilidad y control de envíos
    USO: Confirmaciones, recordatorios, cambios de cita
    """
    
    TIPO_CHOICES = [
        ('CONFIRMACION', 'Confirmación de Cita'),
        ('RECORDATORIO', 'Recordatorio 24h'),
        ('CAMBIO', 'Cambio de Cita'),
        ('CANCELACION', 'Cancelación de Cita'),
        ('BIENVENIDA', 'Bienvenida al Sistema'),
    ]
    
    CANAL_CHOICES = [
        ('EMAIL', 'Correo Electrónico'),
        ('SMS', 'Mensaje SMS'),
        ('PUSH', 'Notificación Push'),
        ('SISTEMA', 'Notificación Interna'),
    ]
    
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente de Envío'),
        ('ENVIADO', 'Enviado Exitosamente'),
        ('FALLIDO', 'Fallo en Envío'),
        ('REINTENTANDO', 'Reintentando Envío'),
    ]
    
    # Relación con la cita (opcional, puede ser notificación general)
    cita = models.ForeignKey(
        'appointments.Cita',
        on_delete=models.CASCADE,
        null=True, blank=True,
        help_text="Cita relacionada (si aplica)"
    )
    
    # Destinatario
    destinatario_email = models.EmailField(
        help_text="Email del destinatario"
    )
    
    destinatario_telefono = models.CharField(
        max_length=15,
        blank=True,
        help_text="Teléfono para SMS (opcional)"
    )
    
    # Contenido del mensaje
    tipo = models.CharField(
        max_length=15,
        choices=TIPO_CHOICES,
        help_text="Tipo de notificación"
    )
    
    canal = models.CharField(
        max_length=10,
        choices=CANAL_CHOICES,
        default='EMAIL',
        help_text="Canal de envío"
    )
    
    asunto = models.CharField(
        max_length=200,
        help_text="Asunto del mensaje"
    )
    
    mensaje = models.TextField(
        help_text="Contenido completo del mensaje"
    )
    
    # Control de envío
    estado = models.CharField(
        max_length=15,
        choices=ESTADO_CHOICES,
        default='PENDIENTE',
        help_text="Estado actual del envío"
    )
    
    intentos = models.PositiveIntegerField(
        default=0,
        help_text="Número de intentos de envío"
    )
    
    max_intentos = models.PositiveIntegerField(
        default=3,
        help_text="Máximo número de intentos"
    )
    
    error_detalle = models.TextField(
        blank=True,
        help_text="Detalle del error si falla el envío"
    )
    
    # Timestamps (auditoría Ley 21.459)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    fecha_procesado = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Notificación"
        verbose_name_plural = "Notificaciones"
        
        indexes = [
            models.Index(fields=['estado', 'fecha_creacion']),  # Cola de envíos
            models.Index(fields=['cita', 'tipo']),              # Por cita y tipo
            models.Index(fields=['destinatario_email']),        # Por destinatario
        ]
        
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        tipo_display = dict(self.TIPO_CHOICES).get(self.tipo, self.tipo)
        estado_display = dict(self.ESTADO_CHOICES).get(self.estado, self.estado)
        return f"{tipo_display} - {self.destinatario_email} ({estado_display})"
    
    def puede_reintentar(self):
        """Verifica si se puede reintentar el envío"""
        return self.intentos < self.max_intentos and self.estado in ['FALLIDO', 'REINTENTANDO']
    
    def marcar_enviado(self):
        """Marca la notificación como enviada exitosamente"""
        from django.utils import timezone
        self.estado = 'ENVIADO'
        self.fecha_envio = timezone.now()
        self.save()
    
    def marcar_fallido(self, error=""):
        """Marca la notificación como fallida"""
        self.estado = 'FALLIDO'
        self.intentos += 1
        if error:
            self.error_detalle = error
        self.save()
    
    # OPTIMIZACIÓN: Método para generar contenido dinámico
    @classmethod
    def crear_desde_cita(cls, cita, tipo_notificacion):
        """
        Factory method para crear notificación desde una cita
        
        Ejemplo:
        notif = Notificacion.crear_desde_cita(cita, 'CONFIRMACION')
        """
        templates = {
            'CONFIRMACION': {
                'asunto': f'Confirmación de Cita - {cita.fecha}',
                'mensaje': f'Estimado/a {cita.paciente.usuario.get_full_name()},\n\n'
                          f'Su cita con {cita.medico} ha sido confirmada para el '
                          f'{cita.fecha} a las {cita.hora_inicio}.\n\n'
                          f'Especialidad: {cita.medico.especialidad}\n\n'
                          f'Saludos cordiales,\nSistema Clínica'
            },
            'RECORDATORIO': {
                'asunto': f'Recordatorio de Cita - Mañana {cita.fecha}',
                'mensaje': f'Estimado/a {cita.paciente.usuario.get_full_name()},\n\n'
                          f'Le recordamos su cita médica programada para mañana '
                          f'{cita.fecha} a las {cita.hora_inicio} con {cita.medico}.\n\n'
                          f'Por favor, llegue 15 minutos antes de su hora.\n\n'
                          f'Saludos cordiales,\nSistema Clínica'
            }
        }
        
        template = templates.get(tipo_notificacion, {
            'asunto': 'Notificación del Sistema',
            'mensaje': 'Tiene una nueva notificación del sistema.'
        })
        
        return cls.objects.create(
            cita=cita,
            destinatario_email=cita.paciente.usuario.email,
            destinatario_telefono=cita.paciente.usuario.telefono,
            tipo=tipo_notificacion,
            asunto=template['asunto'],
            mensaje=template['mensaje']
        )
