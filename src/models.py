"""
Modelos de base de datos para el sistema de Tarot
"""
from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import json

db = SQLAlchemy()


class User(db.Model):
    """Modelo de usuario"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Suscripción
    subscription_plan = db.Column(db.String(20), default='free')  # 'free' o 'premium'
    subscription_start = db.Column(db.DateTime, nullable=True)
    subscription_end = db.Column(db.DateTime, nullable=True)
    
    # Preferencias
    theme = db.Column(db.String(10), default='dark')  # 'dark' o 'light'
    language = db.Column(db.String(5), default='es')
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    readings = db.relationship('Reading', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    usage_limits = db.relationship('UsageLimit', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Establece el hash de la contraseña"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica la contraseña"""
        return check_password_hash(self.password_hash, password)
    
    def is_premium(self):
        """
        Verifica si el usuario tiene plan premium activo o trial válido
        Incluye: basico, profesional, empresarial (y legacy 'premium')
        """
        # Plan gratuito no es premium
        if self.subscription_plan == 'free':
            return False
        
        # Verificar fecha de expiración
        if self.subscription_end and self.subscription_end < datetime.utcnow():
            return False
        
        # Planes premium: premium (legacy), basico, profesional, empresarial
        premium_plans = ['premium', 'basico', 'profesional', 'empresarial']
        return self.subscription_plan in premium_plans
    
    def to_dict(self, include_email=False):
        """Convierte el usuario a diccionario"""
        data = {
            'id': self.id,
            'username': self.username,
            'subscription_plan': self.subscription_plan,
            'is_premium': self.is_premium(),
            'theme': self.theme,
            'language': self.language,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        
        if include_email:
            data['email'] = self.email
        
        if self.subscription_end:
            data['subscription_end'] = self.subscription_end.isoformat()
        
        return data


class Reading(db.Model):
    """Modelo de lectura de tarot"""
    __tablename__ = 'readings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Datos de la lectura
    spread_type = db.Column(db.String(50), nullable=False)  # tipo de tirada
    question = db.Column(db.Text, nullable=True)
    cards_data = db.Column(db.Text, nullable=False)  # JSON con las cartas
    interpretation = db.Column(db.Text, nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    is_favorite = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    
    def set_cards(self, cards_list):
        """Guarda las cartas como JSON"""
        self.cards_data = json.dumps(cards_list, ensure_ascii=False)
    
    def get_cards(self):
        """Obtiene las cartas desde JSON"""
        return json.loads(self.cards_data) if self.cards_data else []
    
    def to_dict(self):
        """Convierte la lectura a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'spread_type': self.spread_type,
            'question': self.question,
            'cards': self.get_cards(),
            'interpretation': self.interpretation,
            'created_at': self.created_at.isoformat(),
            'is_favorite': self.is_favorite,
            'notes': self.notes
        }


class UsageLimit(db.Model):
    """Modelo para controlar límites de uso diario"""
    __tablename__ = 'usage_limits'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Límites
    date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    readings_count = db.Column(db.Integer, default=0)
    
    # Índice único para evitar duplicados
    __table_args__ = (
        db.UniqueConstraint('user_id', 'date', name='unique_user_date'),
    )
    
    def to_dict(self):
        """Convierte el límite a diccionario"""
        return {
            'user_id': self.user_id,
            'date': self.date.isoformat(),
            'readings_count': self.readings_count
        }


class Subscription(db.Model):
    """Modelo para historial de suscripciones"""
    __tablename__ = 'subscriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Datos de suscripción
    plan = db.Column(db.String(20), nullable=False)  # 'basico', 'profesional', 'empresarial'
    status = db.Column(db.String(20), default='pending')  # 'pending', 'trial', 'active', 'cancelled', 'expired'
    
    # Fechas
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    end_date = db.Column(db.DateTime, nullable=True)
    trial_end_date = db.Column(db.DateTime, nullable=True)  # 24 horas desde solicitud
    
    # Pago
    payment_method = db.Column(db.String(50), nullable=True)
    amount = db.Column(db.Float, nullable=True)
    currency = db.Column(db.String(3), default='USD')
    payment_confirmed = db.Column(db.Boolean, default=False)
    payment_confirmed_at = db.Column(db.DateTime, nullable=True)
    payment_confirmed_by = db.Column(db.String(100), nullable=True)  # Admin que confirma
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación
    user = db.relationship('User', backref='subscription_history')
    
    def to_dict(self):
        """Convierte la suscripción a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan': self.plan,
            'status': self.status,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'payment_method': self.payment_method,
            'amount': self.amount,
            'currency': self.currency,
            'created_at': self.created_at.isoformat()
        }


class BirthChart(db.Model):
    """Modelo para cartas natales astrológicas"""
    __tablename__ = 'birth_charts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Datos de nacimiento
    birth_datetime = db.Column(db.DateTime, nullable=False)
    timezone = db.Column(db.String(50), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    location_name = db.Column(db.String(200), nullable=True)
    
    # Datos calculados (almacenados como JSON)
    planetary_positions = db.Column(db.Text, nullable=False)  # JSON
    houses_data = db.Column(db.Text, nullable=False)  # JSON
    aspects_data = db.Column(db.Text, nullable=False)  # JSON
    chart_summary = db.Column(db.Text, nullable=True)  # JSON
    
    # Sistema de casas utilizado
    house_system = db.Column(db.String(1), default='P')  # P=Placidus, K=Koch, E=Equal
    
    # Interpretaciones (generadas por Gemini)
    interpretations = db.Column(db.Text, nullable=True)  # JSON
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_favorite = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    name = db.Column(db.String(100), nullable=True)  # Nombre opcional para la carta
    
    # Relación
    user = db.relationship('User', backref='birth_charts')
    
    def set_planetary_positions(self, positions_dict):
        """Guarda posiciones planetarias como JSON"""
        self.planetary_positions = json.dumps(positions_dict, ensure_ascii=False)
    
    def get_planetary_positions(self):
        """Obtiene posiciones planetarias desde JSON"""
        return json.loads(self.planetary_positions) if self.planetary_positions else {}
    
    def set_houses_data(self, houses_dict):
        """Guarda datos de casas como JSON"""
        self.houses_data = json.dumps(houses_dict, ensure_ascii=False)
    
    def get_houses_data(self):
        """Obtiene datos de casas desde JSON"""
        return json.loads(self.houses_data) if self.houses_data else {}
    
    def set_aspects_data(self, aspects_list):
        """Guarda aspectos como JSON"""
        self.aspects_data = json.dumps(aspects_list, ensure_ascii=False)
    
    def get_aspects_data(self):
        """Obtiene aspectos desde JSON"""
        return json.loads(self.aspects_data) if self.aspects_data else []
    
    def set_chart_summary(self, summary_dict):
        """Guarda resumen de carta como JSON"""
        self.chart_summary = json.dumps(summary_dict, ensure_ascii=False)
    
    def get_chart_summary(self):
        """Obtiene resumen de carta desde JSON"""
        return json.loads(self.chart_summary) if self.chart_summary else {}
    
    def set_interpretations(self, interpretations_dict):
        """Guarda interpretaciones como JSON"""
        self.interpretations = json.dumps(interpretations_dict, ensure_ascii=False)
    
    def get_interpretations(self):
        """Obtiene interpretaciones desde JSON"""
        return json.loads(self.interpretations) if self.interpretations else {}
    
    def to_dict(self, include_full_data=True):
        """Convierte la carta natal a diccionario"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'birth_datetime': self.birth_datetime.isoformat(),
            'timezone': self.timezone,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'location_name': self.location_name,
            'house_system': self.house_system,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_favorite': self.is_favorite,
            'notes': self.notes
        }
        
        if include_full_data:
            data.update({
                'planetary_positions': self.get_planetary_positions(),
                'houses': self.get_houses_data(),
                'aspects': self.get_aspects_data(),
                'chart_summary': self.get_chart_summary(),
                'interpretations': self.get_interpretations()
            })
        
        return data


class AspectRecord(db.Model):
    """Modelo para registrar aspectos planetarios específicos"""
    __tablename__ = 'aspect_records'
    
    id = db.Column(db.Integer, primary_key=True)
    birth_chart_id = db.Column(db.Integer, db.ForeignKey('birth_charts.id'), nullable=False, index=True)
    
    # Planetas involucrados
    planet1_id = db.Column(db.Integer, nullable=False)
    planet1_name = db.Column(db.String(50), nullable=False)
    planet2_id = db.Column(db.Integer, nullable=False)
    planet2_name = db.Column(db.String(50), nullable=False)
    
    # Datos del aspecto
    aspect_name = db.Column(db.String(50), nullable=False)
    aspect_angle = db.Column(db.Float, nullable=False)
    orb = db.Column(db.Float, nullable=False)
    nature = db.Column(db.String(20), nullable=False)  # harmonious, challenging, neutral, minor
    
    # Interpretación
    interpretation = db.Column(db.Text, nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación
    birth_chart = db.relationship('BirthChart', backref='aspect_records')
    
    def to_dict(self):
        """Convierte el aspecto a diccionario"""
        return {
            'id': self.id,
            'birth_chart_id': self.birth_chart_id,
            'planet1': {
                'id': self.planet1_id,
                'name': self.planet1_name
            },
            'planet2': {
                'id': self.planet2_id,
                'name': self.planet2_name
            },
            'aspect': {
                'name': self.aspect_name,
                'angle': self.aspect_angle,
                'orb': self.orb,
                'nature': self.nature
            },
            'interpretation': self.interpretation,
            'created_at': self.created_at.isoformat()
        }


class Lead(db.Model):
    """Modelo para captura de leads de ventas"""
    __tablename__ = 'leads'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Información de contacto
    contact_name = db.Column(db.String(200), nullable=False)
    contact_email = db.Column(db.String(200), nullable=False)
    contact_phone = db.Column(db.String(50), nullable=True)
    company_name = db.Column(db.String(200), nullable=True)
    
    # Plan solicitado
    requested_plan = db.Column(db.String(20), nullable=False)  # 'basico', 'profesional', 'empresarial'
    plan_price = db.Column(db.Float, nullable=False)
    
    # Facturación
    requires_invoice = db.Column(db.Boolean, default=False)
    rfc = db.Column(db.String(20), nullable=True)
    fiscal_address = db.Column(db.Text, nullable=True)
    
    # Solución personalizada
    requires_custom_solution = db.Column(db.Boolean, default=False)
    custom_solution_details = db.Column(db.Text, nullable=True)
    
    # Estado del lead
    status = db.Column(db.String(20), default='new')  # 'new', 'contacted', 'negotiating', 'closed_won', 'closed_lost'
    assigned_to = db.Column(db.String(100), nullable=True)  # Vendedor asignado
    
    # Notas internas
    sales_notes = db.Column(db.Text, nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    contacted_at = db.Column(db.DateTime, nullable=True)
    
    # Relación
    user = db.relationship('User', backref='leads')
    
    def to_dict(self):
        """Convierte el lead a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'contact_name': self.contact_name,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'company_name': self.company_name,
            'requested_plan': self.requested_plan,
            'plan_price': self.plan_price,
            'requires_invoice': self.requires_invoice,
            'requires_custom_solution': self.requires_custom_solution,
            'custom_solution_details': self.custom_solution_details,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class Invoice(db.Model):
    """Modelo para facturas generadas"""
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'), nullable=True)
    
    # Número de factura (generado automáticamente)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    # Datos del cliente
    client_name = db.Column(db.String(200), nullable=False)
    client_email = db.Column(db.String(200), nullable=False)
    client_rfc = db.Column(db.String(20), nullable=False)
    client_address = db.Column(db.Text, nullable=False)
    
    # Concepto
    concept = db.Column(db.String(500), nullable=False)
    plan_name = db.Column(db.String(50), nullable=False)
    
    # Montos
    subtotal = db.Column(db.Float, nullable=False)
    iva_rate = db.Column(db.Float, default=0.16)  # 16%
    iva_amount = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='USD')
    
    # Estado
    status = db.Column(db.String(20), default='generated')  # 'generated', 'sent', 'paid', 'cancelled'
    sent_at = db.Column(db.DateTime, nullable=True)
    paid_at = db.Column(db.DateTime, nullable=True)
    
    # Archivo PDF (opcional, almacenar ruta o base64)
    pdf_path = db.Column(db.String(500), nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relaciones
    user = db.relationship('User', backref='invoices')
    lead = db.relationship('Lead', backref='invoice')
    subscription = db.relationship('Subscription', backref='invoice')
    
    def to_dict(self):
        """Convierte la factura a diccionario"""
        return {
            'id': self.id,
            'invoice_number': self.invoice_number,
            'client_name': self.client_name,
            'client_email': self.client_email,
            'client_rfc': self.client_rfc,
            'concept': self.concept,
            'plan_name': self.plan_name,
            'subtotal': self.subtotal,
            'iva_rate': self.iva_rate,
            'iva_amount': self.iva_amount,
            'total': self.total,
            'currency': self.currency,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None
        }
