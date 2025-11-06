"""
=== VIEWSETS DJANGO REST FRAMEWORK ===
App: appointments

PROPÓSITO: Endpoints API REST para gestión de citas médicas
- CRUD completo para Agenda y Citas
- Filtrado, búsqueda y paginación automática  
- Autenticación y permisos configurables

URLS GENERADAS:
- /api/agenda/          → GET, POST (listar/crear slots)
- /api/agenda/{id}/     → GET, PUT, PATCH, DELETE (slot específico)
- /api/citas/           → GET, POST (listar/crear citas)
- /api/citas/{id}/      → GET, PUT, PATCH, DELETE (cita específica)
"""

from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from datetime import date, timedelta

from .models import Agenda, Cita
from .serializers import (
    AgendaSerializer, 
    CitaSerializer, 
    CitaEstadoSerializer
)


class AgendaViewSet(viewsets.ModelViewSet):
    """
    API ViewSet para gestión de agenda médica
    
    ENDPOINTS DISPONIBLES:
    - GET /api/agenda/                    → Listar todos los slots
    - POST /api/agenda/                   → Crear nuevo slot
    - GET /api/agenda/{id}/               → Detalle de slot específico
    - PUT/PATCH /api/agenda/{id}/         → Actualizar slot
    - DELETE /api/agenda/{id}/            → Eliminar slot
    - GET /api/agenda/disponibles/        → Solo slots disponibles (custom action)
    - GET /api/agenda/medico/{medico_id}/ → Slots por médico (custom action)
    
    FILTROS DISPONIBLES:
    - ?medico={id}           → Filtrar por médico
    - ?fecha={YYYY-MM-DD}    → Filtrar por fecha específica  
    - ?disponible={true}     → Solo slots disponibles
    - ?search={texto}        → Buscar en observaciones
    """
    
    queryset = Agenda.objects.select_related('medico__usuario', 'medico__especialidad')
    serializer_class = AgendaSerializer
    permission_classes = [IsAuthenticated]
    
    # Configuración de filtros y búsqueda
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['medico', 'fecha', 'disponible']
    search_fields = ['observaciones', 'medico__usuario__first_name', 'medico__usuario__last_name']
    ordering_fields = ['fecha', 'hora_inicio', 'fecha_creacion']
    ordering = ['fecha', 'hora_inicio']  # Ordenamiento por defecto
    
    def get_queryset(self):
        """Personalizar queryset según el usuario"""
        
        queryset = super().get_queryset()
        user = self.request.user
        
        # Si es médico, solo mostrar su propia agenda
        if hasattr(user, 'medico'):
            queryset = queryset.filter(medico=user.medico)
        
        # Filtro por rango de fechas (útil para frontend)
        fecha_desde = self.request.query_params.get('fecha_desde')
        fecha_hasta = self.request.query_params.get('fecha_hasta')
        
        if fecha_desde:
            queryset = queryset.filter(fecha__gte=fecha_desde)
        if fecha_hasta:
            queryset = queryset.filter(fecha__lte=fecha_hasta)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        """
        Endpoint personalizado: /api/agenda/disponibles/
        Retorna solo slots disponibles, opcionalmente filtrados por fecha
        """
        
        queryset = self.get_queryset().filter(disponible=True)
        
        # Filtro opcional por fecha (hoy por defecto)
        fecha = request.query_params.get('fecha', date.today())
        if fecha:
            queryset = queryset.filter(fecha=fecha)
        
        # Aplicar paginación y serialización estándar
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='medico/(?P<medico_id>[^/.]+)')
    def por_medico(self, request, medico_id=None):
        """
        Endpoint personalizado: /api/agenda/medico/{medico_id}/
        Retorna agenda de un médico específico
        """
        
        queryset = self.get_queryset().filter(medico_id=medico_id)
        
        # Filtros opcionales
        solo_disponibles = request.query_params.get('disponible')
        if solo_disponibles and solo_disponibles.lower() == 'true':
            queryset = queryset.filter(disponible=True)
        
        # Aplicar paginación
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CitaViewSet(viewsets.ModelViewSet):
    """
    API ViewSet para gestión de citas médicas
    
    ENDPOINTS DISPONIBLES:
    - GET /api/citas/                     → Listar todas las citas
    - POST /api/citas/                    → Crear nueva cita
    - GET /api/citas/{id}/                → Detalle de cita específica
    - PUT/PATCH /api/citas/{id}/          → Actualizar cita
    - DELETE /api/citas/{id}/             → Eliminar cita  
    - POST /api/citas/{id}/confirmar/     → Confirmar cita (custom action)
    - POST /api/citas/{id}/cancelar/      → Cancelar cita (custom action)
    - GET /api/citas/mis-citas/           → Citas del usuario actual (custom action)
    
    FILTROS DISPONIBLES:
    - ?paciente={id}         → Filtrar por paciente
    - ?medico={id}           → Filtrar por médico
    - ?estado={estado}       → Filtrar por estado
    - ?fecha={YYYY-MM-DD}    → Filtrar por fecha
    - ?search={texto}        → Buscar en motivo/observaciones
    """
    
    queryset = Cita.objects.select_related(
        'paciente__usuario', 'medico__usuario', 'medico__especialidad'
    )
    serializer_class = CitaSerializer
    permission_classes = [IsAuthenticated]
    
    # Configuración de filtros y búsqueda
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['paciente', 'medico', 'estado', 'fecha', 'canal_reserva']
    search_fields = ['motivo_consulta', 'observaciones', 'paciente__usuario__first_name']
    ordering_fields = ['fecha', 'hora_inicio', 'fecha_creacion', 'estado']
    ordering = ['-fecha', '-hora_inicio']  # Más recientes primero
    
    def get_queryset(self):
        """Personalizar queryset según el usuario y rol"""
        
        queryset = super().get_queryset()
        user = self.request.user
        
        # Si es paciente, solo sus propias citas
        if hasattr(user, 'paciente'):
            queryset = queryset.filter(paciente=user.paciente)
        
        # Si es médico, solo citas de sus pacientes  
        elif hasattr(user, 'medico'):
            queryset = queryset.filter(medico=user.medico)
        
        # Administradores ven todas las citas (no filtrar)
        
        return queryset
    
    def perform_create(self, serializer):
        """Personalizar creación de citas"""
        
        # Si el usuario es paciente, auto-asignar
        paciente = getattr(self.request.user, 'paciente', None)
        if paciente:
            serializer.save(paciente=paciente)
        else:
            serializer.save()
    
    @action(detail=True, methods=['post'])
    def confirmar(self, request, pk=None):
        """
        Endpoint: POST /api/citas/{id}/confirmar/
        Confirma una cita pendiente
        """
        
        cita = self.get_object()
        
        if cita.estado != 'PENDIENTE':
            return Response(
                {'error': 'Solo se pueden confirmar citas pendientes'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cita.confirmar()  # Método del modelo
        serializer = self.get_serializer(cita)
        
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        """
        Endpoint: POST /api/citas/{id}/cancelar/
        Cancela una cita (solo si se puede cancelar)
        """
        
        cita = self.get_object()
        motivo = request.data.get('motivo', '')
        
        try:
            cita.cancelar(motivo=motivo)  # Método del modelo
            serializer = self.get_serializer(cita)
            return Response(serializer.data)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['patch'], serializer_class=CitaEstadoSerializer)
    def cambiar_estado(self, request, pk=None):
        """
        Endpoint: PATCH /api/citas/{id}/cambiar_estado/
        Cambia el estado de una cita con validaciones
        """
        
        cita = self.get_object()
        serializer = CitaEstadoSerializer(cita, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            # Devolver la cita completa actualizada
            full_serializer = self.get_serializer(cita)
            return Response(full_serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def mis_citas(self, request):
        """
        Endpoint: GET /api/citas/mis-citas/
        Retorna las citas del usuario actual (paciente o médico)
        """
        
        queryset = self.get_queryset()
        
        # Filtros adicionales para "mis citas"
        estado = request.query_params.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        
        # Solo citas futuras por defecto
        solo_futuras = request.query_params.get('futuras', 'true')
        if solo_futuras.lower() == 'true':
            queryset = queryset.filter(fecha__gte=date.today())
        
        # Aplicar paginación
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)