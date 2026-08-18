#!/usr/bin/env python3
"""
Daily screening script for the 3 Days Down strategy.
"""

import sys
import os

# Add the current directory and project root to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.join(current_dir, '..')
strategies_path = os.path.join(project_root, 'strategies')

sys.path.insert(0, project_root)
sys.path.insert(0, strategies_path)

# Now we can import the strategy
try:
    from three_days_down.strategy import ThreeDaysDownStrategy
    from src.utils.enhanced_notification_system import NotificationSystem
except ImportError as e:
    # If that doesn't work, try direct path import
    strategy_path = os.path.join(strategies_path, 'three_days_down')
    sys.path.insert(0, strategy_path)
    from strategy import ThreeDaysDownStrategy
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