#!/usr/bin/env python3
"""
Test script for enhanced notification system.
"""

import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.enhanced_notification_system import NotificationSystem

def main():
    """Main function to test enhanced notification system."""
    
    print("Testing enhanced notification system...")
    
    try:
        # Initialize notification system
        notifier = NotificationSystem()
        
        # Test simple text message via Telegram
        print("Sending test text message via Telegram...")
        success = notifier.send_text_message("🧪 *Test Notification*\n\nThis is a test message from the enhanced notification system.")
        if success:
            print("✅ Text message sent successfully via Telegram!")
        else:
            print("❌ Failed to send text message via Telegram")
        
        # Test message with buttons
        print("Sending test message with buttons...")
        buttons = [
            {"text": "View Details", "callback_data": "view_details"},
            {"text": "Dismiss", "callback_data": "dismiss"}
        ]
        success = notifier.send_message_with_buttons(
            "🔔 *Interactive Notification*\n\nNew trading opportunity detected! What would you like to do?", 
            buttons
        )
        if success:
            print("✅ Message with buttons sent successfully!")
        else:
            print("❌ Failed to send message with buttons")
            
    except ValueError as e:
        print(f"Notification system not configured: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()