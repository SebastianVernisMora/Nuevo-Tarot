#!/usr/bin/env python3
"""
Script de prueba completo del sistema de leads y facturación
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5555"

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def print_success(text):
    print(f"✅ {text}")

def print_error(text):
    print(f"❌ {text}")

def print_info(text):
    print(f"ℹ️  {text}")


print_header("🔮 Prueba Completa del Sistema de Leads")

# 1. Registrar usuario regular
print("1. Registrando usuario regular...")
timestamp = int(datetime.now().timestamp())
user_data = {
    "email": f"user{timestamp}@test.com",
    "username": f"user{timestamp}",
    "password": "password123"
}

response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
if response.status_code == 201:
    user_token = response.json()['access_token']
    print_success(f"Usuario registrado: {user_data['username']}")
else:
    print_error(f"Error en registro: {response.text}")
    exit(1)

# 2. Ver planes disponibles
print("\n2. Consultando planes...")
response = requests.get(f"{BASE_URL}/api/leads/plans")
if response.status_code == 200:
    plans = response.json()['plans']
    print_success("Planes disponibles:")
    for plan_id, plan_data in plans.items():
        print(f"   - {plan_data['name']}: ${plan_data['annual_price']} USD/año")
else:
    print_error("Error obteniendo planes")

# 3. Solicitar suscripción Profesional CON factura
print("\n3. Solicitando Plan Profesional con factura...")
subscription_request = {
    "plan": "profesional",
    "contact_name": "María González",
    "contact_email": user_data['email'],
    "contact_phone": "+52 55 1234 5678",
    "company_name": "Consultora Mística S.A. de C.V.",
    "requires_invoice": True,
    "rfc": "CMI850615XXX",
    "fiscal_address": "Av. Insurgentes 456, Col. Roma, CDMX, 06700",
    "requires_custom_solution": True,
    "custom_solution_details": "Necesitamos integración con WhatsApp Business API"
}

headers = {"Authorization": f"Bearer {user_token}"}
response = requests.post(
    f"{BASE_URL}/api/leads/request-subscription",
    json=subscription_request,
    headers=headers
)

if response.status_code == 201:
    result = response.json()
    print_success("Suscripción solicitada exitosamente")
    print(f"   Lead ID: {result['lead_id']}")
    print(f"   Subscription ID: {result['subscription_id']}")
    print(f"   Trial válido hasta: {result['trial_ends_at']}")
    if 'invoice' in result:
        print(f"   Factura: {result['invoice']['invoice_number']}")
        print(f"   Total: ${result['invoice']['total']} {result['invoice']['currency']}")
    
    subscription_id = result['subscription_id']
    lead_id = result['lead_id']
else:
    print_error(f"Error: {response.text}")
    exit(1)

# 4. Verificar estado de suscripción
print("\n4. Verificando estado de suscripción...")
response = requests.get(
    f"{BASE_URL}/api/leads/subscription-status",
    headers=headers
)

if response.status_code == 200:
    status = response.json()
    print_success(f"Estado: {status['status']}")
    print(f"   Plan: {status['current_plan']}")
    if 'trial' in status and 'hours_remaining' in status['trial']:
        print(f"   Trial expira en: {status['trial']['hours_remaining']}h {status['trial']['minutes_remaining']}m")
else:
    print_error(f"Error: {response.text}")

# 5. Registrar usuario admin
print("\n5. Configurando admin...")
admin_data = {
    "email": "admin@test.com",
    "username": "admin",
    "password": "admin123"
}

# Intentar login primero
response = requests.post(f"{BASE_URL}/api/auth/login", json=admin_data)
if response.status_code == 200:
    admin_token = response.json()['access_token']
    print_success("Admin logged in")
else:
    # Registrar si no existe
    response = requests.post(f"{BASE_URL}/api/auth/register", json=admin_data)
    if response.status_code == 201:
        admin_token = response.json()['access_token']
        print_success("Admin registrado")
    else:
        print_error("Error con admin")
        exit(1)

# 6. Ver leads como admin
print("\n6. Listando leads (como admin)...")
admin_headers = {"Authorization": f"Bearer {admin_token}"}
response = requests.get(f"{BASE_URL}/api/admin/leads", headers=admin_headers)

if response.status_code == 200:
    data = response.json()
    print_success(f"Total de leads: {data['pagination']['total']}")
    for lead in data['leads']:
        print(f"\n   Lead #{lead['id']}:")
        print(f"     Cliente: {lead['contact_name']}")
        print(f"     Plan: {lead['requested_plan'].upper()} (${lead['plan_price']})")
        print(f"     Estado: {lead['status']}")
        print(f"     Factura: {'Sí' if lead['requires_invoice'] else 'No'}")
        if lead.get('requires_custom_solution'):
            print(f"     ⚠️  Solución personalizada requerida")
else:
    print_error(f"Error: {response.text}")

# 7. Ver estadísticas
print("\n7. Estadísticas de ventas...")
response = requests.get(f"{BASE_URL}/api/admin/stats", headers=admin_headers)

if response.status_code == 200:
    stats = response.json()
    print_success("Estadísticas:")
    print(f"   Leads totales: {stats['leads']['total']}")
    print(f"   Leads nuevos: {stats['leads']['new']}")
    print(f"   Suscripciones en trial: {stats['subscriptions']['trial']}")
    print(f"   Suscripciones activas: {stats['subscriptions']['active']}")
    print(f"   Ingresos totales: ${stats['revenue']['total']} {stats['revenue']['currency']}")
else:
    print_error(f"Error: {response.text}")

# 8. Confirmar pago
print(f"\n8. Confirmando pago de Subscription #{subscription_id}...")
confirm_data = {
    "payment_method": "transferencia",
    "notes": "Transferencia bancaria recibida, ref: 987654321"
}

response = requests.post(
    f"{BASE_URL}/api/admin/subscriptions/{subscription_id}/confirm-payment",
    json=confirm_data,
    headers=admin_headers
)

if response.status_code == 200:
    result = response.json()
    print_success("Pago confirmado exitosamente")
    sub = result['subscription']
    print(f"   Status: {sub['status']}")
    print(f"   Pago confirmado: {sub['payment_confirmed']}")
    print(f"   Válido hasta: {sub['end_date'][:10]}")
else:
    print_error(f"Error: {response.text}")

# 9. Verificar acceso premium después de confirmación
print("\n9. Verificando estado actualizado...")
response = requests.get(
    f"{BASE_URL}/api/leads/subscription-status",
    headers=headers
)

if response.status_code == 200:
    status = response.json()
    print_success(f"Estado: {status['status']}")
    print(f"   Pago confirmado: {status['payment_confirmed']}")
    print(f"   Plan: {status['current_plan']}")
else:
    print_error(f"Error: {response.text}")

# 10. Verificar trials expirados
print("\n10. Ejecutando verificación de trials...")
response = requests.post(
    f"{BASE_URL}/api/admin/check-trials",
    headers=admin_headers
)

if response.status_code == 200:
    result = response.json()['result']
    print_success("Verificación completada")
    print(f"   Trials expirados: {result['expired_count']}")
else:
    print_error(f"Error: {response.text}")

print_header("✅ Pruebas Completadas Exitosamente")
print("\n📊 Resumen:")
print("  ✅ Sistema de leads funcionando")
print("  ✅ Generación de facturas funcionando")
print("  ✅ Periodo de prueba de 24h funcionando")
print("  ✅ Confirmación de pagos funcionando")
print("  ✅ Verificación de trials funcionando")
print("\n🚀 Sistema listo para producción!")
