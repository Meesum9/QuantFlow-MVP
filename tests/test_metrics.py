import pytest
import pandas as pd
import numpy as np
from engine.metrics import PerformanceMetrics


def test_calculate_sharpe_ratio():
    """Test Sharpe Ratio calculation."""
    returns = pd.Series([0.01, 0.02, -0.01, 0.03, 0.01])
    sharpe = PerformanceMetrics.calculate_sharpe_ratio(returns, risk_free_rate=0.0)
    
    assert isinstance(sharpe, float)
    assert sharpe > 0  # Positive returns should give positive Sharpe


def test_calculate_sharpe_ratio_zero_std():
    """Test Sharpe Ratio with zero standard deviation."""
    returns = pd.Series([0.01, 0.01, 0.01, 0.01])
    sharpe = PerformanceMetrics.calculate_sharpe_ratio(returns)
    
    assert sharpe == 0.0


def test_calculate_max_drawdown():
    """Test Maximum Drawdown calculation."""
    equity = pd.Series([100, 110, 105, 95, 90, 100, 115])
    drawdown_metrics = PerformanceMetrics.calculate_max_drawdown(equity)
    
    assert 'max_drawdown' in drawdown_metrics
    assert drawdown_metrics['max_drawdown'] > 0
    assert drawdown_metrics['max_drawdown'] <= 1.0


def test_calculate_max_drawdown_empty():
    """Test Maximum Drawdown with empty series."""
    equity = pd.Series([])
    drawdown_metrics = PerformanceMetrics.calculate_max_drawdown(equity)
    
    assert drawdown_metrics['max_drawdown'] == 0.0


def test_calculate_win_rate():
    """Test Win Rate calculation."""
    trade_log = pd.DataFrame({
        'return': [0.05, -0.02, 0.03, -0.01, 0.04]
    })
    
    metrics = PerformanceMetrics.calculate_win_rate(trade_log)
    
    assert metrics['total_trades'] == 5
    assert metrics['winning_trades'] == 3
    assert metrics['losing_trades'] == 2
    assert metrics['win_rate'] == 0.6


def test_calculate_win_rate_empty():
    """Test Win Rate with empty trade log."""
    trade_log = pd.DataFrame({'return': []})
    metrics = PerformanceMetrics.calculate_win_rate(trade_log)
    
    assert metrics['win_rate'] == 0.0
    assert metrics['total_trades'] == 0


def test_calculate_total_return():
    """Test Total Return calculation."""
    equity = pd.Series([100, 110, 120, 130])
    total_return = PerformanceMetrics.calculate_total_return(equity)
    
    assert total_return == 0.3  # (130 - 100) / 100


def test_calculate_cagr():
    """Test CAGR calculation."""
    equity = pd.Series([100, 110, 121, 133.1])  # 10% growth each period
    cagr = PerformanceMetrics.calculate_cagr(equity, periods_per_year=4)
    
    assert cagr > 0
    assert cagr < 1.0


def test_calculate_all_metrics():
    """Test comprehensive metrics calculation."""
    equity_curve = pd.DataFrame({
        'equity': [100, 110, 105, 115, 120],
        'returns': [0.0, 0.1, -0.045, 0.095, 0.043]
    })
    
    trade_log = pd.DataFrame({
        'return': [0.05, -0.02, 0.03]
    })
    
    metrics = PerformanceMetrics.calculate_all_metrics(equity_curve, trade_log)
    
    assert 'total_return' in metrics
    assert 'sharpe_ratio' in metrics
    assert 'max_drawdown' in metrics
    assert 'win_rate' in metrics
    assert 'total_trades' in metrics
