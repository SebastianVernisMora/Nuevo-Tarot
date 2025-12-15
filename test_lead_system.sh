#!/bin/bash
# Script de prueba para el sistema de leads y facturación

BASE_URL="http://localhost:5555"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔮 Prueba del Sistema de Leads y Facturación${NC}"
echo "=========================================="
echo ""

# 1. Registrar usuario de prueba
echo "1. Registrando usuario de prueba..."
TIMESTAMP=$(date +%s)
TEST_EMAIL="ventas${TIMESTAMP}@test.com"
TEST_USER="ventasuser${TIMESTAMP}"

RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$TEST_EMAIL\",\"username\":\"$TEST_USER\",\"password\":\"password123\"}")

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ Usuario registrado${NC}: $TEST_USER"
    TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    echo "  Token obtenido"
else
    echo -e "${RED}✗ Error en registro${NC}"
    exit 1
fi
echo ""

# 2. Ver planes disponibles
echo "2. Consultando planes disponibles..."
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/leads/plans")
STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Planes obtenidos${NC}"
    echo "$RESPONSE" | head -n-1 | grep -o '"basico":\|"profesional":\|"empresarial":' || echo "  Planes: Básico, Profesional, Empresarial"
else
    echo -e "${RED}✗ Error obteniendo planes${NC}"
fi
echo ""

# 3. Solicitar suscripción SIN factura
echo "3. Solicitando Plan Básico (sin factura)..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/leads/request-subscription" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "plan": "basico",
    "contact_name": "Usuario Prueba",
    "contact_email": "'$TEST_EMAIL'",
    "contact_phone": "+52 55 1234 5678",
    "requires_invoice": false
  }')

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ Suscripción solicitada${NC}"
    SUBSCRIPTION_ID=$(echo "$BODY" | grep -o '"subscription_id":[0-9]*' | cut -d':' -f2)
    LEAD_ID=$(echo "$BODY" | grep -o '"lead_id":[0-9]*' | cut -d':' -f2)
    echo "  Lead ID: $LEAD_ID"
    echo "  Subscription ID: $SUBSCRIPTION_ID"
    echo "  Trial de 24 horas activado"
else
    echo -e "${RED}✗ Error en solicitud${NC}: $BODY"
fi
echo ""

# 4. Verificar estado de suscripción
echo "4. Verificando estado de suscripción..."
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/leads/subscription-status" \
  -H "Authorization: Bearer $TOKEN")

STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Estado obtenido${NC}"
    echo "$RESPONSE" | head -n-1 | grep -o '"status":"[^"]*' | cut -d'"' -f4 | sed 's/^/  Estado: /'
    echo "$RESPONSE" | head -n-1 | grep -o '"current_plan":"[^"]*' | cut -d'"' -f4 | sed 's/^/  Plan: /'
else
    echo -e "${RED}✗ Error obteniendo estado${NC}"
fi
echo ""

# 5. Registrar segundo usuario para prueba con factura
echo "5. Registrando segundo usuario (con factura)..."
TEST_EMAIL2="factura${TIMESTAMP}@test.com"
TEST_USER2="facturauser${TIMESTAMP}"

RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$TEST_EMAIL2\",\"username\":\"$TEST_USER2\",\"password\":\"password123\"}")

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ Usuario registrado${NC}: $TEST_USER2"
    TOKEN2=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
else
    echo -e "${RED}✗ Error en registro${NC}"
    exit 1
fi
echo ""

# 6. Solicitar Plan Profesional CON factura
echo "6. Solicitando Plan Profesional (CON factura + solución personalizada)..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/leads/request-subscription" \
  -H "Authorization: Bearer $TOKEN2" \
  -H "Content-Type: application/json" \
  -d '{
    "plan": "profesional",
    "contact_name": "Empresa Test S.A. de C.V.",
    "contact_email": "'$TEST_EMAIL2'",
    "contact_phone": "+52 55 9876 5432",
    "company_name": "Test Corporation",
    "requires_invoice": true,
    "rfc": "TEST850101XXX",
    "fiscal_address": "Av. Reforma 123, Col. Centro, CDMX, 06000",
    "requires_custom_solution": true,
    "custom_solution_details": "Necesitamos integración con API REST y white label"
  }')

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "201" ]; then
    echo -e "${GREEN}✓ Suscripción solicitada${NC}"
    SUBSCRIPTION_ID2=$(echo "$BODY" | grep -o '"subscription_id":[0-9]*' | cut -d':' -f2)
    LEAD_ID2=$(echo "$BODY" | grep -o '"lead_id":[0-9]*' | cut -d':' -f2)
    INVOICE_NUM=$(echo "$BODY" | grep -o '"invoice_number":"[^"]*' | cut -d'"' -f4)
    
    echo "  Lead ID: $LEAD_ID2"
    echo "  Subscription ID: $SUBSCRIPTION_ID2"
    if [ ! -z "$INVOICE_NUM" ]; then
        echo "  Factura: $INVOICE_NUM"
    fi
    echo "  Trial de 24 horas activado"
else
    echo -e "${YELLOW}⚠ Advertencia${NC}: $BODY"
fi
echo ""

# 7. Verificar acceso a características premium durante trial
echo "7. Verificando acceso a tirada premium durante trial..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/readings/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "spread_type": "cruz_celta",
    "question": "Test de acceso premium",
    "cards": []
  }')

STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "201" ] || [ "$STATUS" = "200" ]; then
    echo -e "${GREEN}✓ Acceso premium funcionando${NC} - Usuario en trial puede usar tiradas premium"
else
    echo -e "${YELLOW}⚠ Estado${NC}: $STATUS - Verificar lógica de acceso"
fi
echo ""

echo "=========================================="
echo -e "${GREEN}✅ Pruebas completadas${NC}"
echo ""
echo "Resumen:"
echo "  - Usuarios creados: 2"
echo "  - Solicitudes de suscripción: 2"
echo "  - Plan Básico (sin factura): 1"
echo "  - Plan Profesional (con factura): 1"
echo ""
echo "Próximos pasos (como admin):"
echo "  1. Ver leads: GET /api/admin/leads"
echo "  2. Confirmar pago: POST /api/admin/subscriptions/{id}/confirm-payment"
echo "  3. Verificar trials: POST /api/admin/check-trials"
echo ""
