import pytest
import pandas as pd
import numpy as np
from engine.strategy import SMACrossover


def test_sma_crossover_initialization():
    """Test SMA Crossover initialization."""
    strategy = SMACrossover(short_window=10, long_window=30)
    
    assert strategy.short_window == 10
    assert strategy.long_window == 30


def test_generate_signals():
    """Test signal generation."""
    # Create sample data
    data = pd.DataFrame({
        'close': [100, 101, 102, 103, 104, 105, 106, 107, 108, 109,
                  110, 111, 112, 113, 114, 115, 116, 117, 118, 119]
    })
    
    strategy = SMACrossover(short_window=5, long_window=10)
    result = strategy.generate_signals(data)
    
    assert 'sma_short' in result.columns
    assert 'sma_long' in result.columns
    assert 'signal' in result.columns
    assert len(result) == len(data)


def test_generate_signals_crossover():
    """Test crossover signal detection."""
    # Create data with clear crossover
    data = pd.DataFrame({
        'close': [100] * 10 + [110] * 10  # Price jump should trigger crossover
    })
    
    strategy = SMACrossover(short_window=5, long_window=10)
    result = strategy.generate_signals(data)
    
    # Should have at least one signal
    assert result['signal'].sum() != 0 or result['signal'].nunique() > 1


def test_get_positions():
    """Test position calculation from signals."""
    data = pd.DataFrame({
        'close': [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
        'signal': [0, 1, 0, 0, 0, -1, 0, 1, 0, 0]
    })
    
    strategy = SMACrossover(short_window=5, long_window=10)
    result = strategy.get_positions(data)
    
    assert 'position' in result.columns
    assert result['position'].isin([0, 1]).all()  # Only 0 or 1 positions


def test_get_positions_buy_signal():
    """Test that buy signal sets position to 1."""
    data = pd.DataFrame({
        'close': [100, 101, 102],
        'signal': [1, 0, 0]
    })
    
    strategy = SMACrossover(short_window=5, long_window=10)
    result = strategy.get_positions(data)
    
    assert result['position'].iloc[0] == 1


def test_get_positions_sell_signal():
    """Test that sell signal sets position to 0."""
    data = pd.DataFrame({
        'close': [100, 101, 102],
        'signal': [0, -1, 0]
    })
    
    strategy = SMACrossover(short_window=5, long_window=10)
    result = strategy.get_positions(data)
    
    assert result['position'].iloc[1] == 0
