"""
Enhanced notification system with support for text messages, messages with buttons, 
and email delivery for trading applications.
"""

import requests
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any

class NotificationSystem:
    def __init__(self):
        load_dotenv()
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN', '')
        self.telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID', '')
        self.email_user = os.getenv('EMAIL_USER', '')
        self.email_password = os.getenv('EMAIL_PASSWORD', '')
        self.email_recipient = os.getenv('EMAIL_RECIPIENT', '')
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
    
    def send_text_message(self, message: str, method: str = "telegram") -> bool:
        """
        Send a text message via specified method.
        
        Args:
            message (str): Message to send
            method (str): Delivery method ("telegram" or "email")
            
        Returns:
            bool: True if successful, False otherwise
        """
        if method == "telegram":
            return self._send_telegram_message(message)
        elif method == "email":
            return self._send_email_message("Trading System Notification", message)
        else:
            raise ValueError(f"Unsupported notification method: {method}")
    
    def send_message_with_buttons(self, message: str, buttons: List[Dict[str, str]]) -> bool:
        """
        Send a Telegram message with interactive buttons.
        
        Args:
            message (str): Message to send
            buttons (List[Dict[str, str]]): List of button configurations
            
        Returns:
            bool: True if successful, False otherwise
        """
        # Check if required credentials are available
        if not self.telegram_token or not self.telegram_chat_id:
            print("Telegram credentials not configured")
            return False
            
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            
            # Create inline keyboard markup
            keyboard = []
            for button in buttons:
                keyboard.append([{
                    "text": button["text"],
                    "callback_data": button["callback_data"]
                }])
            
            data = {
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "reply_markup": {
                    "inline_keyboard": keyboard
                }
            }
            
            response = requests.post(url, json=data)
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending Telegram message with buttons: {e}")
            return False
    
    def _send_telegram_message(self, message: str) -> bool:
        """Private method to send Telegram message."""
        # Check if required credentials are available
        if not self.telegram_token or not self.telegram_chat_id:
            print("Telegram credentials not configured")
            return False
            
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": "Markdown"
            }
            
            response = requests.post(url, data=data)
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending Telegram message: {e}")
            return False
    
    def _send_email_message(self, subject: str, message: str) -> bool:
        """Private method to send email message."""
        # Check if required credentials are available
        if not self.email_user or not self.email_password or not self.email_recipient:
            print("Email credentials not configured")
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_user
            msg['To'] = self.email_recipient
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_user, self.email_password)
            text = msg.as_string()
            server.sendmail(self.email_user, self.email_recipient, text)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Error sending email message: {e}")
            return False