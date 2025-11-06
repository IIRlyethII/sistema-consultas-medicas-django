# ===== SCRIPT DATOS DE PRUEBA ACADÉMICO =====
# Sistema Consultas Médicas - EV3
# 
# PROPÓSITO: Crear datos realistas para demo y evaluación
# EJECUTAR: python manage.py shell < fixtures/datos_demo_completo.py

print("🏥 Iniciando carga de datos de prueba...")

from django.contrib.auth import get_user_model
from accounts.models import Usuario, Paciente, Medico
from catalog.models import Especialidad
from appointments.models import Agenda, Cita
from notifications.models import Notificacion
from datetime import date, time, timedelta
import random

# Limpiar datos existentes (solo para desarrollo)
print("🧹 Limpiando datos anteriores...")
Cita.objects.all().delete()
Agenda.objects.all().delete()
Medico.objects.all().delete()
Paciente.objects.all().delete()
# No eliminar Usuario admin
Usuario.objects.filter(rol__in=['PACIENTE', 'MEDICO']).delete()
Especialidad.objects.all().delete()
Notificacion.objects.all().delete()

print("📚 Creando especialidades médicas...")

# ===== ESPECIALIDADES =====
especialidades_data = [
    ("Cardiología", "Diagnóstico y tratamiento de enfermedades del corazón y sistema cardiovascular"),
    ("Pediatría", "Atención médica integral para niños desde el nacimiento hasta la adolescencia"),
    ("Dermatología", "Diagnóstico y tratamiento de enfermedades de la piel, cabello y uñas"),
    ("Traumatología", "Tratamiento de lesiones del sistema musculoesquelético"),
    ("Ginecología", "Atención de la salud reproductiva y ginecológica de la mujer"),
    ("Neurología", "Diagnóstico y tratamiento de trastornos del sistema nervioso"),
    ("Oftalmología", "Cuidado de los ojos y tratamiento de enfermedades visuales"),
]

especialidades = []
for nombre, desc in especialidades_data:
    esp = Especialidad.objects.create(
        nombre=nombre,
        descripcion=desc,
        activa=True
    )
    especialidades.append(esp)
    print(f"  ✅ {nombre}")

print("\n👨‍⚕️ Creando médicos...")

# ===== MÉDICOS =====
medicos_data = [
    ("Juan", "Pérez", "González", "12.345.678-9", "+56912345001", "Cardiología", "CG001234"),
    ("María", "Carmen", "López", "98.765.432-1", "+56912345002", "Pediatría", "PE005678"),  
    ("Carlos", "Eduardo", "Martínez", "11.222.333-4", "+56912345003", "Dermatología", "DE009012"),
    ("Ana", "Sofía", "Rodríguez", "55.666.777-8", "+56912345004", "Traumatología", "TR003456"),
    ("Roberto", "Luis", "García", "33.444.555-6", "+56912345005", "Neurología", "NE007890"),
]

medicos = []
for first, middle, last, doc, phone, esp_name, num_col in medicos_data:
    # Crear usuario
    username = f"dr.{first.lower()}.{last.lower()}"
    user = Usuario.objects.create_user(
        username=username,
        email=f"{username}@clinica.cl",
        password="medico123",  # ACADÉMICO: Password simple para demo
        first_name=f"{first} {middle}",
        last_name=last,
        documento_identidad=doc,
        telefono=phone,
        rol='MEDICO'
    )
    
    # Crear perfil médico
    especialidad = Especialidad.objects.get(nombre=esp_name)
    medico = Medico.objects.create(
        usuario=user,
        especialidad=especialidad,
        numero_colegiado=num_col
    )
    medicos.append(medico)
    print(f"  ✅ Dr. {first} {last} - {esp_name}")

print("\n👥 Creando pacientes...")

# ===== PACIENTES =====
pacientes_data = [
    ("Pedro", "Sánchez", "19.123.456-7", "+56987654001", "1985-03-15", "Av. Providencia 1234, Santiago", "FONASA"),
    ("Laura", "Miranda", "20.234.567-8", "+56987654002", "1990-07-22", "Calle Los Leones 567, Providencia", "ISAPRE"),
    ("José", "Flores", "21.345.678-9", "+56987654003", "1978-11-08", "Pasaje Central 890, Ñuñoa", "FONASA"),
    ("Carmen", "Torres", "22.456.789-0", "+56987654004", "1995-02-14", "Av. Las Condes 1122, Las Condes", "PARTICULAR"),
    ("Miguel", "Herrera", "23.567.890-1", "+56987654005", "1982-09-30", "Calle Maipú 445, Maipú", "FONASA"),
    ("Francisca", "Morales", "24.678.901-2", "+56987654006", "1988-06-18", "Av. Vicuña Mackenna 2233, San Joaquín", "ISAPRE"),
]

pacientes = []
for first, last, doc, phone, birth_str, direccion, prevision in pacientes_data:
    # Crear usuario
    username = f"{first.lower()}.{last.lower()}"
    user = Usuario.objects.create_user(
        username=username,
        email=f"{username}@gmail.com",
        password="paciente123",  # ACADÉMICO: Password simple para demo
        first_name=first,
        last_name=last,
        documento_identidad=doc,
        telefono=phone,
        rol='PACIENTE'
    )
    
    # Crear perfil paciente
    birth_date = date.fromisoformat(birth_str)
    paciente = Paciente.objects.create(
        usuario=user,
        fecha_nacimiento=birth_date,
        direccion=direccion,
        prevision=prevision
    )
    pacientes.append(paciente)
    print(f"  ✅ {first} {last} ({paciente.edad} años)")

print("\n📅 Generando agenda médica (próximas 2 semanas)...")

# ===== AGENDA =====
# Generar slots para próximas 2 semanas, lun-vie, 9:00-17:00
today = date.today()
agenda_slots = []

for medico in medicos:
    slots_creados = 0
    for dias in range(14):  # 2 semanas
        fecha_slot = today + timedelta(days=dias)
        
        # Solo días laborales (lun-vie)
        if fecha_slot.weekday() < 5:  # 0=lunes, 4=viernes
            # Horarios: 9:00-12:00 y 14:00-17:00 (slots de 30 min)
            horarios = []
            
            # Mañana: 9:00-12:00
            hora_actual = time(9, 0)
            while hora_actual < time(12, 0):
                hora_fin = time(hora_actual.hour, (hora_actual.minute + 30) % 60)
                if hora_actual.minute == 30:
                    hora_fin = time(hora_actual.hour + 1, 0)
                horarios.append((hora_actual, hora_fin))
                
                # Siguiente slot
                if hora_actual.minute == 0:
                    hora_actual = time(hora_actual.hour, 30)
                else:
                    hora_actual = time(hora_actual.hour + 1, 0)
            
            # Tarde: 14:00-17:00  
            hora_actual = time(14, 0)
            while hora_actual < time(17, 0):
                hora_fin = time(hora_actual.hour, (hora_actual.minute + 30) % 60)
                if hora_actual.minute == 30:
                    hora_fin = time(hora_actual.hour + 1, 0)
                horarios.append((hora_actual, hora_fin))
                
                # Siguiente slot
                if hora_actual.minute == 0:
                    hora_actual = time(hora_actual.hour, 30)
                else:
                    hora_actual = time(hora_actual.hour + 1, 0)
            
            # Crear slots para este día
            for inicio, fin in horarios:
                # 90% de probabilidad de slot disponible (algunos médicos pueden no trabajar)
                disponible = random.random() > 0.1
                
                if disponible:
                    slot = Agenda.objects.create(
                        medico=medico,
                        fecha=fecha_slot,
                        hora_inicio=inicio,
                        hora_fin=fin,
                        disponible=True
                    )
                    agenda_slots.append(slot)
                    slots_creados += 1
    
    print(f"  ✅ Dr. {medico.usuario.get_full_name()}: {slots_creados} slots")

print(f"\n📋 Generando citas de prueba...")

# ===== CITAS =====
# Crear algunas citas de ejemplo con diferentes estados
citas_ejemplos = [
    # (paciente_idx, medico_idx, dias_futuro, hora, estado, motivo)
    (0, 0, 1, time(10, 0), "CONFIRMADA", "Control cardiológico rutinario"),
    (1, 1, 2, time(11, 30), "PENDIENTE", "Consulta pediátrica - fiebre"),  
    (2, 2, 3, time(15, 0), "CONFIRMADA", "Revisión dermatológica - lunar"),
    (3, 3, 5, time(9, 30), "PENDIENTE", "Dolor de rodilla tras caída"),
    (4, 4, 7, time(16, 0), "CONFIRMADA", "Dolor de cabeza recurrente"),
    (5, 0, 10, time(14, 30), "CANCELADA", "Examen cardiológico preventivo"),
]

citas_creadas = 0
for pac_idx, med_idx, dias, hora, estado, motivo in citas_ejemplos:
    if pac_idx < len(pacientes) and med_idx < len(medicos):
        fecha_cita = today + timedelta(days=dias)
        paciente = pacientes[pac_idx]
        medico = medicos[med_idx]
        
        # Verificar que existe slot disponible
        try:
            slot = Agenda.objects.get(
                medico=medico,
                fecha=fecha_cita,
                hora_inicio=hora,
                disponible=True
            )
            
            cita = Cita.objects.create(
                paciente=paciente,
                medico=medico,
                fecha=fecha_cita,
                hora_inicio=hora,
                estado=estado,
                motivo_consulta=motivo,
                canal_reserva='WEB'
            )
            
            # Si la cita está confirmada, marcar slot como ocupado
            if estado in ['CONFIRMADA', 'ATENDIDA']:
                slot.disponible = False
                slot.save()
            
            citas_creadas += 1
            print(f"  ✅ {paciente.usuario.get_full_name()} → Dr. {medico.usuario.get_full_name()}")
            
        except Agenda.DoesNotExist:
            print(f"  ⚠️ No hay slot disponible para {fecha_cita} {hora}")

print(f"\n📧 Creando notificaciones de prueba...")

# ===== NOTIFICACIONES =====
# Crear notificaciones para las citas
notif_creadas = 0
for cita in Cita.objects.all():
    # Notificación de confirmación para citas confirmadas
    if cita.estado in ['CONFIRMADA', 'ATENDIDA']:
        notif = Notificacion.crear_desde_cita(cita, 'CONFIRMACION')
        notif.marcar_enviado()  # Simular envío exitoso
        notif_creadas += 1
        
    # Recordatorio para citas próximas (mañana)
    if cita.fecha == today + timedelta(days=1):
        notif = Notificacion.crear_desde_cita(cita, 'RECORDATORIO') 
        notif_creadas += 1

print(f"  ✅ {notif_creadas} notificaciones creadas")

# ===== RESUMEN =====
print(f"\n🎉 ¡Datos de prueba cargados exitosamente!")
print(f"")
print(f"📊 RESUMEN:")
print(f"   • {Especialidad.objects.count()} especialidades médicas")
print(f"   • {Medico.objects.count()} médicos registrados")
print(f"   • {Paciente.objects.count()} pacientes registrados")
print(f"   • {Agenda.objects.count()} slots de agenda generados") 
print(f"   • {Cita.objects.count()} citas de ejemplo")
print(f"   • {Notificacion.objects.count()} notificaciones")
print(f"")
print(f"🔐 USUARIOS DE PRUEBA:")
print(f"   Admin: admin / admin")
print(f"   Médicos: dr.juan.perez / medico123")
print(f"   Pacientes: pedro.sanchez / paciente123")
print(f"")
print(f"🌐 Accede al admin: http://127.0.0.1:8000/admin/")
print(f"")
print(f"✅ ¡Listo para demostración académica!")