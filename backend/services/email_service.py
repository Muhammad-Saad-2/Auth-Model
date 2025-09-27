"""
fastapi-mail configuration and sending functions
"""
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from typing import List
from backend.config import settings


class EmailService:
    def __init__(self):
        # Only initialize email config if mail settings are provided
        if settings.mail_from and settings.mail_username:
            self.conf = ConnectionConfig(
                MAIL_USERNAME=settings.mail_username,
                MAIL_PASSWORD=settings.mail_password,
                MAIL_FROM=settings.mail_from,
                MAIL_PORT=settings.mail_port,
                MAIL_SERVER=settings.mail_server,
                MAIL_FROM_NAME=settings.mail_from_name,
                MAIL_STARTTLS=settings.mail_starttls,
                MAIL_SSL_TLS=settings.mail_ssl_tls,
                USE_CREDENTIALS=True,
                VALIDATE_CERTS=True
            )
            self.fast_mail = FastMail(self.conf)
            self.is_configured = True
        else:
            self.fast_mail = None
            self.is_configured = False
    
    async def send_otp_email(self, email: str, username: str, otp: str) -> bool:
        """Send OTP verification email"""
        if not self.is_configured:
            print(f"Email not configured. Cannot send OTP to {email}")
            return False  # Return False when email is not properly configured
        
        try:
            html_content = f"""
            <html>
                <body>
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <h2 style="color: #333;">Email Verification Required</h2>
                        <p>Hello {username},</p>
                        <p>Thank you for registering with {settings.app_name}. Please use the following OTP to verify your email address:</p>
                        <div style="background-color: #f0f0f0; padding: 20px; text-align: center; margin: 20px 0;">
                            <h1 style="color: #007bff; font-size: 32px; margin: 0; letter-spacing: 5px;">{otp}</h1>
                        </div>
                        <p>This OTP will expire in {settings.otp_expire_minutes} minutes.</p>
                        <p>If you didn't request this verification, please ignore this email.</p>
                        <p>Best regards,<br>{settings.app_name} Team</p>
                    </div>
                </body>
            </html>
            """
            
            message = MessageSchema(
                subject="Verify Your Email Address",
                recipients=[email],
                body=html_content,
                subtype=MessageType.html
            )
            
            await self.fast_mail.send_message(message)
            return True
        except Exception as e:
            print(f"Error sending OTP email: {e}")
            return False
    
    async def send_welcome_email(self, email: str, username: str) -> bool:
        """Send welcome email after successful verification"""
        if not self.is_configured:
            print(f"Email not configured. Cannot send welcome email to {email}")
            return False  # Return False when email is not properly configured
        
        try:
            html_content = f"""
            <html>
                <body>
                    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                        <h2 style="color: #28a745;">Welcome to {settings.app_name}!</h2>
                        <p>Hello {username},</p>
                        <p>Congratulations! Your email address has been successfully verified.</p>
                        <p>You can now access all features of {settings.app_name}.</p>
                        <p>Thank you for joining us!</p>
                        <p>Best regards,<br>{settings.app_name} Team</p>
                    </div>
                </body>
            </html>
            """
            
            message = MessageSchema(
                subject=f"Welcome to {settings.app_name}!",
                recipients=[email],
                body=html_content,
                subtype=MessageType.html
            )
            
            await self.fast_mail.send_message(message)
            return True
        except Exception as e:
            print(f"Error sending welcome email: {e}")
            return False


# Global email service instance
email_service = EmailService()