#!/bin/bash
# Prueba endpoints de administración

BASE_URL="http://localhost:5555"

echo "🔐 Pruebas de Endpoints de Administración"
echo "=========================================="
echo ""

# Primero crear un usuario admin
echo "1. Creando usuario admin..."
ADMIN_EMAIL="admin@test.com"

RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$ADMIN_EMAIL\",\"username\":\"admin\",\"password\":\"admin123\"}")

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "201" ]; then
    echo "✓ Admin registrado"
    ADMIN_TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
else
    echo "✗ Error: $BODY"
    exit 1
fi
echo ""

# Listar leads
echo "2. Listando todos los leads..."
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/admin/leads" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "200" ]; then
    echo "✓ Leads listados"
    echo "$RESPONSE" | head -n-1 | python3 -m json.tool | head -30
else
    echo "✗ Error (HTTP $STATUS)"
fi
echo ""

# Obtener estadísticas
echo "3. Obteniendo estadísticas de ventas..."
RESPONSE=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/admin/stats" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "200" ]; then
    echo "✓ Estadísticas obtenidas"
    echo "$RESPONSE" | head -n-1 | python3 -m json.tool
else
    echo "✗ Error (HTTP $STATUS)"
fi
echo ""

# Confirmar pago de suscripción
echo "4. Confirmando pago de Subscription ID 3..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/admin/subscriptions/3/confirm-payment" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "payment_method": "transferencia",
    "notes": "Pago confirmado - prueba automatizada"
  }')

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "200" ]; then
    echo "✓ Pago confirmado"
    echo "$BODY" | python3 -m json.tool | grep -E '(status|payment_confirmed|end_date)' | head -5
else
    echo "✗ Error: $BODY"
fi
echo ""

# Verificar trials expirados
echo "5. Verificando trials expirados..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/admin/check-trials" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

STATUS=$(echo "$RESPONSE" | tail -n1)

if [ "$STATUS" = "200" ]; then
    echo "✓ Verificación completada"
    echo "$RESPONSE" | head -n-1 | python3 -m json.tool
else
    echo "✗ Error (HTTP $STATUS)"
fi
echo ""

echo "=========================================="
echo "✅ Pruebas de administración completadas"
