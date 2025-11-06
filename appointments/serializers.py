"""
=== SERIALIZERS DJANGO REST FRAMEWORK ===
App: appointments

PROPÓSITO: Conversión de modelos Django a JSON/XML para APIs REST
- Serialización: Modelo → JSON (respuestas API)
- Deserialización: JSON → Modelo (recepción de datos)

VALIDACIÓN: Automática + personalizada en métodos validate_*()
DOCUMENTACIÓN API: Automática con Swagger/OpenAPI
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from accounts.models import Medico, Paciente
from catalog.models import Especialidad
from .models import Agenda, Cita

User = get_user_model()


class MedicoBasicoSerializer(serializers.ModelSerializer):
    """Información básica del médico para referencias"""
    
    nombre_completo = serializers.CharField(source='usuario.get_full_name', read_only=True)
    especialidad_nombre = serializers.CharField(source='especialidad.nombre', read_only=True)
    
    class Meta:
        model = Medico
        fields = ['id', 'nombre_completo', 'especialidad_nombre', 'matricula']
        read_only_fields = ['id']


class PacienteBasicoSerializer(serializers.ModelSerializer):
    """Información básica del paciente para referencias"""
    
    nombre_completo = serializers.CharField(source='usuario.get_full_name', read_only=True)
    
    class Meta:
        model = Paciente
        fields = ['id', 'nombre_completo', 'fecha_nacimiento']
        read_only_fields = ['id']


class AgendaSerializer(serializers.ModelSerializer):
    """
    Serializer para slots de agenda médica
    
    CASOS DE USO:
    - Consultar disponibilidad de médicos
    - Mostrar horarios libres para reservar
    - Gestión de agenda por parte del médico
    """
    
    medico = MedicoBasicoSerializer(read_only=True)
    medico_id = serializers.IntegerField(write_only=True)
    
    # Campos calculados
    duracion_minutos = serializers.ReadOnlyField()
    
    class Meta:
        model = Agenda
        fields = [
            'id', 'medico', 'medico_id', 'fecha', 'hora_inicio', 'hora_fin',
            'disponible', 'observaciones', 'duracion_minutos',
            'fecha_creacion', 'fecha_modificacion'
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_modificacion']
    
    def validate(self, attrs):
        """Validaciones de negocio para slots de agenda"""
        data = attrs
        
        # Validar que la hora de inicio sea menor que la de fin
        if data['hora_inicio'] >= data['hora_fin']:
            raise serializers.ValidationError({
                'hora_fin': 'La hora de fin debe ser posterior a la hora de inicio'
            })
        
        # Validar que no exista solapamiento con otros slots del mismo médico
        medico_id = data['medico_id']
        fecha = data['fecha']
        hora_inicio = data['hora_inicio']
        hora_fin = data['hora_fin']
        
        # Excluir el slot actual si estamos editando
        queryset = Agenda.objects.filter(
            medico_id=medico_id,
            fecha=fecha
        )
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        # Verificar solapamiento
        solapamiento = queryset.filter(
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio
        )
        
        if solapamiento.exists():
            raise serializers.ValidationError({
                'non_field_errors': 'Este horario se solapa con otro slot existente del médico'
            })
        
        return data


class CitaSerializer(serializers.ModelSerializer):
    """
    Serializer para citas médicas
    
    CASOS DE USO:
    - Reservar cita (paciente)
    - Gestionar citas (médico/admin)
    - Historial de citas
    - Reportes y estadísticas
    """
    
    paciente = PacienteBasicoSerializer(read_only=True)
    medico = MedicoBasicoSerializer(read_only=True)
    
    # IDs para escritura
    paciente_id = serializers.IntegerField(write_only=True)
    medico_id = serializers.IntegerField(write_only=True)
    
    # Campos calculados
    puede_cancelar = serializers.ReadOnlyField()
    
    class Meta:
        model = Cita
        fields = [
            'id', 'paciente', 'medico', 'paciente_id', 'medico_id',
            'fecha', 'hora_inicio', 'estado', 'canal_reserva',
            'motivo_consulta', 'observaciones', 'puede_cancelar',
            'fecha_creacion', 'fecha_modificacion'
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_modificacion']
    
    def validate(self, attrs):
        """Validaciones de negocio para citas"""
        data = attrs
        
        from datetime import date
        
        # No permitir citas en el pasado
        if data['fecha'] < date.today():
            raise serializers.ValidationError({
                'fecha': 'No se pueden crear citas en fechas pasadas'
            })
        
        # Validar que existe un slot disponible
        medico_id = data['medico_id']
        fecha = data['fecha']
        hora_inicio = data['hora_inicio']
        
        try:
            slot = Agenda.objects.get(
                medico_id=medico_id,
                fecha=fecha,
                hora_inicio=hora_inicio,
                disponible=True
            )
        except Agenda.DoesNotExist:
            raise serializers.ValidationError({
                'non_field_errors': 'No hay slot disponible en la fecha/hora seleccionada'
            })
        
        # Validar que no existe otra cita en el mismo slot
        queryset = Cita.objects.filter(
            medico_id=medico_id,
            fecha=fecha,
            hora_inicio=hora_inicio,
            estado__in=['PENDIENTE', 'CONFIRMADA']
        )
        
        # Excluir la cita actual si estamos editando
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        
        if queryset.exists():
            raise serializers.ValidationError({
                'non_field_errors': 'Ya existe una cita en este horario'
            })
        
        return data


class CitaEstadoSerializer(serializers.ModelSerializer):
    """Serializer simplificado para cambios de estado de cita"""
    
    class Meta:
        model = Cita
        fields = ['id', 'estado', 'observaciones']
        read_only_fields = ['id']
    
    def validate_estado(self, value):
        """Validar transiciones de estado válidas"""
        
        if not self.instance:
            return value
        
        estado_actual = self.instance.estado
        transiciones_validas = {
            'PENDIENTE': ['CONFIRMADA', 'CANCELADA'],
            'CONFIRMADA': ['ATENDIDA', 'CANCELADA', 'NO_ASISTIO'],
            'ATENDIDA': [],  # Estado final
            'CANCELADA': [],  # Estado final
            'NO_ASISTIO': [],  # Estado final
        }
        
        if value not in transiciones_validas.get(estado_actual, []):
            raise serializers.ValidationError(
                f'No se puede cambiar de {estado_actual} a {value}'
            )
        
        return value