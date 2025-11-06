"""
=== CONFIGURACIÓN SISTEMA CONSULTAS MÉDICAS ===
Proyecto Académico - Evaluación EV3 - Ingeniería de Software
Universidad: INACAP

PROPÓSITO: Sistema web para gestión de citas médicas online
ALCANCE: MVP con autenticación, reservas, agenda y notificaciones

Configuración optimizada para:
- ✅ Desarrollo académico claro y comprensible  
- ✅ Seguridad básica (OWASP Top 10)
- ✅ Cumplimiento Ley 21.459 (delitos informáticos)
- ✅ Escalabilidad futura
"""

from pathlib import Path
import os

# TEMPORAL: Comentar dotenv para MVP - descomentar cuando se instale
# from dotenv import load_dotenv

# Cargar variables de entorno (.env) - BUENA PRÁCTICA SEGURIDAD  
# OPTIMIZACIÓN: En producción usar variables del sistema
# load_dotenv()

# Ruta base del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# =====================================================
# 🔒 CONFIGURACIÓN DE SEGURIDAD
# =====================================================

# ACADÉMICO: Clave secreta para desarrollo (cambiar en producción)
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-8h_0rq53y7g=n1b4dxjvz0#=%kw-7f1yg+atstolpr@0*82snc')

# Modo desarrollo (DEBUG=False en producción)
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# Hosts permitidos (configurar para producción)
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# =====================================================
# 📦 APLICACIONES DEL PROYECTO
# =====================================================

DJANGO_APPS = [
    'django.contrib.admin',          # Interface administrativa
    'django.contrib.auth',           # Sistema de autenticación
    'django.contrib.contenttypes',   # Tipos de contenido
    'django.contrib.sessions',       # Manejo de sesiones
    'django.contrib.messages',       # Sistema de mensajes
    'django.contrib.staticfiles',    # Archivos estáticos (CSS, JS)
]

THIRD_PARTY_APPS = [
    # ✅ REACTIVADO: APIs funcionales para integración frontend
    'rest_framework',               # Django REST Framework - APIs
    'django_filters',              # Filtros para APIs (búsqueda avanzada)
]

LOCAL_APPS = [
    'accounts',                    # 👥 Usuarios, Pacientes, Médicos
    'catalog',                     # 📚 Especialidades médicas  
    'appointments',                # 📅 Citas y agenda médica
    'notifications',               # 📧 Emails y notificaciones
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# =====================================================
# 🛡️ MIDDLEWARE (Capas de Seguridad y Procesamiento)
# =====================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',      # Cabeceras seguridad
    'django.contrib.sessions.middleware.SessionMiddleware',  # Manejo sesiones
    'django.middleware.common.CommonMiddleware',          # Funcionalidades comunes
    'django.middleware.csrf.CsrfViewMiddleware',         # Protección CSRF (OWASP)
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Autenticación
    'django.contrib.messages.middleware.MessageMiddleware',     # Mensajes flash
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Anti-clickjacking
    
    # FUTURO: Agregar para seguridad avanzada
    # 'django_ratelimit.middleware.RatelimitMiddleware',  # Rate limiting
    # 'axes.middleware.AxesMiddleware',                   # Protección fuerza bruta
]

# Configuración de URLs principales
ROOT_URLCONF = 'clinicaProyect.urls'

# =====================================================
# 🎨 CONFIGURACIÓN DE TEMPLATES (Interfaz Web)
# =====================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # ✅ Carpeta templates global
        'APP_DIRS': True,                  # Buscar templates en apps
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # Para {% csrf_token %}
                'django.contrib.auth.context_processors.auth',  # Usuario actual
                'django.contrib.messages.context_processors.messages',  # Mensajes
            ],
        },
    },
]

# Aplicación WSGI para despliegue
WSGI_APPLICATION = 'clinicaProyect.wsgi.application'

# =====================================================
# 👥 CONFIGURACIÓN MODELO USUARIO PERSONALIZADO
# =====================================================

# Usar nuestro modelo Usuario personalizado
AUTH_USER_MODEL = 'accounts.Usuario'

# =====================================================
# 🗃️ CONFIGURACIÓN BASE DE DATOS
# =====================================================

# MySQL con XAMPP - Configuración académica
# ✅ Más realista que SQLite para proyecto profesional
# ✅ Mejor para concurrencia y transacciones
DATABASES = {
    'default': {
        'ENGINE': 'mysql.connector.django',  # Conector MySQL oficial
        'NAME': 'clinicadb',               # Nombre de la base de datos
        'USER': 'root',                    # Usuario XAMPP por defecto
        'PASSWORD': '',                    # Sin contraseña en XAMPP local
        'HOST': 'localhost',               # Servidor local
        'PORT': '3307',                    # Puerto XAMPP (puede ser 3306)
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",  # Modo estricto
            'charset': 'utf8mb4',          # ✅ Soporte completo Unicode
            'autocommit': True,            # ✅ Auto-commit para desarrollo
        }
    }
}

# NOTA ACADÉMICA: 
# - XAMPP incluye phpMyAdmin para gestión visual de BD
# - Puerto 3307 es común en XAMPP para evitar conflictos
# - Charset utf8mb4 soporta emojis y caracteres especiales

# FUTURO: Configuración PostgreSQL para producción
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': os.getenv('DB_NAME', 'clinica_db'),
#         'USER': os.getenv('DB_USER', 'postgres'),
#         'PASSWORD': os.getenv('DB_PASSWORD'),
#         'HOST': os.getenv('DB_HOST', 'localhost'),
#         'PORT': os.getenv('DB_PORT', '5432'),
#     }
# }

# =====================================================
# 🔐 VALIDACIÓN DE CONTRASEÑAS (Seguridad OWASP)
# =====================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 8}  # ✅ Mínimo 8 caracteres
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# =====================================================
# 🌐 CONFIGURACIÓN INTERNACIONAL
# =====================================================

LANGUAGE_CODE = 'es-cl'           # Español Chile (contexto académico)
TIME_ZONE = 'America/Santiago'    # Zona horaria Chile

USE_I18N = True    # Internacionalización
USE_TZ = True      # Usar zonas horarias

# =====================================================
# 📁 ARCHIVOS ESTÁTICOS (CSS, JS, Imágenes)
# =====================================================

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # ✅ Carpeta static global

# FUTURO: Para producción
# STATIC_ROOT = BASE_DIR / 'staticfiles'
# MEDIA_URL = '/media/'
# MEDIA_ROOT = BASE_DIR / 'media'

# =====================================================
# 📧 CONFIGURACIÓN EMAIL (Notificaciones)
# =====================================================

# Desarrollo: mostrar emails en consola
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# FUTURO: SMTP real para producción
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
# EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = os.getenv('EMAIL_USER')
# EMAIL_HOST_PASSWORD = os.getenv('EMAIL_PASSWORD')
# DEFAULT_FROM_EMAIL = 'Sistema Clínica <sistema@clinica.cl>'

# =====================================================
# 🔧 CONFIGURACIÓN DJANGO REST FRAMEWORK
# =====================================================

# TEMPORAL: Comentado para MVP básico - descomentar cuando se agreguen las APIs
# ✅ CONFIGURACIÓN DJANGO REST FRAMEWORK (REACTIVADO)
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',  # ✅ Seguridad por defecto
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,  # ✅ Paginación para performance
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
}

# =====================================================
# 🛡️ CONFIGURACIÓN SEGURIDAD ADICIONAL
# =====================================================

# CSRF y Cookies (para producción con HTTPS)
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000  # 1 año
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# =====================================================
# ⚙️ CONFIGURACIÓN TÉCNICA DJANGO
# =====================================================

# Modelo de Usuario personalizado (DEBE estar antes de primera migración)
AUTH_USER_MODEL = 'accounts.Usuario'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Logging básico para desarrollo
# OPTIMIZACIÓN: Configurar logging comprehensivo para producción
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
        },
    },
}
