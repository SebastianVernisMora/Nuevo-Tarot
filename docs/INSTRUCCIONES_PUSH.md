# 🚀 Instrucciones para Push y Delegación

**Estado**: Código completo y commiteado localmente

---

## 📊 Estado Actual

**Commit Creado**:
```
a47347f feat: Sistema completo de leads, facturación y verificación de astrología
```

**Cambios**:
- 35 archivos modificados
- 11,888 inserciones
- 18 eliminaciones

**Archivos Listos**:
- ✅ 21 archivos nuevos
- ✅ 14 archivos modificados
- ✅ .gitignore configurado

---

## 🔐 Hacer Push a GitHub

### Opción 1: Con Token Personal (Recomendado)

```bash
cd /home/admin/Nuevo-Tarot

# 1. Generar Personal Access Token en GitHub
# Ir a: Settings → Developer settings → Personal access tokens → Tokens (classic)
# Generar token con scope 'repo'

# 2. Configurar credenciales
git config credential.helper store

# 3. Push (te pedirá usuario y token)
git push origin master
# Username: SebastianVernis
# Password: <pegar-token-aqui>
```

### Opción 2: Con SSH

```bash
# Si tienes SSH key configurada
git push origin master
```

### Opción 3: Cambiar Remote a SSH

```bash
# Ver remote actual
git remote -v

# Cambiar a SSH
git remote set-url origin git@github.com:SebastianVernis/Nuevo-Tarot.git

# Push
git push origin master
```

---

## 📋 Verificar Después del Push

1. **Ver commit en GitHub**:
   - https://github.com/SebastianVernis/Nuevo-Tarot/commits/master

2. **Verificar archivos**:
   - Debe haber 21 archivos nuevos
   - Documentación visible

3. **Verificar Actions** (si hay CI/CD):
   - Ver si hay workflows ejecutándose

---

## 🎯 Delegar Frontend a Remote-Code

### Información a Proporcionar

**1. Link al Repositorio**:
```
https://github.com/SebastianVernis/Nuevo-Tarot
```

**2. Documentación Principal**:
- Leer `AGENTS.md` primero (guía maestra)
- Ver `ESTADO_PROYECTO.md` para contexto
- Revisar `CAPACIDADES_APP.md` para scope completo

**3. Tareas Específicas**:

#### Fase 1: Autenticación (Prioridad ALTA)
```
Implementar pantallas de login y registro que se integren con:
- POST /api/auth/register
- POST /api/auth/login
- POST /api/auth/logout

Requerimientos:
- Modal o página separada
- Validación en tiempo real
- Guardar JWT en localStorage
- Manejo de errores de API
- Redirección después de login
- Mantener estilo visual actual (dorado + glassmorphism)
```

#### Fase 2: Pricing y Suscripciones (Prioridad ALTA)
```
Implementar página de pricing con:
- 3 cards de planes (Básico $500, Profesional $1k, Empresarial $1.5k)
- Toggle "Requiero factura" que agrega 16% IVA
- Modal de solicitud con formulario
- Campos: nombre, email, teléfono, empresa
- Checkbox "Requiero factura" → muestra campos RFC y dirección fiscal
- Checkbox "Requiero solución personalizada" → muestra textarea
- Preview de precio total (con/sin IVA)
- Botón enviar → POST /api/leads/request-subscription

Después de enviar:
- Mostrar mensaje de éxito
- Indicar que ventas contactará en 24h
- Mostrar timer de trial si está activo
```

#### Fase 3: Integración de Lecturas
```
Modificar sistema de lecturas actual para:
- Reemplazar localStorage con API
- Botón "Guardar" → POST /api/readings/
- Crear página de historial → GET /api/readings/
- Mostrar contador de lecturas restantes (freemium)
- Bloquear tiradas premium si plan = free
- Mensaje de upgrade cuando alcance límite
```

### API Base URL

**Local**: `http://localhost:5555`  
**Producción**: `https://tu-app.vercel.app`

### Autenticación

**Todos los endpoints protegidos requieren**:
```javascript
headers: {
  'Authorization': `Bearer ${token}`,
  'Content-Type': 'application/json'
}
```

**Token obtener de**:
```javascript
const token = localStorage.getItem('access_token');
```

---

## 🧪 Cómo Probar Durante Desarrollo

### Iniciar Backend Local

```bash
cd /home/admin/Nuevo-Tarot

# Activar venv
source venv/bin/activate

# Iniciar servidor
PORT=5555 python app.py

# En otra terminal, ejecutar tests
python test_system.py
```

### Probar Endpoints Manualmente

```bash
# Registrar usuario
curl -X POST http://localhost:5555/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","username":"test","password":"test123"}'

# Ver planes
curl http://localhost:5555/api/leads/plans
```

---

## 📚 Documentación de Referencia

### Para Entender el Sistema
1. **`AGENTS.md`** - LEER PRIMERO (30 KB)
   - Arquitectura completa
   - Todos los endpoints documentados
   - Convenciones de código
   - Ejemplos de uso

2. **`ESTADO_PROYECTO.md`** - Estado actual
   - Qué está hecho
   - Qué falta
   - Prioridades

3. **`CAPACIDADES_APP.md`** - Inventario completo
   - Todas las funcionalidades
   - Gap analysis
   - Roadmap

### Para Sistema de Leads
4. **`SISTEMA_LEADS_FACTURACION.md`** - Documentación técnica
5. **`IMPLEMENTACION_COMPLETADA.md`** - Detalles de implementación

### Para Astrología
6. **`ALGORITMO_ASTROLOGIA.md`** - Sistema astronómico
7. **`VERIFICACION_ASTROLOGIA.md`** - Pruebas y resultados

---

## 💡 Tips para Remote-Code

### Estructura del Proyecto

```
public/
├── tarot_web.html  ← Frontend actual (modificar)
└── tarot_web.js    ← Lógica actual (modificar/extender)
```

**Sugerencia**: Crear archivos adicionales:
```
public/
├── index.html      ← Nuevo landing/main
├── auth.html       ← Login/registro
├── pricing.html    ← Pricing page
├── admin.html      ← Panel admin
├── api.js          ← Wrapper de API calls
├── auth.js         ← Lógica de autenticación
└── utils.js        ← Utilidades comunes
```

### API Calls Example

```javascript
// api.js
const API_BASE = 'http://localhost:5555/api';

async function register(email, username, password) {
  const response = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, username, password })
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Error en registro');
  }
  
  const data = await response.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  
  return data;
}

async function requestSubscription(planData) {
  const token = localStorage.getItem('access_token');
  
  const response = await fetch(`${API_BASE}/leads/request-subscription`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify(planData)
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || 'Error en solicitud');
  }
  
  return await response.json();
}
```

### Mantener Estilo Visual

**CSS Variables Actuales**:
```css
:root {
  --primary: #FFD700;        /* Dorado */
  --bg-gradient: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  --glass-bg: rgba(255, 255, 255, 0.1);
  --glass-border: rgba(255, 255, 255, 0.18);
  --transition: all 0.3s ease;
}
```

---

## ✅ Checklist para Remote-Code

### Antes de Empezar
- [ ] Clonar repositorio
- [ ] Leer `AGENTS.md` completamente
- [ ] Revisar `ESTADO_PROYECTO.md`
- [ ] Instalar dependencias: `pip install -r requirements.txt`
- [ ] Iniciar servidor: `python app.py`
- [ ] Probar endpoints con `test_system.py`

### Durante Desarrollo
- [ ] Mantener estilo visual consistente
- [ ] Validar formularios en tiempo real
- [ ] Manejar errores de API con mensajes claros
- [ ] Guardar tokens en localStorage
- [ ] Probar cada funcionalidad con backend local
- [ ] Hacer commits frecuentes con mensajes claros

### Antes de PR
- [ ] Probar todas las pantallas
- [ ] Verificar responsive (móvil)
- [ ] Validar integración con API
- [ ] Limpiar console.logs
- [ ] Documentar cambios en comentarios
- [ ] Crear PR con descripción detallada

---

## 📞 Información de Contacto

**Repositorio**: https://github.com/SebastianVernis/Nuevo-Tarot  
**Branch**: master  
**Documentación**: Ver `/AGENTS.md`

---

**🚀 Todo listo para push y delegación de frontend!**
