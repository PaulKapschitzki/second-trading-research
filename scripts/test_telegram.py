#!/usr/bin/env python3
"""
Test script for Telegram notifications.
"""

import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.enhanced_telegram import EnhancedTelegramNotifier

def main():
    """Main function to send test Telegram message."""
    
    print("Sending test Telegram message...")
    
    try:
        # Initialize enhanced telegram notifier
        notifier = EnhancedTelegramNotifier()
        
        # Send test message
        success = notifier.send_test_message()
        
        if success:
            print("✅ Test message sent successfully!")
        else:
            print("❌ Failed to send test message")
            
    except ValueError as e:
        print(f"Telegram not configured: {e}")
        print("Please set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()