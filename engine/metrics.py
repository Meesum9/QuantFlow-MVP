import pandas as pd
import numpy as np
from typing import Dict


class PerformanceMetrics:
    """
    Calculate performance metrics for backtest results.
    """
    
    @staticmethod
    def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, 
                               periods_per_year: int = 252) -> float:
        """
        Calculate Sharpe Ratio.
        
        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate (default: 0.0)
            periods_per_year: Number of trading periods per year (default: 252 for daily)
            
        Returns:
            Sharpe Ratio
        """
        if len(returns) == 0 or returns.std() == 0:
            return 0.0
        
        excess_returns = returns - (risk_free_rate / periods_per_year)
        sharpe = excess_returns.mean() / returns.std() * np.sqrt(periods_per_year)
        
        return sharpe
    
    @staticmethod
    def calculate_max_drawdown(equity: pd.Series) -> Dict[str, float]:
        """
        Calculate Maximum Drawdown and related metrics.
        
        Args:
            equity: Series of equity values
            
        Returns:
            Dictionary with max_drawdown, max_drawdown_duration, and recovery_time
        """
        if len(equity) == 0:
            return {'max_drawdown': 0.0, 'max_drawdown_duration': 0, 'recovery_time': 0}
        
        # Calculate running maximum
        running_max = equity.cummax()
        
        # Calculate drawdown
        drawdown = (equity - running_max) / running_max
        
        # Maximum drawdown
        max_drawdown = drawdown.min()
        
        # Find drawdown duration
        drawdown_periods = (drawdown < 0).astype(int)
        drawdown_duration = 0
        max_drawdown_duration = 0
        
        for val in drawdown_periods:
            if val == 1:
                drawdown_duration += 1
                max_drawdown_duration = max(max_drawdown_duration, drawdown_duration)
            else:
                drawdown_duration = 0
        
        return {
            'max_drawdown': abs(max_drawdown),
            'max_drawdown_duration': max_drawdown_duration
        }
    
    @staticmethod
    def calculate_win_rate(trade_log: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate Win Rate and related trade statistics.
        
        Args:
            trade_log: DataFrame with trade information
            
        Returns:
            Dictionary with win_rate, total_trades, winning_trades, losing_trades
        """
        if len(trade_log) == 0:
            return {
                'win_rate': 0.0,
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0
            }
        
        total_trades = len(trade_log)
        winning_trades = len(trade_log[trade_log['return'] > 0])
        losing_trades = len(trade_log[trade_log['return'] < 0])
        
        win_rate = winning_trades / total_trades if total_trades > 0 else 0.0
        
        # Calculate average win and loss
        wins = trade_log[trade_log['return'] > 0]['return']
        losses = trade_log[trade_log['return'] < 0]['return']
        
        avg_win = wins.mean() if len(wins) > 0 else 0.0
        avg_loss = losses.mean() if len(losses) > 0 else 0.0
        
        # Calculate profit factor
        total_profit = wins.sum() if len(wins) > 0 else 0.0
        total_loss = abs(losses.sum()) if len(losses) > 0 else 0.0
        profit_factor = total_profit / total_loss if total_loss > 0 else 0.0
        
        return {
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor
        }
    
    @staticmethod
    def calculate_total_return(equity: pd.Series) -> float:
        """
        Calculate total return over the backtest period.
        
        Args:
            equity: Series of equity values
            
        Returns:
            Total return as a percentage
        """
        if len(equity) == 0:
            return 0.0
        
        initial = equity.iloc[0]
        final = equity.iloc[-1]
        
        if initial == 0:
            return 0.0
        
        return (final - initial) / initial
    
    @staticmethod
    def calculate_cagr(equity: pd.Series, periods_per_year: int = 252) -> float:
        """
        Calculate Compound Annual Growth Rate (CAGR).
        
        Args:
            equity: Series of equity values
            periods_per_year: Number of trading periods per year
            
        Returns:
            CAGR as a percentage
        """
        if len(equity) < 2:
            return 0.0
        
        initial = equity.iloc[0]
        final = equity.iloc[-1]
        n_periods = len(equity)
        
        if initial <= 0 or final <= 0:
            return 0.0
        
        years = n_periods / periods_per_year
        cagr = (final / initial) ** (1 / years) - 1
        
        return cagr
    
    @staticmethod
    def calculate_all_metrics(equity_curve: pd.DataFrame, 
                              trade_log: pd.DataFrame,
                              risk_free_rate: float = 0.0) -> Dict[str, float]:
        """
        Calculate all performance metrics.
        
        Args:
            equity_curve: DataFrame with equity and returns columns
            trade_log: DataFrame with trade information
            risk_free_rate: Annual risk-free rate
            
        Returns:
            Dictionary with all calculated metrics
        """
        metrics = {}
        
        # Basic return metrics
        metrics['total_return'] = PerformanceMetrics.calculate_total_return(equity_curve['equity'])
        metrics['cagr'] = PerformanceMetrics.calculate_cagr(equity_curve['equity'])
        
        # Risk-adjusted metrics
        metrics['sharpe_ratio'] = PerformanceMetrics.calculate_sharpe_ratio(
            equity_curve['returns'], risk_free_rate
        )
        
        # Drawdown metrics
        drawdown_metrics = PerformanceMetrics.calculate_max_drawdown(equity_curve['equity'])
        metrics['max_drawdown'] = drawdown_metrics['max_drawdown']
        metrics['max_drawdown_duration'] = drawdown_metrics['max_drawdown_duration']
        
        # Trade statistics
        trade_metrics = PerformanceMetrics.calculate_win_rate(trade_log)
        metrics.update(trade_metrics)
        
        return metrics
