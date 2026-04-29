import pandas as pd
import numpy as np


class SMACrossover:
    """
    Simple Moving Average (SMA) Crossover Strategy.
    
    Generates buy signals when short SMA crosses above long SMA,
    and sell signals when short SMA crosses below long SMA.
    """
    
    def __init__(self, short_window: int = 10, long_window: int = 30):
        """
        Initialize SMA Crossover strategy.

        Args:
            short_window: Period for short-term moving average (must be < long_window)
            long_window: Period for long-term moving average
        """
        # Ensure short_window is actually shorter than long_window
        if short_window >= long_window:
            short_window, long_window = long_window, short_window
        self.short_window = short_window
        self.long_window = long_window
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on SMA crossover.
        
        Args:
            data: DataFrame with OHLCV data (must contain 'close' column)
            
        Returns:
            DataFrame with added columns: 'sma_short', 'sma_long', 'signal'
        """
        df = data.copy()
        
        # Calculate moving averages
        df['sma_short'] = df['close'].rolling(window=self.short_window).mean()
        df['sma_long'] = df['close'].rolling(window=self.long_window).mean()
        
        # Generate signals: 1 for buy, -1 for sell, 0 for hold
        df['signal'] = 0
        
        # Buy signal: short SMA crosses above long SMA
        df.loc[(df['sma_short'] > df['sma_long']) & 
               (df['sma_short'].shift(1) <= df['sma_long'].shift(1)), 'signal'] = 1
        
        # Sell signal: short SMA crosses below long SMA
        df.loc[(df['sma_short'] < df['sma_long']) & 
               (df['sma_short'].shift(1) >= df['sma_long'].shift(1)), 'signal'] = -1
        
        return df
    
    def get_positions(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate position sizes based on signals using vectorized operations.

        Args:
            data: DataFrame with signals column

        Returns:
            DataFrame with added 'position' column (1 for long, 0 for flat)
        """
        df = data.copy()

        # Vectorized position calculation using cumulative sum of signals
        # Buy signal (+1) opens position, Sell signal (-1) closes it
        position_changes = df['signal'].clip(-1, 1)
        # Track cumulative state: odd number of 1s = in position
        df['position'] = position_changes.replace(-1, 0).cumsum().clip(0, 1)

        return df
