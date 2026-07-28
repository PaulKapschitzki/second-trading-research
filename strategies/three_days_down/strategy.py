"""
3 Days Down Strategy Implementation
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class ThreeDaysDownStrategy:
    """
    Implementation of the 3 Days Down strategy.
    Looks for 3 consecutive down days (red candles) in index/ETF symbols.
    """
    
    def __init__(self, symbols=["QQQ", "SPY"]):
        """
        Initialize the strategy with a list of symbols to screen.
        
        Args:
            symbols (list): List of ticker symbols to screen
        """
        self.symbols = symbols
    
    def fetch_data(self, symbol, period="5d"):
        """
        Fetch historical data for a symbol.
        
        Args:
            symbol (str): Ticker symbol
            period (str): Period to fetch data for (default: 5d)
            
        Returns:
            pandas.DataFrame: Historical data
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, auto_adjust=True)
            return data
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()
    
    def check_consecutive_down_days(self, data):
        """
        Check if the last 3 days were consecutive down days.
        
        Args:
            data (pandas.DataFrame): Historical data
            
        Returns:
            bool: True if last 3 days were down days, False otherwise
        """
        if len(data) < 3:
            return False
            
        # Get the last 3 days of data
        last_3_days = data.tail(3)
        
        # Check if all 3 days were down days (close < open)
        down_days = (last_3_days['Close'] < last_3_days['Open']).all()
        
        return down_days
    
    def check_progressive_closes(self, data):
        """
        Check if each close is lower than the previous close (progressive closes).
        
        Args:
            data (pandas.DataFrame): Historical data
            
        Returns:
            bool: True if closes are progressively lower, False otherwise
        """
        if len(data) < 3:
            return False
            
        # Get the last 3 days of data
        last_3_days = data.tail(3)
        
        # Check if each close is lower than the previous close
        progressive = (
            last_3_days['Close'].iloc[-1] < last_3_days['Close'].iloc[-2] and
            last_3_days['Close'].iloc[-2] < last_3_days['Close'].iloc[-3]
        )
        
        return progressive
    
    def screen_symbols(self):
        """
        Screen all symbols for the 3 days down pattern.
        
        Returns:
            dict: Dictionary with symbols that match the pattern
        """
        signals = {}
        
        for symbol in self.symbols:
            # Fetch data
            data = self.fetch_data(symbol)
            
            if data.empty or len(data) < 3:
                continue
                
            # Check for 3 consecutive down days
            down_days = self.check_consecutive_down_days(data)
            
            # Check for progressive closes (optional filter)
            progressive_closes = self.check_progressive_closes(data)
            
            # If we have 3 down days, add to signals
            if down_days:
                signals[symbol] = {
                    "progressive_closes": progressive_closes,
                    "last_close": data['Close'].iloc[-1],
                    "previous_close": data['Close'].iloc[-2]
                }
        
        return signals
    
    def format_signal_for_notification(self, signals):
        """
        Format signals for notification message.
        
        Args:
            signals (dict): Signals from screening
            
        Returns:
            str: Formatted message
        """
        if not signals:
            return None
            
        message = "🎯 *3 Days Down Strategy Signal*\n\n"
        
        for symbol, info in signals.items():
            message += f"📌 {symbol}: 3 aufeinanderfolgende Down Days erkannt!\n"
            message += f"   Letzter Schlusskurs: ${info['last_close']:.2f}\n"
            
            if info['progressive_closes']:
                message += "   ✅ Progressive Closes (jeder Close tiefer als der Vortag)\n"
            else:
                message += "   ❌ Keine Progressive Closes (nicht jeder Close tiefer als der Vortag)\n"
            
            message += "\n"
        
        return message