"""
Data management module for fetching and storing financial data.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

class DataManager:
    """
    Handles data fetching from various sources, primarily Yahoo Finance.
    """
    
    def __init__(self):
        self.source = "yahoo"
        
    def fetch_data(self, symbols, period="1y"):
        """
        Fetch data for given symbols from Yahoo Finance.
        
        Args:
            symbols (list): List of ticker symbols
            period (str): Period for historical data ("1y", "2y", etc.)
            
        Returns:
            dict: Dictionary with symbol as key and DataFrame as value
        """
        data = {}
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(period=period)
                if not df.empty:
                    data[symbol] = df
            except Exception as e:
                print(f"Error fetching data for {symbol}: {e}")
                
        return data
    
    def fetch_daily_data(self, symbols):
        """
        Fetch most recent data for given symbols.
        
        Args:
            symbols (list): List of ticker symbols
            
        Returns:
            dict: Dictionary with symbol as key and DataFrame as value
        """
        return self.fetch_data(symbols, period="5d")