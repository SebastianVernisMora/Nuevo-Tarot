# 🔮 AGENTS.md - Guía de Desarrollo de Tarot Místico

**Plataforma de Lectura de Tarot con IA usando Flask + Vercel Serverless**

Última Actualización: 15 de Diciembre, 2025

---

## 📋 Referencia Rápida

### Comandos Esenciales

```bash
# Desarrollo Local
python app.py                          # Ejecutar servidor de desarrollo (puerto 5000)
python validate.py                     # Validar preparación para despliegue

# Despliegue
vercel --prod                          # Desplegar a producción
vercel logs                            # Ver logs de despliegue
vercel env add NOMBRE_VARIABLE         # Agregar variable de entorno

# Prueba de Endpoints
curl http://localhost:5000/api/health  # Verificación de salud
curl http://localhost:5000/api/info    # Información de la API
```

### Ubicación de Archivos

- **Puntos de Entrada**: `app.py` (local), `api/index.py` (Vercel serverless)
- **Configuración**: `config.py` (configuración centralizada)
- **Rutas**: `routes/*.py` (enrutamiento basado en blueprints)
- **Lógica de Negocio**: `src/*.py` (servicios, modelos, middleware)
- **Frontend**: `public/tarot_web.html` y `public/tarot_web.js`
- **Pruebas**: Archivadas en `.archive/tests/`

---

## 🏗️ Arquitectura

### Tipo de Proyecto
API REST Flask + Frontend Vanilla JS, desplegado como funciones serverless de Vercel.

### Stack Tecnológico
- **Backend**: Python 3.11, Flask 3.0.0
- **Base de Datos**: SQLAlchemy (SQLite por defecto, PostgreSQL recomendado para producción)
- **Autenticación**: JWT vía Flask-JWT-Extended
- **IA**: Google Gemini API para interpretaciones
- **Despliegue**: Vercel serverless
- **Frontend**: JavaScript Vanilla (sin framework)

### Patrones de Diseño Clave

1. **Application Factory**: `create_app()` en `app.py` para flexibilidad
2. **Arquitectura Blueprint**: Rutas modulares (`auth_bp`, `user_bp`, `reading_bp`, etc.)
3. **Autenticación basada en Decoradores**: `@login_required`, `@premium_required`
4. **Middleware Freemium**: Límites de uso aplicados vía decoradores (`@require_reading_limit`, `@require_spread_access`)
5. **Puntos de Entrada Duales**: `app.py` para desarrollo local, `api/index.py` para Vercel

---

## 📂 Estructura de Directorios

```
Nuevo-Tarot/
├── api/
│   └── index.py              # Punto de entrada serverless Vercel (235 líneas)
├── routes/                   # Manejadores de rutas basados en blueprints
│   ├── auth_routes.py        # Registro, login, logout
│   ├── user_routes.py        # Perfil, preferencias de tema
│   ├── reading_routes.py     # Crear/obtener lecturas de tarot
│   ├── subscription_routes.py # Gestión freemium/premium
│   └── astrology_routes.py   # Cartas natales (funcionalidad opcional)
├── src/                      # Lógica de negocio y utilidades
│   ├── models.py             # Modelos SQLAlchemy (User, Reading, UsageLimit)
│   ├── auth.py               # Configuración JWT, login_required, premium_required
│   ├── middleware.py         # FreemiumMiddleware para límites de uso
│   ├── tarot_reader.py       # Lógica de cartas de tarot (mezcla basada en CSPRNG)
│   ├── tarot_reader_enhanced.py
│   ├── gemini_service.py     # Integración con IA Google Gemini
│   └── astrology_calculator*.py
├── public/
│   ├── tarot_web.html        # Frontend de página única
│   └── tarot_web.js          # Lógica del frontend
├── .archive/                 # Código antiguo archivado, pruebas, docs
├── app.py                    # Servidor de desarrollo local (121 líneas)
├── config.py                 # Configuración centralizada (75 líneas)
├── requirements.txt          # Dependencias Python (optimizado para Vercel)
├── vercel.json               # Configuración de Vercel
├── validate.py               # Script de validación pre-despliegue
├── .env.example              # Plantilla de variables de entorno
└── DEPLOYMENT.md             # Guía detallada de despliegue
```

**Total de código backend**: ~5,000 líneas de Python

---

## 🔧 Configuración

### Variables de Entorno

**Requeridas:**
```bash
SECRET_KEY=<cadena-aleatoria>           # Clave secreta de Flask
JWT_SECRET_KEY=<cadena-aleatoria>       # Clave de firma de tokens JWT
GEMINI_API_KEY=<tu-clave-api>           # Clave API de Google Gemini
```

**Opcionales:**
```bash
DATABASE_URL=postgresql://...           # Conexión a base de datos (por defecto SQLite)
FLASK_ENV=production                    # Entorno (development/production)
PORT=5000                               # Puerto del servidor de desarrollo local
CORS_ORIGINS=http://localhost:3000      # Orígenes permitidos separados por comas
DEFAULT_HOUSE_SYSTEM=P                  # Sistema de casas astrológicas (Placidus)
```

**Generar secretos:**
```python
import secrets
print(secrets.token_urlsafe(32))
```

### Clase Config (`config.py`)

Configuración centralizada con detección de entorno:
- **IS_VERCEL**: Auto-detecta entorno Vercel
- **Base de Datos**: PostgreSQL (producción), SQLite (desarrollo), en memoria (Vercel fallback)
- **JWT**: Tokens de acceso de 1 hora, tokens de refresco de 30 días
- **Freemium**: 3 lecturas diarias para usuarios gratuitos, tipos de tirada limitados
- **CORS**: Auto-configura para dominios Vercel

---

## 🗃️ Modelos de Base de Datos

### Modelo User
```python
class User(db.Model):
    id, email, username, password_hash
    subscription_plan: 'free' | 'premium'
    subscription_start, subscription_end
    theme: 'dark' | 'light'
    language: str
    created_at, last_login, is_active
    # Relaciones: readings, usage_limits
    
    # Métodos:
    set_password(password)
    check_password(password)
    is_premium() -> bool
    to_dict(include_email=False)
```

### Modelo Reading
```python
class Reading(db.Model):
    id, user_id
    spread_type: str  # 'una_carta', 'tres_cartas', 'cruz_celta', etc.
    question: str
    cards_data: str  # Lista serializada en JSON
    interpretation: str
    created_at, is_favorite, notes
    
    # Métodos:
    set_cards(cards_list)
    get_cards() -> list
    to_dict()
```

### Modelo UsageLimit
```python
class UsageLimit(db.Model):
    id, user_id, date
    readings_count: int
    astrology_readings_count: int
```

**Importante**: La base de datos se inicializa en la primera solicitud en Vercel (`initialize_database()` en `api/index.py:46`)

---

## 🛣️ Rutas de la API

### Autenticación (`/api/auth`)
- `POST /register` - Registrar nuevo usuario (email, username, password)
- `POST /login` - Iniciar sesión (retorna access_token, refresh_token)
- `POST /logout` - Cerrar sesión (requiere JWT)
- `POST /refresh` - Refrescar token de acceso

### Usuario (`/api/user`)
- `GET /profile` - Obtener perfil de usuario con estadísticas (requiere JWT)
- `PUT /settings` - Actualizar perfil (username, theme, language) (requiere JWT)
- `PUT /theme` - Actualizar solo preferencia de tema (requiere JWT)
- `GET /usage` - Obtener estadísticas de uso actuales (requiere JWT)
- `GET /stats` - Obtener estadísticas detalladas del usuario (requiere JWT)

### Lecturas (`/api/readings`)
- `POST /` - Crear lectura (requiere JWT, acceso a tirada, límite de lecturas)
- `GET /` - Obtener historial de lecturas con paginación (requiere JWT, soporta filtros)
  - Parámetros de consulta: `page`, `per_page`, `spread_type`, `is_favorite`
- `GET /<id>` - Obtener lectura específica (requiere JWT)
- `PUT /<id>` - Actualizar notas/estado favorito de lectura (requiere JWT)
- `DELETE /<id>` - Eliminar lectura (requiere JWT)
- `POST /<id>/favorite` - Alternar estado favorito (requiere JWT)

### Suscripción (`/api/subscription`) - LEGACY
- `GET /plans` - Obtener planes de suscripción disponibles (público)
- `GET /current` - Obtener estado de suscripción actual (requiere JWT)
- `POST /upgrade` - Actualizar a premium con pago (requiere JWT)
- `POST /cancel` - Cancelar suscripción (requiere JWT)
- `GET /history` - Obtener historial de suscripciones (requiere JWT)

### Leads y Suscripciones NUEVO (`/api/leads`)
- `GET /plans` - Obtener planes disponibles con precios (público)
- `POST /request-subscription` - Solicitar suscripción (crea lead, trial 24h, factura) (requiere JWT)
- `GET /my-leads` - Obtener leads del usuario (requiere JWT)
- `GET /subscription-status` - Estado de suscripción con info de trial (requiere JWT)

### Administración (`/api/admin`) - SOLO ADMINS
- `GET /leads` - Listar todos los leads con filtros (solo admin)
- `GET /leads/{id}` - Detalle completo de lead (solo admin)
- `POST /subscriptions/{id}/confirm-payment` - Confirmar pago y activar (solo admin)
- `POST /subscriptions/{id}/reject` - Rechazar solicitud (solo admin)
- `PUT /leads/{id}/update-status` - Actualizar estado de lead (solo admin)
- `POST /check-trials` - Verificar y expirar trials de 24h (solo admin, usar en cron)
- `GET /stats` - Estadísticas de ventas (solo admin)

### Astrología (`/api/astrology`)
- `POST /birth-chart` - Calcular carta natal (requiere JWT)
- `POST /interpret` - Obtener interpretación de IA (requiere JWT)

### Utilidad
- `GET /api/health` - Verificación de salud (retorna status, version, rutas cargadas)
- `GET /api/info` - Información de la API (endpoints, características)

---

## 🔐 Autenticación y Autorización

### Configuración JWT
```python
# src/auth.py
jwt = JWTManager()

def init_jwt(app):
    jwt.init_app(app)
    # user_identity_loader y user_lookup_loader personalizados
```

### Decoradores

**@login_required**: Requiere token JWT válido
```python
from src.auth import login_required

@route.route('/protegido')
@login_required
def ruta_protegida():
    user_id = get_jwt_identity()
    # ...
```

**@premium_required**: Requiere suscripción premium activa
```python
from src.auth import premium_required

@route.route('/funcionalidad-premium')
@premium_required
def funcionalidad_premium():
    # Solo usuarios premium pueden acceder
```

**Decoradores de Middleware Freemium**:
```python
from src.middleware import require_reading_limit, require_spread_access

@route.route('/lectura')
@login_required
@require_spread_access   # Verifica si el tipo de tirada está permitido para el plan
@require_reading_limit   # Verifica límite diario de lecturas
def crear_lectura():
    # ...
```

### Seguimiento de Uso
```python
# Incrementar uso después de operación exitosa
FreemiumMiddleware.increment_reading_count(user)

# Obtener estadísticas de uso actuales
usage_stats = FreemiumMiddleware.get_usage_stats(user)
# Retorna: { readings_today, readings_remaining, spread_access, is_premium, ... }
```

---

## 🎴 Lógica del Tarot

### TarotSecureShuffler (Basado en CSPRNG)
Toda la mezcla de cartas usa aleatoriedad criptográficamente segura vía módulo `secrets`:
```python
from tarot_secure_random import TarotSecureShuffler

shuffler = TarotSecureShuffler()
shuffled_deck = shuffler.shuffle(deck)
```

**Nunca usar**: `random.shuffle()` o `random.choice()` para lecturas de tarot en producción.

### Tipos de Tirada
- `una_carta` - Carta única (gratuito)
- `tres_cartas` - Tres cartas (gratuito)
- `cruz_celta` - Cruz Celta (premium)
- `herradura` - Tirada herradura (premium)
- `relacion`, `amor`, `anual`, `decision`, `chakras` (premium)

---

## 🤖 Integración con IA (Gemini)

### GeminiAstrologyService
```python
from src.gemini_service import GeminiAstrologyService

service = GeminiAstrologyService(api_key=Config.GEMINI_API_KEY)

# Generar interpretación
interpretation = service.interpret_house_placement(
    planet_name="Sol",
    house_number=10,
    sign="Leo",
    degree=15.3
)
```

**Configuración**:
- Modelo: `gemini-pro`
- Temperatura: 0.7 (equilibrio creatividad/coherencia)
- Tokens máximos: 2048
- Configuración de seguridad: Permisiva para contenido astrológico

**Manejo de Errores**: Siempre capturar excepciones de la API Gemini y proporcionar respuestas de respaldo.

---

## 🚀 Despliegue (Vercel)

### Configuración de Vercel (`vercel.json`)

**Enfoque moderno** (sin propiedad `builds` deprecada):
```json
{
  "version": 2,
  "rewrites": [
    { "source": "/api/(.*)", "destination": "/api/index.py" },
    { "source": "/(.*)", "destination": "/public/tarot_web.html" }
  ],
  "functions": {
    "api/index.py": {
      "runtime": "python3.11",
      "memory": 1024,
      "maxDuration": 30
    }
  },
  "regions": ["iad1"]
}
```

### Punto de Entrada Serverless (`api/index.py`)

Diferencias clave con `app.py`:
1. **Configuración de rutas**: Agrega directorio padre a `sys.path`
2. **Carga perezosa de rutas**: Maneja dependencias faltantes con gracia (ej. astrología)
3. **Inicialización de BD**: Crea tablas en primera solicitud (sistema de archivos efímero)
4. **Logging**: Logging estructurado para Vercel
5. **Sin ejecución `if __name__ == '__main__'`** - Vercel importa `app` directamente

**Truco**: La variable `app` de Flask debe estar a nivel de módulo. El runtime Python de Vercel la busca automáticamente.

### Flujo de Despliegue

1. **Validar localmente**:
   ```bash
   python validate.py
   ```

2. **Desplegar**:
   ```bash
   vercel --prod
   ```

3. **Establecer variables de entorno** (vía CLI o Dashboard):
   ```bash
   vercel env add SECRET_KEY
   vercel env add JWT_SECRET_KEY
   vercel env add GEMINI_API_KEY
   ```

4. **Probar despliegue**:
   ```bash
   curl https://tu-app.vercel.app/api/health
   ```

### Despliegue Continuo
- **Auto-despliegue en push**: rama `main` → producción, otras ramas → preview
- **Despliegue manual**: `vercel` (preview) o `vercel --prod` (producción)

---

## 📦 Dependencias

### Producción (`requirements.txt`)

**Optimizado para Vercel** (sin dependencias pesadas):
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-JWT-Extended==4.6.0
Flask-CORS==4.0.0
Flask-Migrate==4.0.5
Werkzeug==3.0.1
PyJWT==2.8.0
python-dotenv==1.0.0
pytz==2023.3
google-generativeai==0.3.2
```

**Tamaño total**: ~50-80 MB (muy por debajo del límite de 250 MB de Vercel)

**Removidas para Vercel**:
- `numpy`, `matplotlib`, `scipy` (visualización/matemáticas pesadas)
- `pyswisseph` (cálculos astrológicos, 20-30 MB)
- `timezonefinder` (archivos de datos grandes)

**Características de astrología**: Deshabilitadas o usan implementaciones ligeras cuando faltan dependencias pesadas.

---

## 🎨 Convenciones de Código

### Estilo General
- **Idioma**: Español para strings de cara al usuario, Inglés para código/comentarios
- **Nomenclatura**: Snake_case para funciones/variables Python, PascalCase para clases
- **Docstrings**: Español, formato estilo Google
- **Longitud de línea**: 100-120 caracteres (flexible)

### Blueprints de Flask
```python
# routes/ejemplo_routes.py
from flask import Blueprint, request, jsonify

ejemplo_bp = Blueprint('ejemplo', __name__, url_prefix='/api/ejemplo')

@ejemplo_bp.route('/', methods=['GET'])
def obtener_ejemplo():
    """Descripción breve en español"""
    try:
        # Implementación
        return jsonify({'data': resultado}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Mensaje de error', 'details': str(e)}), 500
```

### Patrón de Manejo de Errores
Siempre usar try-except con rollback:
```python
try:
    # Operaciones de base de datos
    db.session.add(obj)
    db.session.commit()
    return jsonify({'success': True}), 200
except Exception as e:
    db.session.rollback()
    return jsonify({'error': 'Mensaje de usuario', 'details': str(e)}), 500
```

### Respuestas JSON
Formato estándar:
```json
// Éxito
{
  "message": "Mensaje de éxito",
  "data": { ... },
  "usage": { "readings_today": 1, "readings_remaining": 2 }
}

// Error
{
  "error": "Mensaje de error amigable",
  "details": "Detalles técnicos (opcional)",
  "upgrade_required": true  // Para límites freemium
}
```

### Consultas de Base de Datos
- **Filtrar por usuario**: Siempre filtrar por `user_id` para datos específicos del usuario
- **Paginación**: Usar parámetros `page` y `per_page` (por defecto: 20 por página)
- **Ordenamiento**: Ordenar por `created_at.desc()` para más recientes primero

### Mejores Prácticas de Seguridad
- **Hashing de contraseñas**: Usar `generate_password_hash()` y `check_password_hash()` (Werkzeug)
- **Sin secretos en código**: Todos los secretos vía variables de entorno
- **Inyección SQL**: Siempre usar ORM SQLAlchemy, nunca strings SQL crudos
- **JWT**: Almacenar tokens del lado del cliente, validar en cada solicitud
- **CORS**: Listar explícitamente orígenes permitidos en config

---

## 🧪 Pruebas

### Pruebas Manuales

**Verificación de salud**:
```bash
curl http://localhost:5000/api/health
```

**Registrar usuario**:
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"password123"}'
```

**Iniciar sesión**:
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

**Crear lectura** (con JWT):
```bash
curl -X POST http://localhost:5000/api/readings/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TU_TOKEN_JWT" \
  -d '{
    "spread_type": "una_carta",
    "question": "¿En qué debería enfocarme hoy?",
    "cards": [{"nombre": "El Loco", "invertida": false}]
  }'
```

### Pruebas Archivadas
Las suites de pruebas antiguas están en `.archive/tests/`:
- `test_api.py` - Pruebas de endpoints de API
- `test_astrology.py` - Cálculos de astrología
- `test_secure_randomness.py` - Validación CSPRNG
- `test_integration.py` - Pruebas end-to-end

**Nota**: Estas pruebas pueden necesitar actualizaciones para la estructura actual del código.

---

## 🐛 Solución de Problemas

### Problemas Comunes

**1. Errores de Importación en Vercel**
- **Síntoma**: `ModuleNotFoundError` en logs de Vercel
- **Causa**: Dependencia faltante o problemas de ruta
- **Solución**: Verificar `requirements.txt`, asegurar que `sys.path` incluye directorio padre en `api/index.py`

**2. Base de Datos No Persiste**
- **Síntoma**: Datos perdidos después de despliegue/reinicio
- **Causa**: Usando SQLite en sistema de archivos efímero de Vercel
- **Solución**: Establecer `DATABASE_URL` a PostgreSQL en variables de entorno

**3. Token JWT Inválido**
- **Síntoma**: 401 Unauthorized en rutas protegidas
- **Causa**: Token expirado o discrepancia en `JWT_SECRET_KEY`
- **Solución**: Verificar que `JWT_SECRET_KEY` es consistente entre despliegues

**4. Límites Freemium No Funcionan**
- **Síntoma**: Usuarios gratuitos pueden acceder a características premium
- **Causa**: Decoradores de middleware faltantes
- **Solución**: Asegurar que `@require_spread_access` y `@require_reading_limit` están aplicados

**5. Errores CORS**
- **Síntoma**: Navegador bloquea solicitudes desde frontend
- **Causa**: Origen no en `CORS_ORIGINS`
- **Solución**: Agregar URL del frontend a variable de entorno `CORS_ORIGINS`

**6. Errores de API Gemini**
- **Síntoma**: Errores 500 en solicitudes de interpretación de IA
- **Causa**: Clave API inválida o límite de tasa excedido
- **Solución**: Verificar `GEMINI_API_KEY`, revisar cuota de API Gemini

### Depuración

**Desarrollo local**:
```bash
FLASK_ENV=development python app.py
# Modo debug habilitado, páginas de error detalladas
```

**Logs de Vercel**:
```bash
vercel logs --follow
```

**Inspección de base de datos** (local):
```bash
python
>>> from app import create_app
>>> from src.models import db, User
>>> app = create_app()
>>> with app.app_context():
...     users = User.query.all()
...     print(users)
```

---

## 📝 Flujo de Desarrollo

### Agregar una Nueva Ruta

1. **Crear blueprint** en `routes/nueva_routes.py`:
   ```python
   from flask import Blueprint
   
   nueva_bp = Blueprint('nueva', __name__, url_prefix='/api/nueva')
   
   @nueva_bp.route('/', methods=['GET'])
   def obtener_nueva():
       return jsonify({'message': 'Nueva ruta'}), 200
   ```

2. **Registrar en `app.py`**:
   ```python
   from routes.nueva_routes import nueva_bp
   app.register_blueprint(nueva_bp)
   ```

3. **Registrar en `api/index.py`** (con manejo de errores):
   ```python
   try:
       from routes.nueva_routes import nueva_bp
       app.register_blueprint(nueva_bp)
       ROUTES_LOADED['nueva'] = True
   except ImportError as e:
       ROUTES_LOADED['nueva'] = False
       logger.warning(f"⚠️  Rutas nuevas no cargadas: {e}")
   ```

4. **Probar localmente**: `python app.py`

5. **Desplegar**: `vercel --prod`

### Agregar un Nuevo Modelo

1. **Definir en `src/models.py`**:
   ```python
   class NuevoModelo(db.Model):
       __tablename__ = 'nueva_tabla'
       id = db.Column(db.Integer, primary_key=True)
       # ...
   ```

2. **Crear migración** (si se usa Flask-Migrate):
   ```bash
   flask db migrate -m "Agregar NuevoModelo"
   flask db upgrade
   ```

3. **Para Vercel**: Las tablas se crean automáticamente en primera solicitud (no se necesitan migraciones)

### Modificar Configuración

1. **Editar `config.py`**:
   ```python
   class Config:
       NUEVA_CONFIGURACION = os.environ.get('NUEVA_CONFIGURACION', 'valor_por_defecto')
   ```

2. **Establecer en entorno** (local):
   ```bash
   echo "NUEVA_CONFIGURACION=valor" >> .env
   ```

3. **Establecer en Vercel**:
   ```bash
   vercel env add NUEVA_CONFIGURACION
   ```

---

## 🔍 Trampas Importantes

### 1. Inicialización de Base de Datos en Vercel
**Trampa**: Las funciones de Vercel tienen sistemas de archivos efímeros. La base de datos SQLite se reinicia en arranques en frío.

**Solución**: Usar PostgreSQL para producción, o aceptar SQLite en memoria para pruebas. Las tablas de base de datos se crean en `initialize_database()` (api/index.py:46).

### 2. Cambios de Configuración de Vercel
**Trampa**: Las propiedades `builds` y `routes` están deprecadas. Usar ambas `builds` y `functions` causa errores de despliegue.

**Solución**: Usar solo propiedades modernas `rewrites` y `functions`. Ver `vercel.json`.

### 3. Tipo de Identidad JWT
**Trampa**: `get_jwt_identity()` puede retornar string o int dependiendo de la creación del token.

**Solución**: Siempre convertir a int en rutas:
```python
user_id = get_jwt_identity()
if isinstance(user_id, str):
    user_id = int(user_id)
```

### 4. CORS con Credenciales
**Trampa**: El frontend necesita `credentials: 'include'` y el backend necesita `supports_credentials=True`.

**Solución**: Configurado en configuración CORS de `app.py` y `api/index.py`.

### 5. Características de Astrología Deshabilitadas
**Trampa**: Dependencias pesadas (pyswisseph, numpy) removidas para límites de tamaño de despliegue de Vercel.

**Solución**: Las rutas de astrología usan implementaciones ligeras o degradan con gracia. Verificar `ROUTES_LOADED['astrology']` en `/api/health`.

### 6. Español vs Inglés
**Trampa**: Mezcla de español (mensajes de usuario, docstrings) e inglés (código, nombres de variables).

**Solución**: Mantener strings de cara al usuario en español, código/comentarios pueden ser en inglés. Ser consistente dentro de cada archivo.

### 7. Rutas de Archivo en Vercel
**Trampa**: Estructura de directorios diferente entre local (`.`) y Vercel (`/var/task`).

**Solución**: Usar `Path(__file__).parent` para rutas relativas, o `sys.path.insert` para importaciones (ver api/index.py:9-12).

### 8. Sin Migraciones de Base de Datos en Vercel
**Trampa**: Flask-Migrate no funciona bien con almacenamiento efímero serverless.

**Solución**: Usar `db.create_all()` para esquemas simples, o gestionar migraciones vía conexión de administración PostgreSQL separada.

---

## 📚 Recursos

### Documentación
- **Flask**: https://flask.palletsprojects.com/
- **Flask-SQLAlchemy**: https://flask-sqlalchemy.palletsprojects.com/
- **Flask-JWT-Extended**: https://flask-jwt-extended.readthedocs.io/
- **Vercel Python**: https://vercel.com/docs/functions/serverless-functions/runtimes/python
- **Google Gemini**: https://ai.google.dev/docs

### Archivos del Proyecto
- **README.md**: Documentación de cara al usuario, inicio rápido de despliegue
- **DEPLOYMENT.md**: Guía detallada de despliegue, solución de problemas
- **DEPLOYMENT_STATUS.md**: Resultados de validación, resumen de configuración
- **.env.example**: Plantilla de variables de entorno
- **ENDPOINTS_VERIFICATION.md**: Reporte completo de verificación de endpoints

### Servicios Externos
- **Claves API Gemini**: https://makersuite.google.com/app/apikey
- **Panel Vercel**: https://vercel.com/dashboard
- **Hosting PostgreSQL**: Supabase, Neon, Railway

---

## 🎯 Mejores Prácticas para Agentes

### Al Modificar este Código Base

1. **Siempre revisar `config.py`** para valores configurables antes de hardcodear
2. **Usar blueprints** para nuevas rutas (no agregar directamente a app.py)
3. **Aplicar decoradores de autenticación** consistentemente (`@login_required`, `@premium_required`)
4. **Probar ambos puntos de entrada** (`app.py` y `api/index.py`) antes de desplegar
5. **Actualizar `ROUTES_LOADED`** al agregar nuevos blueprints en `api/index.py`
6. **Validar con `validate.py`** antes del despliegue
7. **Nunca hacer commit del archivo `.env`** (usar `.env.example` como plantilla)
8. **Actualizar este AGENTS.md** al hacer cambios arquitectónicos
9. **TODA la documentación debe estar en ESPAÑOL** - Esto incluye comentarios en código, docstrings, mensajes de error, y archivos de documentación

### Al Agregar Características

1. **Revisar tier freemium**: ¿Esta característica requiere premium? Agregar decoradores de middleware.
2. **Cambios de base de datos**: Agregar nuevos modelos a `src/models.py`, actualizar métodos `to_dict()`
3. **Integración IA**: Usar patrón `GeminiAstrologyService` para nuevas características de IA
4. **Sincronización de frontend**: Actualizar `public/tarot_web.js` si se agregan nuevos endpoints de API
5. **Manejo de errores**: Siempre retornar errores JSON con mensajes amigables
6. **Documentación en español**: Todos los comentarios, docstrings y documentación en español

### Al Depurar

1. **Revisar endpoint de salud** primero: `/api/health` muestra qué rutas se cargaron
2. **Revisar logs de Vercel**: `vercel logs --follow` para depuración en tiempo real
3. **Probar localmente primero**: `python app.py` antes de desplegar a Vercel
4. **Validar tokens JWT**: Usar jwt.io para decodificar e inspeccionar tokens
5. **Estado de base de datos**: Consultar modelos en REPL Python con `app.app_context()`

### Consideraciones de Rendimiento

1. **Consultas de base de datos**: Usar `lazy='dynamic'` para relaciones grandes
2. **Paginación**: Siempre paginar endpoints de lista (ver `reading_routes.py:69-102`)
3. **Caché**: Considerar Redis para datos frecuentemente accedidos (aún no implementado)
4. **API Gemini**: Cachear interpretaciones para reducir llamadas de API (mejora futura)
5. **Assets estáticos**: Servidos vía CDN Vercel con headers de caché (vercel.json:14-24)

---

## 🚦 Estado Actual

### ✅ Funcionando
- Registro de usuarios, inicio de sesión, autenticación JWT
- Límites freemium (3 lecturas diarias, tiradas limitadas)
- Lecturas de tarot con aleatoriedad segura (CSPRNG)
- Historial de lecturas con paginación
- Persistencia de tema (modo oscuro/claro)
- Despliegue Vercel con funciones serverless
- Endpoints de verificación de salud e información de API
- Gestión de suscripción premium

### ⚠️ Limitado
- Características de astrología (implementaciones ligeras, sin pyswisseph)
- Persistencia de base de datos en Vercel (usar PostgreSQL para producción)
- Sin pruebas automatizadas en pipeline CI/CD

### 🔜 Mejoras Futuras
- Caché Redis para interpretaciones Gemini
- Limitación de tasa en endpoints de API
- Verificación de email para nuevos usuarios
- Integración de pagos (Stripe) para actualizaciones premium
- App móvil (React Native)
- Internacionalización (i18n) más allá del español
- Suite de pruebas comprehensiva

---

## 🌐 Directivas de Idioma

### Para Todos los Agentes de IA

**CRÍTICO**: Toda la documentación, comentarios en código, docstrings, mensajes de error y comunicación con el usuario DEBEN estar en español.

#### Excepciones Permitidas
- Nombres de variables y funciones pueden estar en inglés (convención Python estándar)
- Nombres de clases pueden estar en inglés (convención Python estándar)
- Comandos y código (inherentemente en inglés)
- URLs y nombres de servicios externos
- Nombres de librerías y frameworks

#### Ejemplos

✅ **Correcto**:
```python
def obtener_lecturas_usuario(user_id):
    """
    Obtiene todas las lecturas de un usuario específico.
    
    Args:
        user_id: ID del usuario
        
    Returns:
        Lista de lecturas del usuario
    """
    try:
        lecturas = Reading.query.filter_by(user_id=user_id).all()
        return lecturas
    except Exception as e:
        logger.error(f"Error al obtener lecturas: {e}")
        return []
```

❌ **Incorrecto**:
```python
def get_user_readings(user_id):
    """
    Gets all readings for a specific user.
    
    Args:
        user_id: User ID
        
    Returns:
        List of user readings
    """
    try:
        readings = Reading.query.filter_by(user_id=user_id).all()
        return readings
    except Exception as e:
        logger.error(f"Error getting readings: {e}")
        return []
```

#### Mensajes de Error
```python
# ✅ Correcto
return jsonify({'error': 'Usuario no encontrado'}), 404
return jsonify({'error': 'No tienes permiso para acceder a este recurso'}), 403

# ❌ Incorrecto
return jsonify({'error': 'User not found'}), 404
return jsonify({'error': 'You do not have permission to access this resource'}), 403
```

#### Documentación
- Todos los archivos `.md` en español
- Comentarios en código en español
- Docstrings en español
- README, DEPLOYMENT, y guías en español

---

## 📞 Soporte y Contacto

Para preguntas o problemas:
1. Revisar **DEPLOYMENT.md** para problemas específicos de despliegue
2. Revisar **README.md** para uso general
3. Inspeccionar logs de Vercel: `vercel logs`
4. Validar configuración: `python validate.py`
5. Revisar **ENDPOINTS_VERIFICATION.md** para información de endpoints

---

**¡Feliz codificación! 🔮✨**

*Esta guía se mantiene para agentes de IA y desarrolladores humanos trabajando en Tarot Místico.*

*Toda la documentación debe estar en ESPAÑOL.*

## 💰 Sistema de Leads y Facturación

### Precios de Suscripción Anual

| Plan | Precio Base | IVA (16%)* | Total con Factura |
|------|-------------|------------|-------------------|
| Básico | $500 USD | +$80 | $580 USD |
| Profesional | $1,000 USD | +$160 | $1,160 USD |
| Empresarial | $1,500 USD | +$240 | $1,740 USD |

*IVA solo se aplica si el cliente requiere factura

### Flujo del Sistema

1. **Usuario solicita suscripción** → Sistema genera Lead
2. **Trial de 24 horas** → Acceso inmediato al plan solicitado
3. **Factura automática** → Si requiere, se genera y envía vía Resend
4. **Equipo de ventas contacta** → Notificación automática a ADMIN_EMAIL
5. **Confirmación de pago** → Admin marca pago como confirmado en sistema
6. **Activación** → Suscripción se activa por 1 año completo
7. **Expiración automática** → Si no se confirma pago en 24h, trial expira

### Servicios Principales

#### InvoiceService (`src/invoice_service.py`)
- `generate_invoice_number()` - Genera número único FAC-YYYYMMDD-XXXX
- `calculate_amounts()` - Calcula subtotal, IVA, total
- `create_invoice()` - Crea factura en BD
- `generate_invoice_html()` - Genera HTML profesional para email
- `send_invoice_email()` - Envía factura vía Resend
- `notify_sales_team()` - Notifica nuevo lead al admin

#### TrialManager (`src/trial_manager.py`)
- `check_and_expire_trials()` - Verifica y expira trials de 24h
- `get_trial_status()` - Obtiene estado de trial para usuario
- `can_user_access_premium_features()` - Verifica acceso premium (incluye trials)

### Estados de Lead

- `new` - Recién creado, pendiente de contacto
- `contacted` - Ventas ya contactó al cliente
- `negotiating` - En negociación
- `closed_won` - Pago confirmado
- `closed_lost` - No se concretó o trial expiró

### Estados de Subscription

- `pending` - Solicitud creada
- `trial` - Periodo de prueba de 24h activo
- `active` - Pago confirmado, suscripción activa
- `cancelled` - Cancelada
- `expired` - Trial expiró sin pago

### Configuración de Email (Resend)

**Variables requeridas**:
```bash
RESEND_API_KEY=re_xxxxxxxxxxxx
ADMIN_EMAIL=tu-email@outlook.com
SALES_EMAIL=ventas@tarotmistico.com
INVOICE_FROM_EMAIL=facturas@tarotmistico.com
```

**Emails automáticos**:
1. **Factura al cliente** - Con IVA si aplica
2. **Notificación a ventas** - Con toda la info del lead

