"""
Servicio de generación y envío de facturas
Integración con Resend para envío de emails
"""
import os
from datetime import datetime
from typing import Dict, Optional
from config import Config


class InvoiceService:
    """Servicio para generación y envío de facturas"""
    
    def __init__(self):
        self.resend_api_key = Config.RESEND_API_KEY
        self.from_email = Config.INVOICE_FROM_EMAIL
        self.admin_email = Config.ADMIN_EMAIL
        
    def generate_invoice_number(self) -> str:
        """
        Genera número de factura único
        Formato: FAC-YYYYMMDD-XXXX
        """
        now = datetime.utcnow()
        date_part = now.strftime('%Y%m%d')
        
        # Importar aquí para evitar circular import
        from src.models import Invoice, db
        
        # Contar facturas del día
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        count = Invoice.query.filter(Invoice.created_at >= today_start).count()
        
        sequence = str(count + 1).zfill(4)
        return f"FAC-{date_part}-{sequence}"
    
    def calculate_amounts(self, subtotal: float, apply_iva: bool = True) -> Dict[str, float]:
        """
        Calcula montos de factura incluyendo IVA
        
        Args:
            subtotal: Monto sin IVA
            apply_iva: Si se aplica IVA (16%)
            
        Returns:
            Dict con subtotal, iva_amount, total
        """
        iva_amount = subtotal * Config.IVA_RATE if apply_iva else 0
        total = subtotal + iva_amount
        
        return {
            'subtotal': round(subtotal, 2),
            'iva_rate': Config.IVA_RATE if apply_iva else 0,
            'iva_amount': round(iva_amount, 2),
            'total': round(total, 2)
        }
    
    def create_invoice(
        self,
        user_id: int,
        lead_id: int,
        subscription_id: int,
        client_name: str,
        client_email: str,
        client_rfc: str,
        client_address: str,
        plan_name: str,
        plan_price: float,
        apply_iva: bool = True
    ) -> 'Invoice':
        """
        Crea una factura en la base de datos
        
        Returns:
            Objeto Invoice creado
        """
        from src.models import Invoice, db
        
        # Generar número de factura
        invoice_number = self.generate_invoice_number()
        
        # Calcular montos
        amounts = self.calculate_amounts(plan_price, apply_iva)
        
        # Concepto
        concept = f"Suscripción Anual - {plan_name} - Tarot Místico"
        
        # Crear factura
        invoice = Invoice(
            user_id=user_id,
            lead_id=lead_id,
            subscription_id=subscription_id,
            invoice_number=invoice_number,
            client_name=client_name,
            client_email=client_email,
            client_rfc=client_rfc,
            client_address=client_address,
            concept=concept,
            plan_name=plan_name,
            subtotal=amounts['subtotal'],
            iva_rate=amounts['iva_rate'],
            iva_amount=amounts['iva_amount'],
            total=amounts['total'],
            currency='USD',
            status='generated'
        )
        
        db.session.add(invoice)
        db.session.commit()
        
        return invoice
    
    def generate_invoice_html(self, invoice: 'Invoice') -> str:
        """
        Genera HTML de la factura para email
        
        Args:
            invoice: Objeto Invoice
            
        Returns:
            HTML string
        """
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    color: #333;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 3px solid #4F46E5;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                }}
                .logo {{
                    font-size: 28px;
                    font-weight: bold;
                    color: #4F46E5;
                }}
                .invoice-info {{
                    background: #F3F4F6;
                    padding: 20px;
                    border-radius: 8px;
                    margin-bottom: 30px;
                }}
                .invoice-number {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #1F2937;
                }}
                .client-info {{
                    margin-bottom: 30px;
                }}
                .section-title {{
                    font-size: 18px;
                    font-weight: bold;
                    color: #1F2937;
                    margin-bottom: 10px;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-bottom: 30px;
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border-bottom: 1px solid #E5E7EB;
                }}
                th {{
                    background: #F9FAFB;
                    font-weight: bold;
                }}
                .totals {{
                    text-align: right;
                }}
                .total-row {{
                    font-size: 18px;
                    font-weight: bold;
                    color: #4F46E5;
                }}
                .footer {{
                    text-align: center;
                    color: #6B7280;
                    font-size: 14px;
                    margin-top: 50px;
                    padding-top: 20px;
                    border-top: 1px solid #E5E7EB;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div class="logo">🔮 Tarot Místico</div>
                <p>Plataforma de Lecturas de Tarot con IA</p>
            </div>
            
            <div class="invoice-info">
                <div class="invoice-number">Factura {invoice.invoice_number}</div>
                <p><strong>Fecha:</strong> {invoice.created_at.strftime('%d/%m/%Y')}</p>
                <p><strong>Estado:</strong> Generada</p>
            </div>
            
            <div class="client-info">
                <div class="section-title">Información del Cliente</div>
                <p><strong>Nombre/Razón Social:</strong> {invoice.client_name}</p>
                <p><strong>RFC:</strong> {invoice.client_rfc}</p>
                <p><strong>Email:</strong> {invoice.client_email}</p>
                <p><strong>Dirección Fiscal:</strong> {invoice.client_address}</p>
            </div>
            
            <div class="section-title">Detalle de Servicio</div>
            <table>
                <thead>
                    <tr>
                        <th>Concepto</th>
                        <th>Cantidad</th>
                        <th>Precio Unitario</th>
                        <th>Subtotal</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>{invoice.concept}</td>
                        <td>1</td>
                        <td>${invoice.subtotal:,.2f} {invoice.currency}</td>
                        <td>${invoice.subtotal:,.2f} {invoice.currency}</td>
                    </tr>
                </tbody>
            </table>
            
            <div class="totals">
                <table style="width: 300px; float: right;">
                    <tr>
                        <td><strong>Subtotal:</strong></td>
                        <td>${invoice.subtotal:,.2f} {invoice.currency}</td>
                    </tr>
                    <tr>
                        <td><strong>IVA ({int(invoice.iva_rate * 100)}%):</strong></td>
                        <td>${invoice.iva_amount:,.2f} {invoice.currency}</td>
                    </tr>
                    <tr class="total-row">
                        <td><strong>TOTAL:</strong></td>
                        <td>${invoice.total:,.2f} {invoice.currency}</td>
                    </tr>
                </table>
            </div>
            <div style="clear: both;"></div>
            
            <div class="footer">
                <p>Esta factura ha sido generada automáticamente.</p>
                <p>Nuestro equipo de ventas se pondrá en contacto contigo para confirmar tu pago.</p>
                <p><strong>Tarot Místico</strong> | facturas@tarotmistico.com</p>
            </div>
        </body>
        </html>
        """
        return html
    
    def send_invoice_email(self, invoice: 'Invoice') -> bool:
        """
        Envía factura por email usando Resend
        
        Args:
            invoice: Objeto Invoice
            
        Returns:
            True si se envió exitosamente
        """
        if not self.resend_api_key:
            print("⚠️  RESEND_API_KEY no configurada. No se puede enviar factura.")
            return False
        
        try:
            import requests
            
            # Generar HTML de factura
            html_content = self.generate_invoice_html(invoice)
            
            # Preparar email
            email_data = {
                'from': self.from_email,
                'to': [invoice.client_email],
                'cc': [self.admin_email] if self.admin_email else [],
                'subject': f'Factura {invoice.invoice_number} - Tarot Místico',
                'html': html_content
            }
            
            # Enviar vía Resend API
            response = requests.post(
                'https://api.resend.com/emails',
                headers={
                    'Authorization': f'Bearer {self.resend_api_key}',
                    'Content-Type': 'application/json'
                },
                json=email_data,
                timeout=10
            )
            
            if response.status_code == 200:
                # Actualizar estado de factura
                from src.models import db
                invoice.status = 'sent'
                invoice.sent_at = datetime.utcnow()
                db.session.commit()
                
                print(f"✅ Factura {invoice.invoice_number} enviada a {invoice.client_email}")
                return True
            else:
                print(f"❌ Error enviando factura: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error enviando factura: {e}")
            return False
    
    def notify_sales_team(self, lead: 'Lead') -> bool:
        """
        Notifica al equipo de ventas sobre un nuevo lead
        
        Args:
            lead: Objeto Lead
            
        Returns:
            True si se envió exitosamente
        """
        if not self.resend_api_key or not self.admin_email:
            print("⚠️  Configuración de email incompleta. No se puede notificar.")
            return False
        
        try:
            import requests
            
            # Preparar HTML de notificación
            custom_solution_section = ""
            if lead.requires_custom_solution:
                custom_solution_section = f"""
                <div style="background: #FEF3C7; padding: 15px; border-radius: 8px; margin-top: 20px;">
                    <h3 style="color: #92400E; margin-top: 0;">⚠️ Requiere Solución Personalizada</h3>
                    <p><strong>Detalles:</strong></p>
                    <p>{lead.custom_solution_details or 'No especificado'}</p>
                </div>
                """
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        max-width: 700px;
                        margin: 0 auto;
                        padding: 20px;
                    }}
                    .header {{
                        background: #4F46E5;
                        color: white;
                        padding: 20px;
                        border-radius: 8px 8px 0 0;
                    }}
                    .content {{
                        background: #F9FAFB;
                        padding: 20px;
                        border-radius: 0 0 8px 8px;
                    }}
                    .info-row {{
                        padding: 10px 0;
                        border-bottom: 1px solid #E5E7EB;
                    }}
                    .label {{
                        font-weight: bold;
                        color: #374151;
                    }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h2>🔔 Nuevo Lead Generado</h2>
                    <p>Se ha generado un nuevo lead para el plan {lead.requested_plan.upper()}</p>
                </div>
                <div class="content">
                    <div class="info-row">
                        <span class="label">Nombre:</span> {lead.contact_name}
                    </div>
                    <div class="info-row">
                        <span class="label">Email:</span> {lead.contact_email}
                    </div>
                    <div class="info-row">
                        <span class="label">Teléfono:</span> {lead.contact_phone or 'No proporcionado'}
                    </div>
                    <div class="info-row">
                        <span class="label">Empresa:</span> {lead.company_name or 'No especificado'}
                    </div>
                    <div class="info-row">
                        <span class="label">Plan Solicitado:</span> {lead.requested_plan.upper()}
                    </div>
                    <div class="info-row">
                        <span class="label">Precio:</span> ${lead.plan_price:,.2f} USD/año
                    </div>
                    <div class="info-row">
                        <span class="label">Requiere Factura:</span> {'Sí' if lead.requires_invoice else 'No'}
                    </div>
                    {f'<div class="info-row"><span class="label">RFC:</span> {lead.rfc}</div>' if lead.rfc else ''}
                    
                    {custom_solution_section}
                    
                    <div style="margin-top: 30px; padding: 20px; background: white; border-radius: 8px;">
                        <h3 style="margin-top: 0;">Acciones Siguientes:</h3>
                        <ol>
                            <li>Contactar al cliente en las próximas 24 horas</li>
                            <li>Confirmar detalles de la suscripción</li>
                            <li>Procesar el pago</li>
                            <li>Activar la cuenta en el sistema</li>
                        </ol>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Enviar notificación
            email_data = {
                'from': Config.SALES_EMAIL,
                'to': [self.admin_email],
                'subject': f'🔔 Nuevo Lead - {lead.contact_name} - Plan {lead.requested_plan.upper()}',
                'html': html_content
            }
            
            response = requests.post(
                'https://api.resend.com/emails',
                headers={
                    'Authorization': f'Bearer {self.resend_api_key}',
                    'Content-Type': 'application/json'
                },
                json=email_data,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Notificación de lead enviada para {lead.contact_name}")
                return True
            else:
                print(f"❌ Error enviando notificación: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error enviando notificación: {e}")
            return False


# Instancia global del servicio
invoice_service = InvoiceService()
