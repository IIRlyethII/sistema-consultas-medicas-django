# 📁 ESTRUCTURA DEL PROYECTO - SISTEMA CONSULTAS MÉDICAS
# Evaluación EV3 - Ingeniería de Software - INACAP

## 🏗️ ARQUITECTURA POR APPS (Separación de Responsabilidades)

```
clinicaProyect/                    # Proyecto principal Django
├── 📦 accounts/                   # 👥 Gestión de Usuarios, Roles y Autenticación
│   ├── models.py                  #    - Usuario base, Paciente, Médico
│   ├── views.py                   #    - Login, registro, perfiles
│   ├── serializers.py             #    - APIs de autenticación
│   └── admin.py                   #    - Interface administrativa usuarios
│
├── 📦 catalog/                    # 📚 Catálogos y Datos Maestros
│   ├── models.py                  #    - Especialidades médicas
│   ├── views.py                   #    - Listados públicos
│   └── admin.py                   #    - Gestión especialidades
│
├── 📦 appointments/               # 📅 Core del Negocio: Citas y Agenda
│   ├── models.py                  #    - Cita, Agenda, Slots disponibles
│   ├── views.py                   #    - Reservar, cancelar, consultar
│   ├── serializers.py             #    - APIs de citas
│   └── utils.py                   #    - Lógica validación slots
│
├── 📦 notifications/              # 📧 Comunicaciones y Alertas
│   ├── models.py                  #    - Registro de notificaciones
│   ├── tasks.py                   #    - Envío emails (futuro: Celery)
│   └── utils.py                   #    - Helpers de email/SMS
│
├── 📦 templates/                  # 🎨 Interfaces Web (Bootstrap)
│   ├── base.html                  #    - Plantilla base responsive
│   ├── accounts/                  #    - Login, registro
│   └── appointments/              #    - Reserva, mis citas
│
├── 📦 static/                     # 🎯 Recursos Estáticos
│   ├── css/                       #    - Estilos personalizados
│   └── js/                        #    - JavaScript básico
│
└── 📦 clinicaProyect/            # ⚙️ Configuración Global
    ├── settings.py                #    - Configuración académica clara
    ├── urls.py                    #    - Rutas principales
    └── wsgi.py                    #    - Despliegue
```

## 🎯 PRINCIPIOS ARQUITECTÓNICOS APLICADOS

### 📋 **Separación de Responsabilidades (SoC)**
- **accounts**: Todo lo relacionado con usuarios
- **catalog**: Datos de referencia 
- **appointments**: Lógica de negocio central
- **notifications**: Comunicaciones externas

### 🔗 **Bajo Acoplamiento**
- Cada app puede funcionar independientemente
- APIs REST permiten separar frontend/backend
- Modelos relacionados por FK, no herencia compleja

### 📈 **Alta Cohesión** 
- Funcionalidades relacionadas agrupadas
- Modelos de dominio claros y específicos

### 🔄 **Escalabilidad**
- Estructura permite agregar apps futuras
- APIs preparadas para múltiples clientes
- Base para microservicios si es necesario

## 💡 NOTAS ACADÉMICAS

**Ventajas de esta estructura:**
- ✅ Fácil de entender y navegar
- ✅ Permite trabajo en equipo (cada dev una app)
- ✅ Testing independiente por funcionalidad
- ✅ Deployment granular si es necesario

**Consideraciones futuras:**
- 🔄 Cada app puede tener su propia base de datos
- 🔄 APIs pueden exponerse como microservicios
- 🔄 Frontend puede separarse completamente (SPA)

---
*Estructura creada siguiendo buenas prácticas Django y principios de Ingeniería de Software*