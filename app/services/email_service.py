import httpx
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class EmailService:
    """Service for sending emails via Resend API"""
    
    def __init__(self):
        self.api_key = settings.EMAIL_SENDER_KEY
        self.sender_address = settings.EMAIL_SENDER_ADDRESS
        self.sender_name = settings.EMAIL_SENDER_NAME
        self.base_url = "https://api.resend.com"
    
    async def send_password_reset_email(self, to_email: str, reset_token: str) -> bool:
        """Send password reset email"""
        if not self.api_key or not self.sender_address:
            logger.warning("Email service not configured, skipping email send")
            return False
        
        reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #1f2937; color: white; padding: 20px; text-align: center; }}
                .content {{ background-color: #f9fafb; padding: 30px; }}
                .button {{ display: inline-block; background-color: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 20px 0; }}
                .footer {{ text-align: center; padding: 20px; color: #6b7280; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>KAM CRM</h1>
                </div>
                <div class="content">
                    <h2>Redefinição de Senha</h2>
                    <p>Olá,</p>
                    <p>Você solicitou a redefinição de senha da sua conta no KAM CRM.</p>
                    <p>Clique no botão abaixo para criar uma nova senha:</p>
                    <p style="text-align: center;">
                        <a href="{reset_link}" class="button">Redefinir Senha</a>
                    </p>
                    <p>Este link expira em 15 minutos.</p>
                    <p>Se você não solicitou esta redefinição, ignore este e-mail.</p>
                    <p>Atenciosamente,<br>Equipe KAM CRM</p>
                </div>
                <div class="footer">
                    <p>Este é um e-mail automático, por favor não responda.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/emails",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "from": f"{self.sender_name} <{self.sender_address}>",
                        "to": [to_email],
                        "subject": "Redefinição de Senha - KAM CRM",
                        "html": html_content
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    logger.info(f"Password reset email sent to {to_email}")
                    return True
                else:
                    logger.error(f"Failed to send email: {response.status_code} - {response.text}")
                    return False
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

email_service = EmailService()
