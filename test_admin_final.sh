#!/bin/bash
# Prueba endpoints de administración con login

BASE_URL="http://localhost:5555"

echo "🔐 Pruebas de Endpoints de Administración"
echo "=========================================="
echo ""

# Login como admin
echo "1. Login como admin..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"admin123"}')

STATUS=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | head -n-1)

if [ "$STATUS" = "200" ]; then
    echo "✓ Admin logged in"
    ADMIN_TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
else
    echo "Admin no existe, registrando..."
    RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/auth/register" \
      -H "Content-Type: application/json" \
      -d '{"email":"admin@test.com","username":"admin","password":"admin123"}')
    STATUS=$(echo "$RESPONSE" | tail -n1)
    BODY=$(echo "$RESPONSE" | head -n-1)
    ADMIN_TOKEN=$(echo "$BODY" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
    echo "✓ Admin registrado"
fi
echo ""

# Listar leads
echo "2. Listando leads..."
RESPONSE=$(curl -s "$BASE_URL/api/admin/leads" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

echo "$RESPONSE" | python3 -m json.tool 2>/dev/null | head -40 || echo "$RESPONSE"
echo ""

# Estadísticas
echo "3. Estadísticas de ventas..."
RESPONSE=$(curl -s "$BASE_URL/api/admin/stats" \
  -H "Authorization: Bearer $ADMIN_TOKEN")

echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"
echo ""

# Confirmar primer pago
echo "4. Confirmando pago de Subscription ID 1..."
RESPONSE=$(curl -s -X POST "$BASE_URL/api/admin/subscriptions/1/confirm-payment" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"payment_method":"transferencia","notes":"Pago confirmado - prueba"}')

echo "$RESPONSE" | python3 -m json.tool 2>/dev/null | grep -A2 "subscription" || echo "$RESPONSE"
echo ""

echo "✅ Pruebas completadas"
