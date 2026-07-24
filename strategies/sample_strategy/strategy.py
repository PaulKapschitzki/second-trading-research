class SampleStrategy:
    """
    A simple moving average crossover strategy for demonstration.
    
    Buys when short-term MA crosses above long-term MA.
    Sells when short-term MA crosses below long-term MA.
    """
    
    def __init__(self, short_window=20, long_window=50):
        self.short_window = short_window
        self.long_window = long_window
        self.name = "Sample Moving Average Crossover"
        
    def generate_signal(self, data):
        """
        Generate trading signals based on moving average crossovers.
        
        Args:
            data: DataFrame with at least 'Close' column (yfinance format)
            
        Returns:
            DataFrame with signals: 1 for buy, -1 for sell, 0 for hold
        """
        # Calculate moving averages using 'Close' column from yfinance
        data['ma_short'] = data['Close'].rolling(window=self.short_window).mean()
        data['ma_long'] = data['Close'].rolling(window=self.long_window).mean()
        
        # Initialize signal column
        data['signal'] = 0
        
        # Generate signals
        # Buy signal: short MA crosses above long MA
        data.loc[data['ma_short'] > data['ma_long'], 'signal'] = 1
        
        # Sell signal: short MA crosses below long MA
        data.loc[data['ma_short'] < data['ma_long'], 'signal'] = -1
        
        return data