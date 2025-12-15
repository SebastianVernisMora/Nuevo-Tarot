# 🎯 Sistema de Leads y Facturación - Tarot Místico

**Sistema de Ventas con Generación de Leads, Facturación Automática y Periodo de Prueba**

Última Actualización: 15 de Diciembre, 2025

---

## 📋 Resumen del Sistema

Este sistema reemplaza el mockup de pago con un flujo completo de ventas que incluye:

1. **Generación de Leads**: Captura de información de contacto y requerimientos
2. **Facturación Automática**: Generación y envío de facturas con IVA opcional
3. **Periodo de Prueba**: 24 horas de acceso completo
4. **Confirmación Manual**: Backend para confirmar pagos
5. **Activación Automática**: Sistema expira trials no pagados

---

## 💰 Planes de Suscripción

### Precios Anuales (USD)

| Plan | Precio Anual | IVA (16%) | Total con Factura |
|------|--------------|-----------|-------------------|
| **Básico** | $500 | +$80 | $580 |
| **Profesional** | $1,000 | +$160 | $1,160 |
| **Empresarial** | $1,500 | +$240 | $1,740 |

**Notas**:
- IVA solo se aplica si el cliente requiere factura
- Sin factura, el cliente paga solo el precio base
- Precios en dólares estadounidenses (USD)

### Características por Plan

#### Plan Básico ($500/año)
- Lecturas ilimitadas
- Todas las tiradas disponibles
- Historial completo
- Interpretaciones con IA (Gemini)
- Soporte por email

#### Plan Profesional ($1,000/año)
- **Todo lo del Plan Básico +**
- Cartas natales astrológicas
- Análisis de aspectos planetarios
- Exportar lecturas en PDF
- Soporte prioritario
- Acceso a API

#### Plan Empresarial ($1,500/año)
- **Todo lo del Plan Profesional +**
- Soluciones personalizadas
- Múltiples usuarios
- Opción white label
- Integración personalizada
- Gestor de cuenta dedicado
- SLA garantizado

---

## 🔄 Flujo del Sistema

### 1. Solicitud de Suscripción

**Usuario hace solicitud** → `POST /api/leads/request-subscription`

```json
{
  "plan": "profesional",
  "contact_name": "Juan Pérez",
  "contact_email": "juan@empresa.com",
  "contact_phone": "+52 55 1234 5678",
  "company_name": "Empresa XYZ S.A. de C.V.",
  "requires_invoice": true,
  "rfc": "ABC123456XXX",
  "fiscal_address": "Calle Ejemplo 123, Col. Centro, CDMX, 06000",
  "requires_custom_solution": true,
  "custom_solution_details": "Necesitamos integración con nuestro CRM existente"
}
```

**Sistema automáticamente**:
1. ✅ Crea registro de Lead en base de datos
2. ✅ Genera Suscripción en estado `trial`
3. ✅ Activa periodo de prueba de 24 horas
4. ✅ Si requiere factura: genera Invoice con IVA
5. ✅ Envía factura al email del cliente (Resend)
6. ✅ Notifica al equipo de ventas (email a ADMIN_EMAIL)
7. ✅ Otorga acceso inmediato al plan solicitado

### 2. Periodo de Prueba (24 horas)

**Durante las 24 horas**:
- ✅ Usuario tiene acceso completo al plan solicitado
- ✅ Puede usar todas las características del plan
- ✅ Sistema muestra tiempo restante del trial
- ⚠️ Suscripción en estado `trial`, no `active`

**Usuario puede consultar estado** → `GET /api/leads/subscription-status`

```json
{
  "has_subscription": true,
  "subscription_id": 123,
  "current_plan": "profesional",
  "status": "trial",
  "payment_confirmed": false,
  "trial": {
    "hours_remaining": 18,
    "minutes_remaining": 45,
    "expires_at": "2025-12-16T05:30:00Z"
  },
  "message": "Tu periodo de prueba expira en 18 horas y 45 minutos"
}
```

### 3. Equipo de Ventas Contacta al Cliente

**Email automático a ADMIN_EMAIL** con:
- 📧 Información completa del lead
- 💰 Plan solicitado y precio
- 📄 Si requiere factura
- 🔧 Si requiere solución personalizada
- ✅ Acciones siguientes

**Vendedor**:
1. Contacta al cliente en 24 horas
2. Confirma detalles
3. Procesa el pago
4. Confirma en el sistema

### 4. Confirmación de Pago (Backend)

**Admin confirma pago** → `POST /api/admin/subscriptions/{id}/confirm-payment`

```json
{
  "payment_method": "transferencia",
  "notes": "Pago recibido vía transferencia bancaria, referencia: 12345"
}
```

**Sistema automáticamente**:
1. ✅ Marca `payment_confirmed = true`
2. ✅ Cambia estado de `trial` a `active`
3. ✅ Extiende suscripción por 1 año completo
4. ✅ Actualiza lead a `closed_won`
5. ✅ Marca factura como `paid`
6. ✅ Registra quién confirmó y cuándo

### 5. Expiración de Trial (Si no se confirma pago)

**Después de 24 horas sin confirmación**:

**Admin ejecuta** → `POST /api/admin/check-trials`

**Sistema automáticamente**:
1. ✅ Marca suscripción como `expired`
2. ✅ Revierte usuario a plan `free`
3. ✅ Actualiza lead a `closed_lost`
4. ✅ Usuario pierde acceso a características premium

**Automatización**: Este endpoint puede llamarse vía cron job cada hora.

---

## 🛣️ Endpoints Nuevos

### Endpoints Públicos/Usuario

#### GET /api/leads/plans
**Descripción**: Obtiene planes de suscripción disponibles  
**Autenticación**: No requerida  
**Respuesta**:
```json
{
  "plans": {
    "basico": {
      "id": "basico",
      "name": "Plan Básico",
      "annual_price": 500,
      "monthly_equivalent": 41.67,
      "features": ["..."],
      "recommended": false
    },
    "profesional": { "..." },
    "empresarial": { "..." }
  },
  "currency": "USD",
  "billing_period": "Anual",
  "iva_rate": 0.16,
  "iva_applicable": "Solo si requiere factura"
}
```

#### POST /api/leads/request-subscription
**Descripción**: Solicita una suscripción premium  
**Autenticación**: JWT requerido  
**Body**:
```json
{
  "plan": "profesional",
  "contact_name": "Nombre Completo",
  "contact_email": "email@empresa.com",
  "contact_phone": "+52 55 1234 5678",
  "company_name": "Empresa S.A. de C.V.",
  "requires_invoice": true,
  "rfc": "ABC123456XXX",
  "fiscal_address": "Dirección completa",
  "requires_custom_solution": false,
  "custom_solution_details": "Detalles opcionales"
}
```

**Respuesta**:
```json
{
  "message": "Solicitud de suscripción creada exitosamente",
  "lead_id": 123,
  "subscription_id": 456,
  "trial_ends_at": "2025-12-16T05:30:00Z",
  "trial_hours_remaining": 24,
  "plan": {
    "name": "Plan Profesional",
    "price": 1000,
    "features": ["..."]
  },
  "invoice": {
    "invoice_number": "FAC-20251215-0001",
    "total": 1160,
    "currency": "USD",
    "sent_to_email": "email@empresa.com"
  },
  "next_steps": [
    "Nuestro equipo de ventas se pondrá en contacto contigo en las próximas 24 horas",
    "Tienes acceso completo al plan durante el periodo de prueba de 24 horas",
    "Una vez confirmado el pago, tu suscripción se activará permanentemente"
  ]
}
```

#### GET /api/leads/my-leads
**Descripción**: Obtiene leads del usuario actual  
**Autenticación**: JWT requerido

#### GET /api/leads/subscription-status
**Descripción**: Estado actual de suscripción con info de trial  
**Autenticación**: JWT requerido

---

### Endpoints de Administración

#### GET /api/admin/leads
**Descripción**: Lista todos los leads con filtros  
**Autenticación**: JWT requerido (solo admin)  
**Query Params**: `status`, `plan`, `page`, `per_page`

#### GET /api/admin/leads/{id}
**Descripción**: Detalle completo de un lead  
**Autenticación**: JWT requerido (solo admin)

#### POST /api/admin/subscriptions/{id}/confirm-payment
**Descripción**: Confirma pago y activa suscripción  
**Autenticación**: JWT requerido (solo admin)  
**Body**:
```json
{
  "payment_method": "transferencia|tarjeta|efectivo",
  "notes": "Notas del pago"
}
```

#### POST /api/admin/subscriptions/{id}/reject
**Descripción**: Rechaza una solicitud de suscripción  
**Autenticación**: JWT requerido (solo admin)  
**Body**:
```json
{
  "reason": "Razón del rechazo"
}
```

#### PUT /api/admin/leads/{id}/update-status
**Descripción**: Actualiza estado de lead y agrega notas  
**Autenticación**: JWT requerido (solo admin)  
**Body**:
```json
{
  "status": "contacted|negotiating|closed_won|closed_lost",
  "assigned_to": "vendedor@empresa.com",
  "sales_notes": "Notas del vendedor"
}
```

#### POST /api/admin/check-trials
**Descripción**: Verifica y expira trials de 24 horas  
**Autenticación**: JWT requerido (solo admin)  
**Uso**: Puede llamarse manualmente o vía cron job

#### GET /api/admin/stats
**Descripción**: Estadísticas de ventas y leads  
**Autenticación**: JWT requerido (solo admin)

---

## 🔐 Control de Acceso de Administrador

### Verificación de Admin

Por ahora, un usuario es administrador si:
```python
user.email == Config.ADMIN_EMAIL
```

**Configurar en .env**:
```bash
ADMIN_EMAIL=tu-email@outlook.com
```

### Mejora Futura

Agregar campo `is_admin` al modelo User:
```python
# En src/models.py
is_admin = db.Column(db.Boolean, default=False)
```

---

## 📧 Sistema de Emails (Resend)

### Configuración

**Variables de entorno requeridas**:
```bash
RESEND_API_KEY=re_xxxxxxxxxxxx
ADMIN_EMAIL=tu-email@outlook.com
SALES_EMAIL=ventas@tarotmistico.com
INVOICE_FROM_EMAIL=facturas@tarotmistico.com
```

**Obtener API Key**:
1. Crear cuenta en https://resend.com
2. Verificar dominio (o usar sandbox para desarrollo)
3. Generar API key en dashboard
4. Agregar a variables de entorno

### Emails Enviados Automáticamente

#### 1. Factura al Cliente
**Trigger**: Cliente solicita suscripción con `requires_invoice: true`  
**Para**: Email del cliente  
**CC**: ADMIN_EMAIL  
**Contenido**: HTML profesional con:
- Número de factura único (FAC-YYYYMMDD-XXXX)
- Información del cliente (nombre, RFC, dirección)
- Detalle del servicio
- Subtotal, IVA (16%), Total
- Instrucciones de pago

#### 2. Notificación a Ventas
**Trigger**: Cada nueva solicitud de suscripción  
**Para**: ADMIN_EMAIL  
**Contenido**:
- Información completa del lead
- Plan solicitado y precio
- Si requiere factura
- Si requiere solución personalizada
- Acciones siguientes

---

## 🗄️ Modelos de Base de Datos

### Lead
```python
class Lead(db.Model):
    id, user_id
    # Contacto
    contact_name, contact_email, contact_phone, company_name
    # Plan
    requested_plan, plan_price
    # Facturación
    requires_invoice, rfc, fiscal_address
    # Personalización
    requires_custom_solution, custom_solution_details
    # Estado
    status: 'new' | 'contacted' | 'negotiating' | 'closed_won' | 'closed_lost'
    assigned_to, sales_notes
    # Timestamps
    created_at, updated_at, contacted_at
```

### Invoice
```python
class Invoice(db.Model):
    id, user_id, lead_id, subscription_id
    # Número único
    invoice_number: 'FAC-YYYYMMDD-XXXX'
    # Cliente
    client_name, client_email, client_rfc, client_address
    # Concepto
    concept, plan_name
    # Montos
    subtotal, iva_rate, iva_amount, total, currency
    # Estado
    status: 'generated' | 'sent' | 'paid' | 'cancelled'
    sent_at, paid_at
    # Metadata
    created_at
```

### Subscription (Actualizado)
```python
class Subscription(db.Model):
    id, user_id
    # Plan
    plan: 'basico' | 'profesional' | 'empresarial'
    status: 'pending' | 'trial' | 'active' | 'cancelled' | 'expired'
    # Fechas
    start_date, end_date
    trial_end_date  # Nueva: para trials de 24h
    # Pago
    payment_method, amount, currency
    payment_confirmed: bool  # Nueva
    payment_confirmed_at, payment_confirmed_by  # Nuevas
    # Metadata
    created_at
```

---

## 📊 Estados del Sistema

### Estados de Lead

| Estado | Descripción |
|--------|-------------|
| `new` | Lead recién creado, pendiente de contacto |
| `contacted` | Equipo de ventas ya contactó al cliente |
| `negotiating` | En proceso de negociación |
| `closed_won` | Pago confirmado, suscripción activada |
| `closed_lost` | No se concretó la venta o trial expirado |

### Estados de Subscription

| Estado | Descripción |
|--------|-------------|
| `pending` | Solicitud creada, esperando inicio de trial |
| `trial` | En periodo de prueba de 24 horas |
| `active` | Pago confirmado, suscripción activa |
| `cancelled` | Suscripción cancelada por usuario o admin |
| `expired` | Trial expiró sin confirmación de pago |

### Estados de Invoice

| Estado | Descripción |
|--------|-------------|
| `generated` | Factura generada, no enviada |
| `sent` | Factura enviada por email |
| `paid` | Pago confirmado y aplicado |
| `cancelled` | Factura cancelada |

---

## 🔄 Flujo Detallado Paso a Paso

### Paso 1: Usuario Solicita Suscripción

```bash
POST /api/leads/request-subscription
Authorization: Bearer {JWT_TOKEN}
Content-Type: application/json

{
  "plan": "profesional",
  "contact_name": "María González",
  "contact_email": "maria@empresa.com",
  "requires_invoice": true,
  "rfc": "MGO850615XXX",
  "fiscal_address": "Av. Reforma 123, CDMX"
}
```

**Sistema crea**:
- Lead ID: 45
- Subscription ID: 89 (status: `trial`)
- Invoice: FAC-20251215-0001 (si requires_invoice)

**Usuario recibe**:
- Acceso inmediato al plan profesional
- Trial válido por 24 horas
- Factura en su email (si la solicitó)

**Admin recibe**:
- Email con información del lead
- Link para confirmar pago en sistema

### Paso 2: Periodo de Prueba (0-24 horas)

**Usuario**:
- Usa el sistema con características premium
- Ve contador de tiempo restante
- Espera contacto de ventas

**Equipo de Ventas**:
- Revisa leads: `GET /api/admin/leads`
- Contacta al cliente
- Actualiza estado: `PUT /api/admin/leads/45/update-status`
  ```json
  {
    "status": "contacted",
    "sales_notes": "Cliente contactado por teléfono, interesado en demo"
  }
  ```

### Paso 3a: Pago Confirmado (Camino Feliz)

**Cliente realiza pago** (transferencia, tarjeta, etc.)

**Admin confirma en sistema**:
```bash
POST /api/admin/subscriptions/89/confirm-payment

{
  "payment_method": "transferencia",
  "notes": "Transferencia recibida, ref: 987654"
}
```

**Sistema automáticamente**:
- ✅ `subscription.status = 'active'`
- ✅ `subscription.payment_confirmed = true`
- ✅ `subscription.end_date = now + 365 días`
- ✅ `lead.status = 'closed_won'`
- ✅ `invoice.status = 'paid'` (si existe)
- ✅ Usuario mantiene acceso por 1 año completo

### Paso 3b: Trial Expira (No se confirmó pago)

**Después de 24 horas**:

**Admin ejecuta** (o cron job):
```bash
POST /api/admin/check-trials
```

**Sistema automáticamente**:
- ✅ Detecta trial expirado
- ✅ `subscription.status = 'expired'`
- ✅ `user.subscription_plan = 'free'`
- ✅ `lead.status = 'closed_lost'`
- ✅ Usuario pierde acceso premium

---

## 🤖 Automatización con Cron Job

### Configuración de Tarea Programada

**Opción 1: Cron Job en Servidor**
```bash
# Agregar a crontab
0 * * * * curl -X POST https://tu-app.vercel.app/api/admin/check-trials \
  -H "Authorization: Bearer {ADMIN_JWT_TOKEN}"
```

**Opción 2: Vercel Cron (vercel.json)**
```json
{
  "crons": [{
    "path": "/api/admin/check-trials",
    "schedule": "0 * * * *"
  }]
}
```

**Opción 3: GitHub Actions**
```yaml
name: Check Trials
on:
  schedule:
    - cron: '0 * * * *'  # Cada hora
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - name: Check expired trials
        run: |
          curl -X POST ${{ secrets.API_URL }}/api/admin/check-trials \
            -H "Authorization: Bearer ${{ secrets.ADMIN_TOKEN }}"
```

---

## 📝 Casos de Uso

### Caso 1: Cliente Empresarial con Solución Personalizada

**Solicitud**:
```json
{
  "plan": "empresarial",
  "contact_name": "Roberto Sánchez",
  "contact_email": "roberto@corp.com",
  "contact_phone": "+52 55 9876 5432",
  "company_name": "Corporación Grande S.A.",
  "requires_invoice": true,
  "rfc": "CGR900101XXX",
  "fiscal_address": "Torre Ejecutiva, Piso 25, Santa Fe, CDMX",
  "requires_custom_solution": true,
  "custom_solution_details": "Necesitamos:\n- White label completo\n- Integración con Salesforce\n- 50 usuarios concurrentes\n- API dedicada"
}
```

**Flujo**:
1. Sistema crea lead y activa trial de 24h
2. Email a admin destaca "⚠️ Requiere Solución Personalizada"
3. Equipo de ventas contacta en <24h
4. Negociación de términos personalizados
5. Precio ajustado si es necesario
6. Admin confirma pago con notas detalladas
7. Suscripción activada por 1 año

### Caso 2: Profesional Independiente sin Factura

**Solicitud**:
```json
{
  "plan": "basico",
  "contact_name": "Ana López",
  "contact_email": "ana.tarot@gmail.com",
  "requires_invoice": false
}
```

**Flujo**:
1. Sistema crea lead (no genera factura)
2. Email a ventas con info básica
3. Ana tiene 24h de acceso completo
4. Ventas contacta, confirma pago de $500 USD
5. Admin confirma en sistema
6. Ana tiene acceso por 1 año

### Caso 3: Trial Expira Sin Pago

**Escenario**:
- Cliente solicita plan profesional
- Recibe acceso por 24h
- No completa el pago
- No responde a ventas

**Resultado** (después de 24h):
1. Cron job ejecuta `check-trials`
2. Sistema detecta trial expirado
3. Usuario revertido a plan gratuito automáticamente
4. Lead marcado como `closed_lost`
5. Cliente puede volver a solicitar en el futuro

---

## 🧪 Pruebas del Sistema

### Probar Flujo Completo Localmente

```bash
# 1. Iniciar servidor
python app.py

# 2. Registrar usuario
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# 3. Guardar token del response
TOKEN="eyJ..."

# 4. Ver planes disponibles
curl http://localhost:5000/api/leads/plans

# 5. Solicitar suscripción
curl -X POST http://localhost:5000/api/leads/request-subscription \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "plan": "profesional",
    "contact_name": "Test User",
    "contact_email": "test@example.com",
    "requires_invoice": true,
    "rfc": "TEST123456XXX",
    "fiscal_address": "Test Address 123"
  }'

# 6. Verificar estado
curl http://localhost:5000/api/leads/subscription-status \
  -H "Authorization: Bearer $TOKEN"

# 7. (Como admin) Confirmar pago
curl -X POST http://localhost:5000/api/admin/subscriptions/1/confirm-payment \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "payment_method": "transferencia",
    "notes": "Pago confirmado - prueba"
  }'
```

---

## 📋 Checklist de Implementación

### Backend ✅
- [x] Modelo Lead creado
- [x] Modelo Invoice creado
- [x] Modelo Subscription actualizado
- [x] Servicio de facturación (InvoiceService)
- [x] Gestor de trials (TrialManager)
- [x] Rutas de leads (/api/leads)
- [x] Rutas de admin (/api/admin)
- [x] Integración con Resend
- [x] Configuración de precios
- [x] Variables de entorno

### Frontend ⚠️ (Pendiente)
- [ ] Pantalla de selección de planes
- [ ] Formulario de solicitud de suscripción
- [ ] Campo de solución personalizada
- [ ] Checkbox de requerimiento de factura
- [ ] Formulario de datos fiscales (RFC, dirección)
- [ ] Indicador de tiempo restante de trial
- [ ] Panel de admin para confirmar pagos

### Configuración ⚠️
- [ ] Obtener API key de Resend
- [ ] Configurar dominio en Resend
- [ ] Establecer ADMIN_EMAIL
- [ ] Probar envío de emails
- [ ] Configurar cron job para check-trials

---

## 🚀 Despliegue a Producción

### Variables de Entorno en Vercel

```bash
vercel env add RESEND_API_KEY
vercel env add ADMIN_EMAIL
vercel env add SALES_EMAIL
vercel env add INVOICE_FROM_EMAIL
```

### Configurar Cron Job

**Opción 1: Vercel Cron**  
Agregar a `vercel.json`:
```json
{
  "crons": [{
    "path": "/api/admin/check-trials",
    "schedule": "0 * * * *"
  }]
}
```

**Opción 2: Servicio Externo**  
Usar cron-job.org o similar para hacer request cada hora.

---

## 💡 Próximos Pasos

1. **Implementar Frontend**:
   - Pantalla de planes con pricing
   - Formulario de solicitud
   - Dashboard de admin

2. **Mejorar Facturación**:
   - Generar PDF de factura
   - Almacenar PDFs en storage (S3, Vercel Blob)
   - Enviar PDF adjunto en email

3. **Automatización**:
   - Configurar cron job para check-trials
   - Email de recordatorio antes de expirar trial
   - Email de bienvenida al activar suscripción

4. **Reporting**:
   - Dashboard de estadísticas de ventas
   - Reporte de ingresos
   - Funnel de conversión

5. **Integraciones**:
   - CRM (HubSpot, Salesforce)
   - Contabilidad (QuickBooks, SAT)
   - Notificaciones (Slack, Telegram)

---

## 📞 Soporte

Para configuración y pruebas:
- Ver `AGENTS.md` para arquitectura general
- Revisar logs: `vercel logs --follow`
- Probar localmente primero: `python app.py`

---

**Sistema de Leads y Facturación implementado completamente en el backend. ✨**

*Listo para integración con frontend y despliegue a producción.*
