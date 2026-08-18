#!/usr/bin/env python3
"""
Simple test version of the Reverse Split Screener to verify integration
"""

import sys
import os
sys.path.insert(0, '/root/swing-trading-infrastructure')

from src.utils.enhanced_notification_system import NotificationSystem
from datetime import datetime
import json

def main():
    """Test the reverse split screener integration"""
    print("Testing Reverse Split Screener integration...")
    
    try:
        # Initialize notification system
        notifier = NotificationSystem()
        
        # Create a test message
        test_message = (
            "**Reverse Split Screener - TEST EXECUTION**\n\n"
            "Date: {}\n"
            "Status: OK\n"
            "Coverage: 100%\n"
            "I/O used: 0/200\n\n"
            "WATCH (active, no spike yet): 0\n"
            "SPIKED (setup possibly missed): 0\n"
            "Pre-Pump detected (excluded): 0\n"
            "Separate Lists - OTC: 0 | ADR: 0 | Float unknown: 0\n\n"
            "DISCLAIMER:\n"
            "This is a test message to verify the notification system.\n"
            "In a real run, this would contain actual screening results."
        ).format(datetime.now().strftime('%Y-%m-%d'))
        
        # Send via Telegram
        print("Sending test message via Telegram...")
        success = notifier.send_text_message(test_message)
        
        if success:
            print("✅ Test message sent successfully!")
            return True
        else:
            print("❌ Failed to send test message")
            return False
            
    except Exception as e:
        print(f"Error in test execution: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)