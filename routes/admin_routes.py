"""
Rutas de administración para confirmar pagos y gestionar suscripciones
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.models import User, Lead, Subscription, Invoice, db
from src.auth import login_required
from src.trial_manager import trial_manager
from datetime import datetime, timedelta
from config import Config

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def is_admin(user_id: int) -> bool:
    """
    Verifica si el usuario es administrador
    Por ahora, verificación simple - mejorar en producción
    """
    user = User.query.get(user_id)
    if not user:
        return False
    
    # Verificar si el email es el admin configurado
    admin_email = Config.ADMIN_EMAIL
    if admin_email and user.email == admin_email:
        return True
    
    # O verificar por campo is_admin en el futuro
    # return user.is_admin
    
    return False


@admin_bp.route('/leads', methods=['GET'])
@login_required
def list_leads():
    """
    Lista todos los leads
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        # Filtros opcionales
        status = request.args.get('status')
        plan = request.args.get('plan')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Query base
        query = Lead.query
        
        if status:
            query = query.filter_by(status=status)
        
        if plan:
            query = query.filter_by(requested_plan=plan)
        
        # Ordenar por más recientes
        query = query.order_by(Lead.created_at.desc())
        
        # Paginar
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        leads = []
        for lead in pagination.items:
            lead_dict = lead.to_dict()
            
            # Agregar información de usuario
            user = User.query.get(lead.user_id)
            if user:
                lead_dict['user'] = {
                    'email': user.email,
                    'username': user.username
                }
            
            # Agregar información de suscripción asociada
            subscription = Subscription.query.filter_by(user_id=lead.user_id).order_by(
                Subscription.created_at.desc()
            ).first()
            
            if subscription:
                lead_dict['subscription'] = {
                    'id': subscription.id,
                    'status': subscription.status,
                    'payment_confirmed': subscription.payment_confirmed
                }
            
            leads.append(lead_dict)
        
        return jsonify({
            'leads': leads,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al listar leads', 'details': str(e)}), 500


@admin_bp.route('/leads/<int:lead_id>', methods=['GET'])
@login_required
def get_lead_detail(lead_id):
    """
    Obtiene detalle completo de un lead
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'error': 'Lead no encontrado'}), 404
        
        lead_dict = lead.to_dict()
        
        # Agregar información completa
        user = User.query.get(lead.user_id)
        if user:
            lead_dict['user'] = user.to_dict(include_email=True)
        
        # Suscripción asociada
        subscription = Subscription.query.filter_by(user_id=lead.user_id).order_by(
            Subscription.created_at.desc()
        ).first()
        
        if subscription:
            lead_dict['subscription'] = {
                'id': subscription.id,
                'plan': subscription.plan,
                'status': subscription.status,
                'payment_confirmed': subscription.payment_confirmed,
                'amount': subscription.amount,
                'trial_end_date': subscription.trial_end_date.isoformat() if subscription.trial_end_date else None
            }
        
        # Factura asociada
        invoice = Invoice.query.filter_by(lead_id=lead.id).first()
        if invoice:
            lead_dict['invoice'] = invoice.to_dict()
        
        return jsonify(lead_dict), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al obtener lead', 'details': str(e)}), 500


@admin_bp.route('/subscriptions/<int:subscription_id>/confirm-payment', methods=['POST'])
@login_required
def confirm_payment(subscription_id):
    """
    Confirma el pago de una suscripción
    Activa la suscripción y extiende la validez
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        subscription = Subscription.query.get(subscription_id)
        
        if not subscription:
            return jsonify({'error': 'Suscripción no encontrada'}), 404
        
        if subscription.payment_confirmed:
            return jsonify({'error': 'El pago ya fue confirmado previamente'}), 400
        
        data = request.get_json()
        payment_method = data.get('payment_method', 'manual')
        notes = data.get('notes', '')
        
        # Obtener admin que confirma
        admin_user = User.query.get(user_id)
        
        # Marcar pago como confirmado
        subscription.payment_confirmed = True
        subscription.payment_confirmed_at = datetime.utcnow()
        subscription.payment_confirmed_by = admin_user.email if admin_user else 'admin'
        subscription.payment_method = payment_method
        subscription.status = 'active'
        
        # Extender suscripción por 1 año desde ahora
        subscription.start_date = datetime.utcnow()
        subscription.end_date = datetime.utcnow() + timedelta(days=365)
        subscription.trial_end_date = None  # Limpiar trial
        
        # Actualizar usuario
        user = User.query.get(subscription.user_id)
        if user:
            user.subscription_plan = subscription.plan
            user.subscription_start = subscription.start_date
            user.subscription_end = subscription.end_date
        
        # Actualizar lead asociado
        lead = Lead.query.filter_by(user_id=subscription.user_id).order_by(
            Lead.created_at.desc()
        ).first()
        
        if lead:
            lead.status = 'closed_won'
            if notes:
                lead.sales_notes = (lead.sales_notes or '') + f"\n[{datetime.utcnow().isoformat()}] {notes}"
        
        # Actualizar factura si existe
        invoice = Invoice.query.filter_by(subscription_id=subscription.id).first()
        if invoice:
            invoice.status = 'paid'
            invoice.paid_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Pago confirmado exitosamente',
            'subscription': {
                'id': subscription.id,
                'user_id': subscription.user_id,
                'plan': subscription.plan,
                'status': subscription.status,
                'payment_confirmed': subscription.payment_confirmed,
                'start_date': subscription.start_date.isoformat(),
                'end_date': subscription.end_date.isoformat(),
                'confirmed_by': subscription.payment_confirmed_by,
                'confirmed_at': subscription.payment_confirmed_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Error al confirmar pago', 'details': str(e)}), 500


@admin_bp.route('/subscriptions/<int:subscription_id>/reject', methods=['POST'])
@login_required
def reject_subscription(subscription_id):
    """
    Rechaza una solicitud de suscripción
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        subscription = Subscription.query.get(subscription_id)
        
        if not subscription:
            return jsonify({'error': 'Suscripción no encontrada'}), 404
        
        data = request.get_json()
        reason = data.get('reason', 'No especificado')
        
        # Marcar como cancelada/rechazada
        subscription.status = 'cancelled'
        
        # Revertir usuario a plan gratuito
        user = User.query.get(subscription.user_id)
        if user:
            user.subscription_plan = 'free'
            user.subscription_start = None
            user.subscription_end = None
        
        # Actualizar lead
        lead = Lead.query.filter_by(user_id=subscription.user_id).order_by(
            Lead.created_at.desc()
        ).first()
        
        if lead:
            lead.status = 'closed_lost'
            lead.sales_notes = (lead.sales_notes or '') + f"\n[{datetime.utcnow().isoformat()}] Rechazado: {reason}"
        
        db.session.commit()
        
        return jsonify({
            'message': 'Suscripción rechazada',
            'subscription_id': subscription.id
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Error al rechazar suscripción', 'details': str(e)}), 500


@admin_bp.route('/leads/<int:lead_id>/update-status', methods=['PUT'])
@login_required
def update_lead_status(lead_id):
    """
    Actualiza el estado de un lead y agrega notas
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        lead = Lead.query.get(lead_id)
        
        if not lead:
            return jsonify({'error': 'Lead no encontrado'}), 404
        
        data = request.get_json()
        
        # Actualizar campos permitidos
        if 'status' in data:
            valid_statuses = ['new', 'contacted', 'negotiating', 'closed_won', 'closed_lost']
            if data['status'] in valid_statuses:
                lead.status = data['status']
                if data['status'] == 'contacted' and not lead.contacted_at:
                    lead.contacted_at = datetime.utcnow()
        
        if 'assigned_to' in data:
            lead.assigned_to = data['assigned_to']
        
        if 'sales_notes' in data:
            timestamp = datetime.utcnow().isoformat()
            admin_user = User.query.get(user_id)
            admin_name = admin_user.email if admin_user else 'admin'
            
            new_note = f"\n[{timestamp}] {admin_name}: {data['sales_notes']}"
            lead.sales_notes = (lead.sales_notes or '') + new_note
        
        lead.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Lead actualizado',
            'lead': lead.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Error al actualizar lead', 'details': str(e)}), 500


@admin_bp.route('/stats', methods=['GET'])
@login_required
def get_admin_stats():
    """
    Obtiene estadísticas de ventas y leads
    Solo accesible por administradores
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        # Estadísticas de leads
        total_leads = Lead.query.count()
        new_leads = Lead.query.filter_by(status='new').count()
        contacted_leads = Lead.query.filter_by(status='contacted').count()
        won_leads = Lead.query.filter_by(status='closed_won').count()
        lost_leads = Lead.query.filter_by(status='closed_lost').count()
        
        # Estadísticas de suscripciones
        active_subs = Subscription.query.filter_by(status='active', payment_confirmed=True).count()
        trial_subs = Subscription.query.filter_by(status='trial').count()
        pending_subs = Subscription.query.filter_by(status='pending').count()
        
        # Ingresos (solo suscripciones confirmadas)
        from sqlalchemy import func
        total_revenue = db.session.query(func.sum(Subscription.amount)).filter(
            Subscription.payment_confirmed == True
        ).scalar() or 0
        
        # Leads por plan
        leads_by_plan = db.session.query(
            Lead.requested_plan,
            func.count(Lead.id)
        ).group_by(Lead.requested_plan).all()
        
        return jsonify({
            'leads': {
                'total': total_leads,
                'new': new_leads,
                'contacted': contacted_leads,
                'won': won_leads,
                'lost': lost_leads,
                'conversion_rate': round((won_leads / total_leads * 100) if total_leads > 0 else 0, 2)
            },
            'subscriptions': {
                'active': active_subs,
                'trial': trial_subs,
                'pending': pending_subs
            },
            'revenue': {
                'total': round(total_revenue, 2),
                'currency': 'USD'
            },
            'leads_by_plan': {plan: count for plan, count in leads_by_plan}
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al obtener estadísticas', 'details': str(e)}), 500


@admin_bp.route('/check-trials', methods=['POST'])
@login_required
def check_trials():
    """
    Verifica y expira trials de 24 horas
    Solo accesible por administradores
    Puede ejecutarse manualmente o vía cron job
    """
    try:
        user_id = get_jwt_identity()
        if isinstance(user_id, str):
            user_id = int(user_id)
        
        if not is_admin(user_id):
            return jsonify({'error': 'Acceso no autorizado'}), 403
        
        # Ejecutar verificación de trials
        result = trial_manager.check_and_expire_trials()
        
        return jsonify({
            'message': 'Verificación de trials completada',
            'result': result
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Error al verificar trials', 'details': str(e)}), 500
