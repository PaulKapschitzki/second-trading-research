#!/usr/bin/env python3
"""
Daily screening script for trading strategies.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime
from src.screening.engine import ScreeningEngine
from src.utils.telegram import TelegramNotifier

def main():
    """Main function to run daily screening."""
    
    print(f"Starting daily screening at {datetime.now()}")
    
    # Initialize screening engine
    engine = ScreeningEngine()
    
    # Define strategy path
    strategy_path = "strategies/sample_strategy"
    
    # Run screening
    signals = engine.run_screening(strategy_path)
    
    # Format message
    message = engine.format_signals_for_telegram(signals)
    print(f"Formatted message:\n{message}")
    
    # Send via Telegram if credentials are available
    try:
        notifier = TelegramNotifier()
        success = notifier.send_message(message)
        if success:
            print("Telegram message sent successfully")
        else:
            print("Failed to send Telegram message")
    except ValueError as e:
        print(f"Telegram not configured: {e}")
        print("Printing to console instead")
    
    print("Daily screening completed")

if __name__ == "__main__":
    main()