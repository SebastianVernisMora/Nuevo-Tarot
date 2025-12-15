"""
Configuración de la aplicación Flask
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

class Config:
    """Configuración base"""
    # Detect if running on Vercel
    IS_VERCEL = os.environ.get('VERCEL') == '1'
    
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database Configuration - Optimized for Vercel
    # Vercel uses ephemeral filesystem, so we need to handle database carefully
    DATABASE_URL = os.environ.get('DATABASE_URL')
    
    if DATABASE_URL:
        # Use provided database URL (PostgreSQL recommended for production)
        if DATABASE_URL.startswith('postgres://'):
            # Fix for SQLAlchemy 1.4+ which requires postgresql:// instead of postgres://
            DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    elif IS_VERCEL:
        # On Vercel without DATABASE_URL, use in-memory SQLite (data won't persist)
        SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    else:
        # Local development
        SQLALCHEMY_DATABASE_URI = 'sqlite:///tarot.db'
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,  # Verify connections before using
        'pool_recycle': 300,    # Recycle connections after 5 minutes
        'pool_size': 10 if not IS_VERCEL else 1,  # Smaller pool for serverless
        'max_overflow': 20 if not IS_VERCEL else 0
    }
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Planes de Suscripción (Precios Anuales en USD)
    SUBSCRIPTION_PLANS = {
        'free': {
            'name': 'Plan Gratuito',
            'price': 0,
            'annual_price': 0,
            'daily_readings': 3,
            'allowed_spreads': ['una_carta', 'tres_cartas'],
            'features': [
                '3 lecturas diarias',
                'Tiradas básicas',
                'Historial limitado'
            ]
        },
        'basico': {
            'name': 'Plan Básico',
            'price': 500,
            'annual_price': 500,
            'daily_readings': -1,  # Ilimitado
            'allowed_spreads': 'all',
            'features': [
                'Lecturas ilimitadas',
                'Todas las tiradas',
                'Historial completo',
                'Interpretaciones con IA',
                'Soporte por email'
            ]
        },
        'profesional': {
            'name': 'Plan Profesional',
            'price': 1000,
            'annual_price': 1000,
            'daily_readings': -1,
            'allowed_spreads': 'all',
            'features': [
                'Todo lo del Plan Básico',
                'Cartas natales astrológicas',
                'Análisis de aspectos planetarios',
                'Exportar lecturas en PDF',
                'Soporte prioritario',
                'API access'
            ]
        },
        'empresarial': {
            'name': 'Plan Empresarial',
            'price': 1500,
            'annual_price': 1500,
            'daily_readings': -1,
            'allowed_spreads': 'all',
            'features': [
                'Todo lo del Plan Profesional',
                'Soluciones personalizadas',
                'Múltiples usuarios',
                'White label option',
                'Integración personalizada',
                'Gestor de cuenta dedicado',
                'SLA garantizado'
            ]
        }
    }
    
    # IVA Configuration
    IVA_RATE = 0.16  # 16% IVA México
    
    # Trial Period
    TRIAL_PERIOD_HOURS = 24  # 24 horas de prueba
    
    # Freemium Limits (deprecated, usar SUBSCRIPTION_PLANS)
    FREE_DAILY_READINGS = 3
    FREE_ALLOWED_SPREADS = ['una_carta', 'tres_cartas']
    
    # Resend Email Configuration
    RESEND_API_KEY = os.environ.get('RESEND_API_KEY')
    SALES_EMAIL = os.environ.get('SALES_EMAIL', 'ventas@tarotmistico.com')
    INVOICE_FROM_EMAIL = os.environ.get('INVOICE_FROM_EMAIL', 'facturas@tarotmistico.com')
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL')  # Tu email de Outlook
    
    # CORS - Allow Vercel domains
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',') if os.environ.get('CORS_ORIGINS') else [
        'http://localhost:3000',
        'http://localhost:5000',
        'http://127.0.0.1:5000',
        'https://*.vercel.app',  # Allow all Vercel preview deployments
    ]
    
    # Pagination
    READINGS_PER_PAGE = 20
    
    # Google Gemini AI Configuration
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    GEMINI_MODEL = os.environ.get('GEMINI_MODEL', 'gemini-pro')
    
    # Astrology Configuration
    ASTROLOGY_ENABLED = True
    FREE_ASTROLOGY_READINGS = 2  # Lecturas astrológicas gratuitas por día
    DEFAULT_HOUSE_SYSTEM = os.environ.get('DEFAULT_HOUSE_SYSTEM', 'P')  # Placidus por defecto
    INCLUDE_MINOR_ASPECTS = os.environ.get('INCLUDE_MINOR_ASPECTS', 'true').lower() == 'true'
    
    # Vercel-specific settings
    if IS_VERCEL:
        # Disable Flask debug mode in production
        DEBUG = False
        TESTING = False
        # Use JSON logging for better Vercel log integration
        JSON_LOGGING = True
