"""
Extended Telegram notification module with enhanced features.
"""

import requests
import os
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class EnhancedTelegramNotifier:
    """
    Sends notifications via Telegram bot with enhanced features.
    """
    
    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        self.bot_token = bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = chat_id or os.getenv('TELEGRAM_CHAT_ID')
        
        if not self.bot_token:
            raise ValueError("Telegram bot token not provided")
            
        if not self.chat_id:
            raise ValueError("Telegram chat ID not provided")
            
    def send_message(self, message: str, parse_mode: str = "Markdown") -> bool:
        """
        Send a message via Telegram.
        
        Args:
            message (str): Message to send
            parse_mode (str): Parse mode (Markdown, HTML, etc.)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode
            }
            
            response = requests.post(url, data=data)
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending Telegram message: {e}")
            return False
            
    def send_test_message(self) -> bool:
        """
        Send a test message to verify Telegram integration.
        
        Returns:
            bool: True if successful, False otherwise
        """
        test_message = (
            "🚨 *TEST NACHRICHT*\n\n"
            "Das ist ein Test vom *HTA* \\(Hermes Trading Assistent\\)\n\n"
            "✅ Dieser Test soll gewährleisten, dass zukünftig über diesen Weg "
            "mit dir per Telegram kommuniziert werden kann\\.\n\n"
            "📊 _Status: Verbindung erfolgreich_"
        )
        
        return self.send_message(test_message)