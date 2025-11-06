# 🚀 PLAN DE IMPLEMENTACIÓN CORE - SISTEMA CONSULTAS MÉDICAS

## 📋 OBJETIVO
Implementar un **MVP funcional** del sistema de consultas médicas en **3-5 días**, priorizando funcionalidades esenciales que cumplan los criterios académicos EV3.

---

## 🎯 ALCANCE DEL MVP (LO ESENCIAL)

### ✅ FUNCIONALIDADES CRÍTICAS (OBLIGATORIAS)
| ID | Funcionalidad | Justificación Academic | Tiempo Est. |
|----|---------------|------------------------|-------------|
| **F1** | Registro y autenticación por roles | Criterio 3.1.3 base | 0.5 días |
| **F2** | Gestión de especialidades y médicos | Datos maestros | 0.5 días |
| **F3** | Creación de agenda médica | Core del sistema | 0.5 días |
| **F4** | Reserva de citas (sin colisión) | Lógica de negocio crítica | 1 día |
| **F5** | Visualización de citas (paciente/médico) | UX mínima | 0.5 días |
| **F6** | Cancelación de citas | Flujo completo | 0.5 días |
| **F7** | Notificaciones básicas (email) | Automatización | 0.5 días |

**TOTAL CORE: 3.5 días**

---

## 📊 ARQUITECTURA MVP

### 🗃️ ESTRUCTURA DE APPS
```
clinicaProyect/
├── accounts/           # Usuario, Paciente, Médico
├── catalog/            # Especialidades (datos maestros)
├── appointments/       # Citas, Agenda
├── notifications/      # Email básico (sin Celery inicial)
└── templates/          # UI mínima Bootstrap
```

### 🔧 STACK SIMPLIFICADO INICIAL
- **Backend**: Django 5 + DRF
- **DB**: SQLite (desarrollo)
- **Email**: Console backend → SMTP simple
- **UI**: Django Templates + Bootstrap CDN
- **Auth**: Django contrib.auth + roles simples

---

## 📅 CRONOGRAMA DETALLADO

### **DÍA 1: FUNDACIONES (8 horas)**
#### Mañana (4h)
- ✅ Configurar entorno virtual
- ✅ Instalar dependencias base
- ✅ Crear apps (accounts, catalog, appointments, notifications)
- ✅ Configurar settings básico

#### Tarde (4h)
- ✅ Implementar modelos core (Usuario, Paciente, Médico, Especialidad)
- ✅ Configurar admin Django
- ✅ Migrar y crear superusuario
- ✅ Cargar datos de prueba

**Entregable**: Admin funcional con datos básicos

### **DÍA 2: CORE BUSINESS (8 horas)**
#### Mañana (4h)
- ✅ Modelos Agenda y Cita
- ✅ Constraints de unicidad críticos
- ✅ Command para generar slots de agenda
- ✅ Tests básicos de modelos

#### Tarde (4h)
- ✅ Serializers DRF básicos
- ✅ ViewSets para especialidades y médicos
- ✅ Endpoint listar disponibilidad
- ✅ Endpoint crear cita (con validación)

**Entregable**: API básica funcional (Postman tests)

### **DÍA 3: INTERFAZ Y FLUJOS (8 horas)**
#### Mañana (4h)
- ✅ Templates base con Bootstrap
- ✅ Login/logout/registro
- ✅ Vista buscar especialidad/médico
- ✅ Vista seleccionar horario

#### Tarde (4h)
- ✅ Vista "Mis Citas" (paciente)
- ✅ Vista "Mi Agenda" (médico)
- ✅ Cancelación de citas
- ✅ Navegación básica

**Entregable**: Flujo web completo

### **DÍA 4: NOTIFICACIONES Y PULIDO (8 horas)**
#### Mañana (4h)
- ✅ Email de confirmación (simple)
- ✅ Manejo de errores básico
- ✅ Validaciones de seguridad
- ✅ Rate limiting básico

#### Tarde (4h)
- ✅ Tests de integración críticos
- ✅ Documentación API
- ✅ README de instalación
- ✅ Datos de demo

**Entregable**: Sistema funcional completo

### **DÍA 5: EMPAQUE Y ENTREGA (4 horas)**
- ✅ Capturas de pantalla
- ✅ Video demo (5 min)
- ✅ Documentación de seguridad OWASP
- ✅ Empaquetado final

---

## 🔒 CRITERIOS DE ACEPTACIÓN MVP

### ✅ FUNCIONAL
- [ ] Usuario puede registrarse y hacer login
- [ ] Paciente puede buscar médicos por especialidad
- [ ] Paciente puede reservar cita en horario disponible
- [ ] Sistema previene doble reserva del mismo slot
- [ ] Médico ve su agenda del día
- [ ] Paciente y médico pueden cancelar citas
- [ ] Email de confirmación se envía

### ✅ TÉCNICO
- [ ] API REST documentada (endpoints core)
- [ ] Base de datos con constraints de integridad
- [ ] Autenticación por roles funcionando
- [ ] Validación de entrada en forms/APIs
- [ ] Manejo básico de errores
- [ ] Responsive básico (móvil/desktop)

### ✅ ACADÉMICO
- [ ] Criterio 3.1.1: Cloud/SaaS documentado ✓
- [ ] Criterio 3.1.2: Confiabilidad/ética implementada ✓
- [ ] Criterio 3.1.3: Prototipo funcional ✓
- [ ] OWASP: Controles básicos aplicados ✓
- [ ] Ley 21.459: Trazabilidad y seguridad ✓

---

## 🎛️ COMANDOS DE DESARROLLO RÁPIDO

### Configuración Inicial
```powershell
# Crear entorno
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Instalar dependencias core
pip install django djangorestframework django-filter python-dotenv

# Crear proyecto
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### Testing Rápido
```powershell
# Cargar datos demo
python manage.py loaddata initial_data.json

# Generar agenda médica
python manage.py generar_slots

# Servidor desarrollo
python manage.py runserver
```

---

## 📦 ENTREGABLES MÍNIMOS

### 📁 Estructura ZIP Final
```
clinica_sistema/
├── README.md                 # Instalación y uso
├── requirements.txt          # Dependencias
├── manage.py                 # Django entry point
├── db.sqlite3               # Base datos demo
├── clinicaProyect/          # Settings y URLs
├── apps/                    # Aplicaciones Django
├── templates/               # UI básica
├── docs/
│   ├── api_documentation.md
│   ├── security_owasp.md
│   └── screenshots/
└── demo_script.txt          # Guión presentación
```

### 📋 Documentación Obligatoria
- **README.md**: Instalación en 5 pasos
- **API Docs**: Endpoints principales con ejemplos
- **Security Report**: Controles OWASP implementados
- **Demo Script**: Guión para presentación 5-8 min

---

## 🚦 SEÑALES DE ÉXITO

### ✅ Día a Día
- **Día 1**: Admin Django con datos ✓
- **Día 2**: API responde correctamente ✓
- **Día 3**: Flujo web funciona end-to-end ✓
- **Día 4**: Email confirmación + validaciones ✓
- **Día 5**: ZIP entregable completo ✓

### ✅ Criterios de Calidad
- **Funcionalidad**: Flujo completo reserva/cancelación sin errores
- **Performance**: Respuesta < 3s en operaciones críticas
- **UX**: Navegación intuitiva, mensajes de error claros
- **Seguridad**: Login seguro, validación entrada, roles respetados

---

## 💡 MANTRAS DEL MVP

1. **"Funciona > Perfecto"** - Priorizar que opere correctamente
2. **"Simple > Complejo"** - Evitar over-engineering  
3. **"Core > Features"** - Completar lo esencial antes que extras
4. **"Documentar > Asumir"** - Cada decisión técnica documentada
5. **"Probar > Confiar"** - Validar funcionamiento continuamente

---

**PRÓXIMO PASO**: Revisar el documento de riesgos y mitigaciones, luego iniciar implementación. 🚀