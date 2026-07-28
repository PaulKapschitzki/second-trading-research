#!/usr/bin/env python3
"""
Daily screening script for the 3 Days Down strategy.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from strategies.three_days_down.strategy import ThreeDaysDownStrategy
from src.utils.enhanced_notification_system import NotificationSystem

def main():
    """Main function to run daily screening for 3 Days Down strategy."""
    
    print("Starting 3 Days Down strategy screening...")
    
    try:
        # Initialize strategy
        strategy = ThreeDaysDownStrategy(symbols=["QQQ", "SPY"])
        
        # Run screening
        signals = strategy.screen_symbols()
        
        if signals:
            # Format message
            message = strategy.format_signal_for_notification(signals)
            
            if message:
                # Send notification
                notifier = NotificationSystem()
                success = notifier.send_text_message(message)
                
                if success:
                    print("✅ Screening completed and notification sent!")
                else:
                    print("❌ Screening completed but failed to send notification")
            else:
                print("No signals to report")
        else:
            print("No signals found for 3 Days Down strategy")
            
    except Exception as e:
        print(f"Error during screening: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())