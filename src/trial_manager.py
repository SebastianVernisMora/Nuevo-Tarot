"""
Gestor de periodos de prueba (trials) de 24 horas
Verifica y expira trials automáticamente
"""
from datetime import datetime
from src.models import Subscription, User, Lead, db
import logging

logger = logging.getLogger(__name__)


class TrialManager:
    """Gestor de periodos de prueba"""
    
    @staticmethod
    def check_and_expire_trials():
        """
        Verifica todos los trials activos y expira los que cumplieron 24 horas
        sin confirmación de pago
        
        Returns:
            Dict con estadísticas de trials procesados
        """
        try:
            now = datetime.utcnow()
            
            # Buscar trials que ya expiraron
            expired_trials = Subscription.query.filter(
                Subscription.status == 'trial',
                Subscription.trial_end_date <= now,
                Subscription.payment_confirmed == False
            ).all()
            
            expired_count = 0
            reverted_users = []
            
            for subscription in expired_trials:
                # Marcar suscripción como expirada
                subscription.status = 'expired'
                
                # Revertir usuario a plan gratuito
                user = User.query.get(subscription.user_id)
                if user:
                    user.subscription_plan = 'free'
                    user.subscription_start = None
                    user.subscription_end = None
                    reverted_users.append(user.email)
                
                # Actualizar lead asociado
                lead = Lead.query.filter_by(user_id=subscription.user_id).order_by(
                    Lead.created_at.desc()
                ).first()
                
                if lead and lead.status not in ['closed_won', 'closed_lost']:
                    lead.status = 'closed_lost'
                    lead.sales_notes = (lead.sales_notes or '') + f"\n[{now.isoformat()}] Trial expirado sin pago"
                
                expired_count += 1
                logger.info(f"Trial expirado: User {subscription.user_id}, Subscription {subscription.id}")
            
            db.session.commit()
            
            result = {
                'checked_at': now.isoformat(),
                'expired_count': expired_count,
                'reverted_users': reverted_users
            }
            
            if expired_count > 0:
                logger.info(f"✅ {expired_count} trials expirados y procesados")
            
            return result
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"❌ Error verificando trials: {e}")
            return {
                'error': str(e),
                'checked_at': datetime.utcnow().isoformat()
            }
    
    @staticmethod
    def get_trial_status(user_id: int) -> dict:
        """
        Obtiene el estado del trial para un usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Dict con información del trial
        """
        subscription = Subscription.query.filter_by(
            user_id=user_id,
            status='trial'
        ).order_by(Subscription.created_at.desc()).first()
        
        if not subscription or not subscription.trial_end_date:
            return {
                'has_trial': False,
                'is_expired': False
            }
        
        now = datetime.utcnow()
        is_expired = subscription.trial_end_date <= now
        
        if not is_expired:
            time_remaining = subscription.trial_end_date - now
            hours_remaining = int(time_remaining.total_seconds() / 3600)
            minutes_remaining = int((time_remaining.total_seconds() % 3600) / 60)
        else:
            hours_remaining = 0
            minutes_remaining = 0
        
        return {
            'has_trial': True,
            'is_expired': is_expired,
            'subscription_id': subscription.id,
            'trial_end_date': subscription.trial_end_date.isoformat(),
            'hours_remaining': hours_remaining,
            'minutes_remaining': minutes_remaining,
            'payment_confirmed': subscription.payment_confirmed,
            'plan': subscription.plan
        }
    
    @staticmethod
    def can_user_access_premium_features(user_id: int) -> bool:
        """
        Verifica si el usuario puede acceder a características premium
        Incluye usuarios en trial y usuarios con pago confirmado
        
        Args:
            user_id: ID del usuario
            
        Returns:
            True si puede acceder a características premium
        """
        user = User.query.get(user_id)
        
        if not user:
            return False
        
        # Plan gratuito no tiene acceso
        if user.subscription_plan == 'free':
            return False
        
        # Verificar suscripción activa
        subscription = Subscription.query.filter_by(
            user_id=user_id
        ).filter(
            Subscription.status.in_(['trial', 'active'])
        ).order_by(Subscription.created_at.desc()).first()
        
        if not subscription:
            return False
        
        # Si está en trial, verificar que no haya expirado
        if subscription.status == 'trial':
            if subscription.trial_end_date and subscription.trial_end_date > datetime.utcnow():
                return True
            else:
                return False
        
        # Si está activa, verificar fecha de fin
        if subscription.status == 'active':
            if subscription.end_date and subscription.end_date > datetime.utcnow():
                return True
            else:
                return False
        
        return False


# Instancia global
trial_manager = TrialManager()
