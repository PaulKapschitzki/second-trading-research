"""
Screening module for generating daily trading signals.
"""

import sys
import os
import json
from datetime import datetime

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data.manager import DataManager
from strategies.sample_strategy.strategy import SampleStrategy

class ScreeningEngine:
    """
    Runs daily screening for trading strategies.
    """
    
    def __init__(self):
        self.data_manager = DataManager()
        self.strategies = {}
        
    def load_strategy(self, strategy_path):
        """
        Load a strategy from its directory.
        
        Args:
            strategy_path (str): Path to strategy directory
            
        Returns:
            Strategy object
        """
        strategy_name = os.path.basename(strategy_path)
        
        # Load strategy config
        config_path = os.path.join(strategy_path, "config.json")
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config = json.load(f)
        else:
            config = {}
            
        # Initialize strategy
        strategy = SampleStrategy(
            short_window=config.get("short_window", 20),
            long_window=config.get("long_window", 50)
        )
        
        self.strategies[strategy_name] = {
            "strategy": strategy,
            "config": config
        }
        
        return strategy
        
    def run_screening(self, strategy_path):
        """
        Run screening for a specific strategy.
        
        Args:
            strategy_path (str): Path to strategy directory
            
        Returns:
            dict: Screening results
        """
        strategy_name = os.path.basename(strategy_path)
        print(f"Running screening for {strategy_name}")
        
        # Load strategy
        strategy_info = self.strategies.get(strategy_name)
        if not strategy_info:
            strategy = self.load_strategy(strategy_path)
            strategy_info = self.strategies[strategy_name]
        else:
            strategy = strategy_info["strategy"]
            
        # Get symbols from config
        symbols = strategy_info["config"].get("universe", [])
        if not symbols:
            print("No symbols found in strategy config")
            return {}
            
        # Fetch daily data
        print(f"Fetching data for symbols: {symbols}")
        data_dict = self.data_manager.fetch_daily_data(symbols)
        
        # Generate signals for each symbol
        signals = {}
        for symbol, df in data_dict.items():
            if not df.empty:
                # Apply strategy
                result_df = strategy.generate_signal(df)
                
                # Get latest signal
                if not result_df.empty and 'signal' in result_df.columns:
                    latest_signal = result_df['signal'].iloc[-1]
                    latest_price = result_df['Close'].iloc[-1]  # Use 'Close' from yfinance
                    
                    # Only include actionable signals (buy/sell, not hold)
                    if latest_signal != 0:
                        signals[symbol] = {
                            "signal": "BUY" if latest_signal == 1 else "SELL",
                            "price": latest_price,
                            "strategy": strategy_name
                        }
                        
        return signals
    
    def format_signals_for_telegram(self, signals):
        """
        Format signals for Telegram message.
        
        Args:
            signals (dict): Signals from screening
            
        Returns:
            str: Formatted message
        """
        if not signals:
            return "No trading signals today."
            
        message = "🎯 Daily Trading Signals\n\n"
        for symbol, signal_info in signals.items():
            message += f"📌 {symbol}: {signal_info['signal']} at ${signal_info['price']:.2f}\n"
            
        return message