"""
=== MODELOS DE CITAS Y AGENDA MÉDICA ===
App: appointments

PROPÓSITO: Core del negocio - gestión de citas médicas
- Agenda: slots disponibles por médico
- Cita: reservas de pacientes en slots específicos

REGLAS DE NEGOCIO CRÍTICAS:
- ✅ No doble reserva del mismo slot (constraint única)
- ✅ Validación de horarios de negocio
- ✅ Estados de cita bien definidos
- ✅ Trazabilidad de cambios (auditoría)
"""

from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import time


class Agenda(models.Model):
    """
    Slots de tiempo disponibles por médico
    
    PROPÓSITO: Define cuándo está disponible cada médico
    REGLA: Un médico solo puede estar en un lugar a la vez
    """
    
    medico = models.ForeignKey(
        'accounts.Medico',
        on_delete=models.CASCADE,
        help_text="Médico propietario de este slot"
    )
    
    fecha = models.DateField(
        help_text="Día del slot disponible"
    )
    
    hora_inicio = models.TimeField(
        help_text="Hora de inicio del slot (ej: 09:00)"
    )
    
    hora_fin = models.TimeField(
        help_text="Hora de fin del slot (ej: 09:30)"
    )
    
    disponible = models.BooleanField(
        default=True,
        help_text="Slot abierto para reservas"
    )
    
    observaciones = models.TextField(
        blank=True,
        help_text="Notas internas del médico"
    )
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Slot de Agenda"
        verbose_name_plural = "Slots de Agenda"
        
        # ⚠️ CONSTRAINT CRÍTICO: Evita doble booking del médico
        unique_together = ['medico', 'fecha', 'hora_inicio']
        
        indexes = [
            models.Index(fields=['medico', 'fecha']),  # Búsquedas frecuentes
            models.Index(fields=['fecha', 'disponible']),  # Slots libres por día
        ]
        
        ordering = ['fecha', 'hora_inicio']
    
    def clean(self):
        """Validaciones de negocio"""
        from django.core.exceptions import ValidationError
        
        if self.hora_inicio >= self.hora_fin:
            raise ValidationError("Hora inicio debe ser menor que hora fin")
        
        # ✅ VALIDACIÓN: Horarios laborables (8:00-20:00)
        if self.hora_inicio < time(8, 0) or self.hora_fin > time(20, 0):
            raise ValidationError({
                'hora_inicio': 'Los horarios deben estar entre 8:00 y 20:00',
                'hora_fin': 'Los horarios deben estar entre 8:00 y 20:00'
            })
        
        # ✅ VALIDACIÓN: Duración mínima 15 minutos
        duracion = self.duracion_minutos
        if duracion < 15:
            raise ValidationError("Los slots deben tener una duración mínima de 15 minutos")
        
        # ✅ VALIDACIÓN: Duración máxima 4 horas  
        if duracion > 240:
            raise ValidationError("Los slots no pueden exceder 4 horas de duración")
    
    def __str__(self):
        return f"{self.medico} - {self.fecha} {self.hora_inicio}-{self.hora_fin}"
    
    @property 
    def duracion_minutos(self):
        """Calcula duración del slot en minutos"""
        inicio = timezone.datetime.combine(timezone.now().date(), self.hora_inicio)
        fin = timezone.datetime.combine(timezone.now().date(), self.hora_fin)
        return int((fin - inicio).total_seconds() / 60)


class Cita(models.Model):
    """
    Reserva de un paciente en un slot específico de médico
    
    PROPÓSITO: Registro de citas médicas con trazabilidad completa
    REGLA: Solo una cita por slot (constraint única)
    """
    
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente Confirmación'),
        ('CONFIRMADA', 'Confirmada'),
        ('ATENDIDA', 'Atendida'),
        ('CANCELADA', 'Cancelada'),
        ('NO_ASISTIO', 'Paciente no asistió'),
    ]
    
    CANAL_CHOICES = [
        ('WEB', 'Plataforma Web'),
        ('ADMIN', 'Administrativo'),
        ('TELEFONO', 'Teléfono'),
    ]
    
    paciente = models.ForeignKey(
        'accounts.Paciente',
        on_delete=models.CASCADE,
        help_text="Paciente que solicita la cita"
    )
    
    medico = models.ForeignKey(
        'accounts.Medico', 
        on_delete=models.CASCADE,
        help_text="Médico asignado a la cita"
    )
    
    fecha = models.DateField(
        help_text="Día de la cita médica"
    )
    
    hora_inicio = models.TimeField(
        help_text="Hora de inicio de la cita"
    )
    
    # OPTIMIZACIÓN: Agregar hora_fin para citas con duración variable
    # hora_fin = models.TimeField(
    #     help_text="Hora de fin de la cita (calculada automáticamente)"
    # )
    
    estado = models.CharField(
        max_length=15,
        choices=ESTADO_CHOICES,
        default='PENDIENTE',
        help_text="Estado actual de la cita"
    )
    
    canal_reserva = models.CharField(
        max_length=10,
        choices=CANAL_CHOICES,
        default='WEB',
        help_text="Medio por el cual se realizó la reserva"
    )
    
    motivo_consulta = models.TextField(
        blank=True,
        help_text="Razón de la consulta (opcional)"
    )
    
    observaciones = models.TextField(
        blank=True,
        help_text="Notas adicionales"
    )
    
    # Timestamps de auditoría (Ley 21.459)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Cita Médica"
        verbose_name_plural = "Citas Médicas"
        
        # ⚠️ CONSTRAINT CRÍTICO: Evita doble reserva del mismo slot
        # CORREGIDO: Ahora coincide con Agenda (medico, fecha, hora_inicio)
        unique_together = ['medico', 'fecha', 'hora_inicio']
        
        indexes = [
            models.Index(fields=['paciente', 'fecha']),  # Citas por paciente
            models.Index(fields=['medico', 'fecha']),    # Agenda médico
            models.Index(fields=['estado', 'fecha']),    # Reportes por estado
        ]
        
        ordering = ['-fecha', '-hora_inicio']  # Más recientes primero
    
    def clean(self):
        """Validaciones de negocio"""
        # No permitir citas en el pasado (excepto admin)
        if self.fecha < timezone.now().date():
            raise ValidationError("No se pueden crear citas en fechas pasadas")
        
        # ✅ CRÍTICO: Validar que existe slot disponible (IMPLEMENTADO)
        if hasattr(self, 'medico') and hasattr(self, 'fecha') and hasattr(self, 'hora_inicio'):
            try:
                slot = Agenda.objects.get(
                    medico=self.medico,
                    fecha=self.fecha, 
                    hora_inicio=self.hora_inicio,
                    disponible=True
                )
            except Agenda.DoesNotExist:
                raise ValidationError(
                    f"No hay slot disponible para {self.medico} el {self.fecha} a las {self.hora_inicio}. "
                    "Verifique la agenda médica."
                )
            
            # Validar que no existe otra cita en el mismo slot (excepto si es la misma cita)
            citas_existentes = Cita.objects.filter(
                medico=self.medico,
                fecha=self.fecha,
                hora_inicio=self.hora_inicio,
                estado__in=['PENDIENTE', 'CONFIRMADA']
            )
            
            # Excluir la cita actual si estamos editando
            if self.pk:
                citas_existentes = citas_existentes.exclude(pk=self.pk)
            
            if citas_existentes.exists():
                raise ValidationError(
                    "Ya existe una cita confirmada en este horario. "
                    "Seleccione otro slot disponible."
                )
        
        # ✅ VALIDACIÓN: Máximo 3 citas por paciente por día
        if hasattr(self, 'paciente') and hasattr(self, 'fecha'):
            citas_mismo_dia = Cita.objects.filter(
                paciente=self.paciente,
                fecha=self.fecha,
                estado__in=['PENDIENTE', 'CONFIRMADA']
            )
            
            # Excluir la cita actual si estamos editando
            if self.pk:
                citas_mismo_dia = citas_mismo_dia.exclude(pk=self.pk)
            
            if citas_mismo_dia.count() >= 3:
                raise ValidationError({
                    'fecha': f'Máximo 3 citas por día por paciente. '
                           f'Ya tiene {citas_mismo_dia.count()} citas el {self.fecha}'
                })
    
    def save(self, *args, **kwargs):
        """Override save para gestionar disponibilidad de slots automáticamente"""
        # Obtener estado anterior si estamos editando
        estado_anterior = None
        if self.pk:
            try:
                cita_anterior = Cita.objects.get(pk=self.pk)
                estado_anterior = cita_anterior.estado
            except Cita.DoesNotExist:
                pass
        
        # Validar antes de guardar
        self.full_clean()
        
        # Guardar la cita
        super().save(*args, **kwargs)
        
        # Gestionar disponibilidad del slot según el estado
        if self.estado in ['CONFIRMADA'] and estado_anterior != 'CONFIRMADA':
            # Nueva confirmación - marcar slot como ocupado
            self._marcar_slot_ocupado()
        elif self.estado in ['CANCELADA', 'NO_ASISTIO'] and estado_anterior in ['PENDIENTE', 'CONFIRMADA']:
            # Cancelación - liberar slot
            self._liberar_slot()
    
    def __str__(self):
        return f"{self.paciente.usuario.get_full_name()} - {self.medico} - {self.fecha} {self.hora_inicio}"
    
    def puede_cancelar(self):
        """Verifica si la cita puede ser cancelada"""
        return self.estado in ['PENDIENTE', 'CONFIRMADA']
    
    def esta_proxima(self, horas=24):
        """Verifica si la cita está próxima (para recordatorios)"""
        cita_datetime = timezone.datetime.combine(self.fecha, self.hora_inicio)
        diferencia = cita_datetime - timezone.now()
        return diferencia.total_seconds() <= (horas * 3600)
    
    # OPTIMIZACIÓN: Métodos de conveniencia para estados
    def confirmar(self):
        """Cambia estado a confirmada y marca slot como ocupado"""
        self.estado = 'CONFIRMADA'
        self.save()
        self._marcar_slot_ocupado()
    
    def cancelar(self, motivo=""):
        """Cambia estado a cancelada y libera el slot"""
        if self.puede_cancelar():
            self.estado = 'CANCELADA'
            if motivo:
                self.observaciones += f"\nCancelada: {motivo}"
            self.save()
            self._liberar_slot()
        else:
            raise ValidationError("Esta cita no puede ser cancelada")
    
    def _marcar_slot_ocupado(self):
        """Marca el slot de agenda como no disponible"""
        try:
            slot = Agenda.objects.get(
                medico=self.medico,
                fecha=self.fecha,
                hora_inicio=self.hora_inicio
            )
            slot.disponible = False
            slot.save()
        except Agenda.DoesNotExist:
            pass  # El slot no existe, no hay nada que marcar
    
    def _liberar_slot(self):
        """Libera el slot de agenda haciéndolo disponible nuevamente"""
        try:
            slot = Agenda.objects.get(
                medico=self.medico,
                fecha=self.fecha,
                hora_inicio=self.hora_inicio
            )
            # Solo liberar si no hay otras citas activas en el mismo slot
            otras_citas = Cita.objects.filter(
                medico=self.medico,
                fecha=self.fecha,
                hora_inicio=self.hora_inicio,
                estado__in=['PENDIENTE', 'CONFIRMADA']
            ).exclude(pk=self.pk)
            
            if not otras_citas.exists():
                slot.disponible = True
                slot.save()
        except Agenda.DoesNotExist:
            pass  # El slot no existe, no hay nada que liberar
