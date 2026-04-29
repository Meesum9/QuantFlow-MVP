import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_volatile_market_data(records=1000, start_price=150.0, volatility=0.03, trend=0.0001):
    """
    Generate volatile market data with mean-reverting characteristics.
    Higher volatility creates more SMA crossover signals.
    
    Args:
        records: Number of data points to generate
        start_price: Starting price
        volatility: Daily volatility (higher = more signals)
        trend: Drift component (small positive for upward bias)
    
    Returns:
        DataFrame with OHLCV data
    """
    np.random.seed(42)
    
    # Generate business days
    dates = pd.bdate_range(end=datetime.today(), periods=records)
    
    # Generate mean-reverting price path with higher volatility
    # Use Ornstein-Uhlenbeck-like process for more crossings
    prices = np.zeros(records)
    prices[0] = start_price
    
    # Mean reversion speed (higher = faster reversion to mean)
    theta = 0.1
    
    for i in range(1, records):
        # Mean reversion + random walk
        mean_price = start_price * (1 + trend * i)
        drift = theta * (mean_price - prices[i-1]) / prices[i-1]
        shock = np.random.normal(0, volatility)
        prices[i] = prices[i-1] * (1 + drift + shock)
    
    df = pd.DataFrame({'date': dates, 'close': prices})
    
    # Generate realistic OHLC from close prices
    df['open'] = df['close'].shift(1).fillna(start_price) * (1 + np.random.normal(0, volatility/3, records))
    
    # High must be >= max(open, close) with intraday volatility
    intraday_range = abs(df['close'] - df['open']) * (1 + np.random.exponential(0.5, records))
    df['high'] = df[['open', 'close']].max(axis=1) + intraday_range
    
    # Low must be <= min(open, close)
    df['low'] = df[['open', 'close']].min(axis=1) - intraday_range
    
    # Volume correlated with volatility
    daily_volatility = abs(df['close'].pct_change().fillna(0))
    base_volume = np.random.randint(500, 2000, records) * 1000
    df['volume'] = (base_volume * (1 + daily_volatility * 50)).astype(int)
    
    # Format
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    cols = ['date', 'open', 'high', 'low', 'close', 'volume']
    return df[cols].round(2)


def generate_trending_data(records=1000, start_price=150.0, trend_strength=0.001):
    """
    Generate data with strong trends for SMA crossover signals.
    Trends followed by reversals create many crossover points.
    """
    np.random.seed(123)
    dates = pd.bdate_range(end=datetime.today(), periods=records)
    
    # Create alternating trend periods
    prices = np.zeros(records)
    prices[0] = start_price
    
    # 20-day trend cycles (bull/bear alternation)
    cycle_length = 20
    for i in range(1, records):
        cycle_pos = (i % cycle_length) / cycle_length
        # Sine wave trend with noise
        trend = trend_strength * np.sin(cycle_pos * 2 * np.pi)
        noise = np.random.normal(0, 0.015)
        prices[i] = prices[i-1] * (1 + trend + noise)
    
    df = pd.DataFrame({'date': dates, 'close': prices})
    
    # Generate OHLC
    df['open'] = df['close'].shift(1).fillna(start_price) * (1 + np.random.normal(0, 0.005, records))
    df['high'] = df[['open', 'close']].max(axis=1) * (1 + abs(np.random.normal(0, 0.008, records)))
    df['low'] = df[['open', 'close']].min(axis=1) * (1 - abs(np.random.normal(0, 0.008, records)))
    
    volatility = abs(df['close'].pct_change().fillna(0))
    df['volume'] = (np.random.randint(1000, 3000, records) * (1 + volatility * 30)).astype(int)
    
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    return df[['date', 'open', 'high', 'low', 'close', 'volume']].round(2)


if __name__ == "__main__":
    # Generate both types of data
    volatile_df = generate_volatile_market_data(2000, volatility=0.025)
    trending_df = generate_trending_data(2000, trend_strength=0.002)
    
    volatile_df.to_csv('data/volatile_market_data.csv', index=False)
    trending_df.to_csv('data/trending_market_data.csv', index=False)
    
    print(f"Generated volatile data: {len(volatile_df)} records")
    print(f"Generated trending data: {len(trending_df)} records")
    print("\nVolatile data sample:")
    print(volatile_df.head())
