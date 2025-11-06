"""
=== SCRIPT DE CARGA DE DATOS INICIALES ===
Proyecto: Sistema Consultas Médicas - EV3

PROPÓSITO: Cargar datos de prueba para demostración académica
- Especialidades médicas comunes
- Usuarios de ejemplo (médicos y pacientes)
- Datos realistas para evaluación

USO: python manage.py shell < fixtures/cargar_datos_demo.py
"""

from accounts.models import Usuario, Paciente, Medico
from catalog.models import Especialidad

print("🚀 Iniciando carga de datos de demostración...")

# =====================================================
# 📚 ESPECIALIDADES MÉDICAS
# =====================================================

especialidades_data = [
    ("Medicina General", "Atención médica integral y derivación a especialistas"),
    ("Cardiología", "Diagnóstico y tratamiento de enfermedades del corazón"),
    ("Pediatría", "Atención médica especializada para niños y adolescentes"),
    ("Dermatología", "Diagnóstico y tratamiento de enfermedades de la piel"),
    ("Ginecología", "Atención integral de la salud femenina"),
    ("Traumatología", "Tratamiento de lesiones del sistema músculo-esquelético"),
    ("Psiquiatría", "Atención de trastornos mentales y del comportamiento"),
    ("Neurología", "Diagnóstico y tratamiento de enfermedades del sistema nervioso"),
]

print("📚 Creando especialidades médicas...")
for nombre, descripcion in especialidades_data:
    especialidad, created = Especialidad.objects.get_or_create(
        nombre=nombre,
        defaults={'descripcion': descripcion}
    )
    if created:
        print(f"   ✅ {nombre}")
    else:
        print(f"   ⏭️ {nombre} (ya existe)")

# =====================================================
# 👨‍⚕️ MÉDICOS DE DEMOSTRACIÓN  
# =====================================================

medicos_data = [
    {
        'username': 'dr.gonzalez',
        'first_name': 'Carlos',
        'last_name': 'González',
        'email': 'carlos.gonzalez@clinica.cl',
        'documento_identidad': '12345678-9',
        'telefono': '+56987654321',
        'numero_colegiado': 'COL-001-2024',
        'especialidad': 'Cardiología'
    },
    {
        'username': 'dr.martinez',
        'first_name': 'María',
        'last_name': 'Martínez',
        'email': 'maria.martinez@clinica.cl',
        'documento_identidad': '23456789-0',
        'telefono': '+56987654322',
        'numero_colegiado': 'COL-002-2024',
        'especialidad': 'Pediatría'
    },
    {
        'username': 'dr.lopez',
        'first_name': 'Juan',
        'last_name': 'López',
        'email': 'juan.lopez@clinica.cl',
        'documento_identidad': '34567890-1',
        'telefono': '+56987654323',
        'numero_colegiado': 'COL-003-2024',
        'especialidad': 'Medicina General'
    },
    {
        'username': 'dr.rodriguez',
        'first_name': 'Ana',
        'last_name': 'Rodríguez',
        'email': 'ana.rodriguez@clinica.cl',
        'documento_identidad': '45678901-2',
        'telefono': '+56987654324',
        'numero_colegiado': 'COL-004-2024',
        'especialidad': 'Dermatología'
    }
]

print("👨‍⚕️ Creando médicos de demostración...")
for medico_data in medicos_data:
    try:
        # Crear usuario
        usuario, user_created = Usuario.objects.get_or_create(
            username=medico_data['username'],
            defaults={
                'first_name': medico_data['first_name'],
                'last_name': medico_data['last_name'],
                'email': medico_data['email'],
                'documento_identidad': medico_data['documento_identidad'],
                'telefono': medico_data['telefono'],
                'rol': 'MEDICO',
                'is_active': True
            }
        )
        
        if user_created:
            usuario.set_password('demo123')  # Password simple para demo
            usuario.save()
        
        # Crear perfil médico
        especialidad = Especialidad.objects.get(nombre=medico_data['especialidad'])
        medico, med_created = Medico.objects.get_or_create(
            usuario=usuario,
            defaults={
                'numero_colegiado': medico_data['numero_colegiado'],
                'especialidad': especialidad
            }
        )
        
        if user_created or med_created:
            print(f"   ✅ Dr. {medico_data['first_name']} {medico_data['last_name']} - {medico_data['especialidad']}")
        else:
            print(f"   ⏭️ Dr. {medico_data['first_name']} {medico_data['last_name']} (ya existe)")
            
    except Exception as e:
        print(f"   ❌ Error creando Dr. {medico_data['first_name']}: {e}")

# =====================================================
# 👥 PACIENTES DE DEMOSTRACIÓN
# =====================================================

pacientes_data = [
    {
        'username': 'jperez',
        'first_name': 'José',
        'last_name': 'Pérez',
        'email': 'jose.perez@email.com',
        'documento_identidad': '11111111-1',
        'telefono': '+56912345678',
        'fecha_nacimiento': '1985-03-15',
        'direccion': 'Av. Los Leones 123, Las Condes',
        'prevision': 'FONASA'
    },
    {
        'username': 'msilva',
        'first_name': 'María',
        'last_name': 'Silva',
        'email': 'maria.silva@email.com',
        'documento_identidad': '22222222-2',
        'telefono': '+56923456789',
        'fecha_nacimiento': '1990-07-22',
        'direccion': 'Calle San Martín 456, Providencia',
        'prevision': 'ISAPRE'
    },
    {
        'username': 'pgonzalez',
        'first_name': 'Pedro',
        'last_name': 'González',
        'email': 'pedro.gonzalez@email.com',
        'documento_identidad': '33333333-3',
        'telefono': '+56934567890',
        'fecha_nacimiento': '1978-12-10',
        'direccion': 'Pasaje Los Robles 789, Ñuñoa',
        'prevision': 'PARTICULAR'
    },
    {
        'username': 'lmartinez',
        'first_name': 'Laura',
        'last_name': 'Martínez',
        'email': 'laura.martinez@email.com',
        'documento_identidad': '44444444-4',
        'telefono': '+56945678901',
        'fecha_nacimiento': '1995-05-08',
        'direccion': 'Av. Vitacura 1000, Vitacura',
        'prevision': 'FONASA'
    }
]

print("👥 Creando pacientes de demostración...")
from datetime import datetime

for paciente_data in pacientes_data:
    try:
        # Crear usuario
        usuario, user_created = Usuario.objects.get_or_create(
            username=paciente_data['username'],
            defaults={
                'first_name': paciente_data['first_name'],
                'last_name': paciente_data['last_name'],
                'email': paciente_data['email'],
                'documento_identidad': paciente_data['documento_identidad'],
                'telefono': paciente_data['telefono'],
                'rol': 'PACIENTE',
                'is_active': True
            }
        )
        
        if user_created:
            usuario.set_password('demo123')  # Password simple para demo
            usuario.save()
        
        # Crear perfil paciente
        fecha_nac = datetime.strptime(paciente_data['fecha_nacimiento'], '%Y-%m-%d').date()
        paciente, pac_created = Paciente.objects.get_or_create(
            usuario=usuario,
            defaults={
                'fecha_nacimiento': fecha_nac,
                'direccion': paciente_data['direccion'],
                'prevision': paciente_data['prevision']
            }
        )
        
        if user_created or pac_created:
            print(f"   ✅ {paciente_data['first_name']} {paciente_data['last_name']} - {paciente_data['prevision']}")
        else:
            print(f"   ⏭️ {paciente_data['first_name']} {paciente_data['last_name']} (ya existe)")
            
    except Exception as e:
        print(f"   ❌ Error creando paciente {paciente_data['first_name']}: {e}")

# =====================================================
# 📊 RESUMEN DE DATOS CREADOS
# =====================================================

print("\n📊 RESUMEN DE DATOS DE DEMOSTRACIÓN:")
print(f"   📚 Especialidades: {Especialidad.objects.count()}")
print(f"   👨‍⚕️ Médicos: {Medico.objects.count()}")
print(f"   👥 Pacientes: {Paciente.objects.count()}")
print(f"   👤 Total Usuarios: {Usuario.objects.count()}")

print("\n🔑 CREDENCIALES DE ACCESO:")
print("   🔐 Admin: admin / admin")
print("   👨‍⚕️ Médicos: dr.gonzalez / demo123 (y otros)")
print("   👥 Pacientes: jperez / demo123 (y otros)")

print("\n✅ ¡Datos de demostración cargados exitosamente!")
print("🚀 Ahora puedes ejecutar: python manage.py runserver")