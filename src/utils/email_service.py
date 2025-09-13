"""Email service for sending password reset and notification emails."""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from loguru import logger
from ..config.settings import get_settings


class EmailService:
    """Service for sending emails."""
    
    def __init__(self):
        self.settings = get_settings()
        self.smtp_server = self.settings.smtp_server
        self.smtp_port = self.settings.smtp_port
        self.smtp_username = self.settings.smtp_username
        self.smtp_password = self.settings.smtp_password
        self.from_email = self.settings.from_email
        self.from_name = self.settings.from_name
    
    def send_password_reset_email(self, to_email: str, reset_token: str, user_name: str = None) -> bool:
        """Send password reset email to user."""
        try:
            if not self.smtp_username or not self.smtp_password:
                logger.warning("SMTP credentials not configured. Email not sent.")
                return False
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Password Reset - {self.from_name}"
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Create HTML content
            html_content = self._create_password_reset_html(reset_token, user_name)
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            return self._send_email(msg, to_email)
            
        except Exception as e:
            logger.error(f"Error sending password reset email: {e}")
            return False
    
    def send_welcome_email(self, to_email: str, user_name: str = None) -> bool:
        """Send welcome email to new user."""
        try:
            if not self.smtp_username or not self.smtp_password:
                logger.warning("SMTP credentials not configured. Email not sent.")
                return False
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Welcome to {self.from_name}!"
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Create HTML content
            html_content = self._create_welcome_html(user_name)
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            return self._send_email(msg, to_email)
            
        except Exception as e:
            logger.error(f"Error sending welcome email: {e}")
            return False
    
    def _send_email(self, msg: MIMEMultipart, to_email: str) -> bool:
        """Send email using SMTP."""
        try:
            # Create secure connection
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to: {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {e}")
            return False
    
    def _create_password_reset_html(self, reset_token: str, user_name: str = None) -> str:
        """Create HTML content for password reset email."""
        name = user_name or "User"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Password Reset - {self.from_name}</title>
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 28px;">{self.from_name}</h1>
                <p style="color: white; margin: 10px 0 0 0; font-size: 16px;">AI Outreach Engine</p>
            </div>
            
            <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #e9ecef;">
                <h2 style="color: #333; margin-top: 0;">Password Reset Request</h2>
                
                <p>Hello {name},</p>
                
                <p>We received a request to reset your password for your {self.from_name} account. If you made this request, please use the token below to reset your password:</p>
                
                <div style="background: #fff; border: 2px solid #667eea; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center;">
                    <h3 style="color: #667eea; margin: 0 0 10px 0;">Reset Token</h3>
                    <code style="background: #f8f9fa; padding: 10px 15px; border-radius: 4px; font-size: 18px; font-weight: bold; color: #333; display: inline-block; word-break: break-all;">{reset_token}</code>
                </div>
                
                <p><strong>Instructions:</strong></p>
                <ol>
                    <li>Go to the login page of your {self.from_name} application</li>
                    <li>Click on the "Reset Password" tab</li>
                    <li>Enter your email address and the reset token above</li>
                    <li>Create your new password</li>
                </ol>
                
                <p><strong>Important:</strong></p>
                <ul>
                    <li>This token will expire in 1 hour</li>
                    <li>If you didn't request this reset, please ignore this email</li>
                    <li>For security reasons, never share this token with anyone</li>
                </ul>
                
                <p>If you have any questions, please contact our support team.</p>
                
                <p>Best regards,<br>The {self.from_name} Team</p>
            </div>
            
            <div style="text-align: center; margin-top: 20px; color: #666; font-size: 12px;">
                <p>This is an automated message. Please do not reply to this email.</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _create_welcome_html(self, user_name: str = None) -> str:
        """Create HTML content for welcome email."""
        name = user_name or "User"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Welcome to {self.from_name}!</title>
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 28px;">Welcome to {self.from_name}!</h1>
                <p style="color: white; margin: 10px 0 0 0; font-size: 16px;">AI Outreach Engine</p>
            </div>
            
            <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #e9ecef;">
                <h2 style="color: #333; margin-top: 0;">Welcome aboard, {name}!</h2>
                
                <p>Thank you for joining {self.from_name}! We're excited to help you streamline your outreach process and grow your business.</p>
                
                <h3 style="color: #667eea;">What you can do next:</h3>
                <ul>
                    <li><strong>Build your ICP Profile:</strong> Define your ideal customer profile to target the right leads</li>
                    <li><strong>Import Leads:</strong> Upload your lead database or connect with data providers</li>
                    <li><strong>Create Campaigns:</strong> Set up automated outreach campaigns</li>
                    <li><strong>Track Performance:</strong> Monitor your outreach results and optimize</li>
                </ul>
                
                <div style="background: #fff; border: 2px solid #667eea; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center;">
                    <h3 style="color: #667eea; margin: 0 0 15px 0;">Ready to get started?</h3>
                    <p style="margin: 0;">Log in to your account and begin building your first outreach campaign!</p>
                </div>
                
                <p>If you have any questions or need help getting started, don't hesitate to reach out to our support team.</p>
                
                <p>Best regards,<br>The {self.from_name} Team</p>
            </div>
            
            <div style="text-align: center; margin-top: 20px; color: #666; font-size: 12px;">
                <p>This is an automated message. Please do not reply to this email.</p>
            </div>
        </body>
        </html>
        """
        
        return html


# Global email service instance
email_service = EmailService()
