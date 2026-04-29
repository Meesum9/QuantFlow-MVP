import pandas as pd
import numpy as np
from typing import Tuple, List


class Backtester:
    """
    Backtesting engine with slippage and transaction cost modeling.
    """
    
    def __init__(self, initial_capital: float = 100000.0, 
                 slippage: float = 0.0, 
                 transaction_cost: float = 0.0):
        """
        Initialize backtester.
        
        Args:
            initial_capital: Starting capital for the backtest
            slippage: Slippage per trade as a percentage (e.g., 0.001 for 0.1%)
            transaction_cost: Transaction cost per trade as a percentage
        """
        self.initial_capital = initial_capital
        self.slippage = slippage
        self.transaction_cost = transaction_cost
        
    def run_backtest(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Run vectorized backtest on price data with positions.

        Args:
            data: DataFrame with OHLCV data and 'position' column

        Returns:
            Tuple of (equity_curve DataFrame, trade_log DataFrame)
        """
        df = data.copy()
        prices = df['close'].values
        positions = df['position'].values
        index = df.index

        n = len(df)
        cash = np.zeros(n)
        holdings = np.zeros(n)
        shares = np.zeros(n)
        trades = []

        current_cash = self.initial_capital
        cash[0] = current_cash

        current_pos = 0
        entry_price = 0.0
        entry_idx = 0
        entry_date = None
        current_shares = 0.0

        for i in range(n):
            price = prices[i]
            position = positions[i]

            buy_price = price * (1 + self.slippage)
            sell_price = price * (1 - self.slippage)

            if position == 1 and current_pos == 0:
                # Entry
                entry_price = buy_price
                entry_idx = i
                entry_date = index[i]
                current_shares = current_cash / buy_price * (1 - self.transaction_cost)
                current_pos = 1
                cash[i] = 0.0
                holdings[i] = current_shares * price
                shares[i] = current_shares

            elif position == 0 and current_pos == 1:
                # Exit
                exit_price = sell_price
                proceeds = current_shares * exit_price * (1 - self.transaction_cost)
                trade_return = (exit_price - entry_price) / entry_price
                pnl_dollars = proceeds - (current_shares * entry_price)

                trades.append({
                    'entry_date': entry_date,
                    'exit_date': index[i],
                    'entry_price': entry_price,
                    'exit_price': exit_price,
                    'shares': current_shares,
                    'return': trade_return,
                    'pnl_dollars': pnl_dollars,
                    'duration': i - entry_idx
                })

                current_pos = 0
                current_cash = proceeds
                cash[i] = proceeds
                holdings[i] = 0.0
                shares[i] = 0.0
                current_shares = 0.0

            elif current_pos == 1:
                # Hold
                holdings[i] = current_shares * price
                cash[i] = 0.0
                shares[i] = current_shares
            else:
                # Flat
                cash[i] = current_cash
                holdings[i] = 0.0
                shares[i] = 0.0

        # Vectorized equity and returns calculation
        equity = cash + holdings
        returns = np.zeros(n)
        # Avoid division by zero by masking zero equity values
        equity_prev = equity[:-1]
        mask = equity_prev > 0
        returns[1:][mask] = np.diff(equity)[mask] / equity_prev[mask]

        # Build equity curve DataFrame
        equity_curve = pd.DataFrame({
            'equity': equity,
            'returns': returns,
            'cash': cash,
            'holdings': holdings,
            'shares': shares
        }, index=index)

        # Calculate drawdown
        equity_curve['peak'] = equity_curve['equity'].cummax()
        equity_curve['drawdown'] = (equity_curve['equity'] - equity_curve['peak']) / equity_curve['peak']

        # Create trade log
        trade_log = pd.DataFrame(trades) if trades else pd.DataFrame(
            columns=['entry_date', 'exit_date', 'entry_price', 'exit_price', 'shares', 'return', 'pnl_dollars', 'duration']
        )

        return equity_curve, trade_log
