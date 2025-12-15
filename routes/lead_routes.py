"""
Rutas para generación de leads y solicitud de suscripciones
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.models import User, Lead, Subscription, db
from src.auth import login_required
from src.invoice_service import invoice_service
from config import Config
from datetime import datetime, timedelta

lead_bp = Blueprint('lead', __name__, url_prefix='/api/leads')


@lead_bp.route('/plans', methods=['GET'])
def get_available_plans():
    """
    Obtiene planes de suscripción disponibles
    Endpoint público
    """
    try:
        plans = Config.SUBSCRIPTION_PLANS
        
        # Formatear para respuesta
        formatted_plans = {}
        for plan_key, plan_data in plans.items():
            if plan_key != 'free':  # No mostrar plan gratuito en ventas
                formatted_plans[plan_key] = {
                    'id': plan_key,
                    'name': plan_data['name'],
                    'annual_price': plan_data['annual_price'],
                    'monthly_equivalent': round(plan_data['annual_price'] / 12, 2),
                    'features': plan_data['features'],
                    'recommended': plan_key == 'profesional'  # Destacar plan profesional
                }
        
        return jsonify({
            'plans': formatted_plans,
            'currency': 'USD',
            'billing_period': 'Anual',
            'iva_rate': Config.IVA_RATE,
            'iva_applicable': 'Solo si requiere factura'
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al obtener planes', 'details': str(e)}), 500


@lead_bp.route('/request-subscription', methods=['POST'])
@login_required
def request_subscription():
    """
    Solicita una suscripción premium
    Genera lead, crea periodo de prueba de 24h, y envía notificación a ventas
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        # Verificar si ya tiene suscripción activa
        active_subscription = Subscription.query.filter_by(
            user_id=user.id,
            status='active'
        ).first()
        
        if active_subscription:
            return jsonify({'error': 'Ya tienes una suscripción activa'}), 400
        
        data = request.get_json()
        
        # Validar datos requeridos
        required_fields = ['plan', 'contact_name', 'contact_email']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Campo requerido: {field}'}), 400
        
        plan_key = data['plan']
        
        # Validar plan
        if plan_key not in Config.SUBSCRIPTION_PLANS or plan_key == 'free':
            return jsonify({'error': 'Plan inválido'}), 400
        
        plan_data = Config.SUBSCRIPTION_PLANS[plan_key]
        
        # Calcular precio con IVA si aplica
        requires_invoice = data.get('requires_invoice', False)
        plan_price = plan_data['annual_price']
        
        if requires_invoice:
            # Validar datos de facturación
            if not data.get('rfc'):
                return jsonify({'error': 'RFC requerido para facturación'}), 400
            if not data.get('fiscal_address'):
                return jsonify({'error': 'Dirección fiscal requerida'}), 400
        
        # Crear Lead
        lead = Lead(
            user_id=user.id,
            contact_name=data['contact_name'],
            contact_email=data['contact_email'],
            contact_phone=data.get('contact_phone'),
            company_name=data.get('company_name'),
            requested_plan=plan_key,
            plan_price=plan_price,
            requires_invoice=requires_invoice,
            rfc=data.get('rfc'),
            fiscal_address=data.get('fiscal_address'),
            requires_custom_solution=data.get('requires_custom_solution', False),
            custom_solution_details=data.get('custom_solution_details'),
            status='new'
        )
        
        db.session.add(lead)
        db.session.flush()  # Para obtener lead.id
        
        # Crear Suscripción en estado trial (24 horas)
        trial_end = datetime.utcnow() + timedelta(hours=Config.TRIAL_PERIOD_HOURS)
        
        subscription = Subscription(
            user_id=user.id,
            plan=plan_key,
            status='trial',
            start_date=datetime.utcnow(),
            trial_end_date=trial_end,
            amount=plan_price,
            currency='USD',
            payment_confirmed=False
        )
        
        db.session.add(subscription)
        db.session.flush()  # Para obtener subscription.id
        
        # Generar factura si se requiere
        invoice = None
        if requires_invoice:
            amounts = invoice_service.calculate_amounts(plan_price, apply_iva=True)
            
            invoice = invoice_service.create_invoice(
                user_id=user.id,
                lead_id=lead.id,
                subscription_id=subscription.id,
                client_name=data['contact_name'],
                client_email=data['contact_email'],
                client_rfc=data['rfc'],
                client_address=data['fiscal_address'],
                plan_name=plan_data['name'],
                plan_price=plan_price,
                apply_iva=True
            )
            
            # Enviar factura por email
            invoice_service.send_invoice_email(invoice)
        
        # Actualizar usuario temporalmente a plan solicitado
        user.subscription_plan = plan_key
        user.subscription_start = datetime.utcnow()
        user.subscription_end = trial_end
        
        db.session.commit()
        
        # Notificar a equipo de ventas
        invoice_service.notify_sales_team(lead)
        
        response_data = {
            'message': 'Solicitud de suscripción creada exitosamente',
            'lead_id': lead.id,
            'subscription_id': subscription.id,
            'trial_ends_at': trial_end.isoformat(),
            'trial_hours_remaining': Config.TRIAL_PERIOD_HOURS,
            'plan': {
                'name': plan_data['name'],
                'price': plan_price,
                'features': plan_data['features']
            },
            'next_steps': [
                'Nuestro equipo de ventas se pondrá en contacto contigo en las próximas 24 horas',
                'Tienes acceso completo al plan durante el periodo de prueba de 24 horas',
                'Una vez confirmado el pago, tu suscripción se activará permanentemente'
            ]
        }
        
        if invoice:
            response_data['invoice'] = {
                'invoice_number': invoice.invoice_number,
                'total': invoice.total,
                'currency': invoice.currency,
                'sent_to_email': invoice.client_email
            }
        
        return jsonify(response_data), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Error al procesar solicitud', 'details': str(e)}), 500


@lead_bp.route('/my-leads', methods=['GET'])
@login_required
def get_my_leads():
    """Obtiene los leads del usuario actual"""
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        leads = Lead.query.filter_by(user_id=user_id).order_by(Lead.created_at.desc()).all()
        
        return jsonify({
            'leads': [lead.to_dict() for lead in leads],
            'total': len(leads)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al obtener leads', 'details': str(e)}), 500


@lead_bp.route('/subscription-status', methods=['GET'])
@login_required
def get_subscription_status():
    """
    Obtiene estado de la suscripción actual del usuario
    Incluye información de periodo de prueba y tiempo restante
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        # Obtener suscripción activa o en trial
        subscription = Subscription.query.filter_by(
            user_id=user.id
        ).filter(
            Subscription.status.in_(['trial', 'active', 'pending'])
        ).order_by(Subscription.created_at.desc()).first()
        
        if not subscription:
            return jsonify({
                'has_subscription': False,
                'current_plan': 'free',
                'status': 'free'
            }), 200
        
        # Calcular tiempo restante de trial
        trial_time_remaining = None
        if subscription.status == 'trial' and subscription.trial_end_date:
            now = datetime.utcnow()
            if subscription.trial_end_date > now:
                delta = subscription.trial_end_date - now
                trial_time_remaining = {
                    'hours': int(delta.total_seconds() / 3600),
                    'minutes': int((delta.total_seconds() % 3600) / 60),
                    'expires_at': subscription.trial_end_date.isoformat()
                }
        
        response_data = {
            'has_subscription': True,
            'subscription_id': subscription.id,
            'current_plan': subscription.plan,
            'status': subscription.status,
            'payment_confirmed': subscription.payment_confirmed,
            'start_date': subscription.start_date.isoformat(),
            'end_date': subscription.end_date.isoformat() if subscription.end_date else None,
            'amount': subscription.amount,
            'currency': subscription.currency
        }
        
        if trial_time_remaining:
            response_data['trial'] = trial_time_remaining
            response_data['message'] = f'Tu periodo de prueba expira en {trial_time_remaining["hours"]} horas y {trial_time_remaining["minutes"]} minutos'
        
        if subscription.status == 'pending':
            response_data['message'] = 'Tu suscripción está pendiente de confirmación de pago'
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al obtener estado', 'details': str(e)}), 500
