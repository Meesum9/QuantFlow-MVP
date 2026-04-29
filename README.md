# 📈 Quant Dashboard - Trading Strategy Backtester

A risk-free, web-based environment for validating trading hypotheses against historical data without the complexity of live broker integrations or manual spreadsheet errors.

## 🎯 Problem Solved

Quantitative researchers need a simple yet powerful tool to backtest trading strategies. Traditional solutions often require complex broker integrations, expensive subscriptions, or error-prone manual spreadsheet calculations. Quant Dashboard provides a clean, modular, and performant alternative that runs entirely in your browser.

## ✨ Core Features

- **Data Ingestion**: Interactive CSV uploader for standard OHLCV market data
- **Strategy Engine**: Automated Moving Average Crossover signal generation
- **Risk Modeling**: User-input fields for slippage and transaction costs
- **Performance Metrics**: Calculation of Sharpe Ratio, Max Drawdown, and Win Rate
- **Equity Curve**: Dynamic Plotly charts to visualize capital growth vs. price
- **Trade Log**: Detailed breakdown of every entry, exit, and trade duration
- **Parameter Tuning**: Real-time sliders to adjust moving average windows
- **Export Functionality**: Capability to download backtest results as CSV
- **Vectorized Logic**: High-performance Pandas/NumPy processing for speed
- **Modular Design**: Decoupled architecture for easy strategy expansion

## 🏗️ Architecture

```
quant-dashboard/
├── app.py              # Main Streamlit entry point
├── engine/
│   ├── __init__.py
│   ├── strategy.py     # SMA Crossover logic
│   ├── backtest.py     # Slippage & Equity curve logic
│   └── metrics.py      # Sharpe, Drawdown, etc.
├── data/               # Sample CSVs for users to test
├── tests/              # Basic unit tests for math accuracy
└── README.md           # Setup guide
```

<img width="3360" height="1810" alt="image" src="https://github.com/user-attachments/assets/7396ad8c-977e-4699-8d9e-f17e76a45ec0" />






## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd quant-dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

4. Open your browser to `http://localhost:8501`

## 📊 Usage Guide

### 1. Upload Data

Upload a CSV file with OHLCV (Open, High, Low, Close, Volume) data. The file should have the following columns:
- `date` (optional, will be used as index if present)
- `open`
- `high`
- `low`
- `close`
- `volume`

Or click "Load Sample Data" to use the included sample dataset.

### 2. Configure Parameters

Use the sidebar to adjust:
- **Short SMA Window**: Period for short-term moving average (5-50)
- **Long SMA Window**: Period for long-term moving average (10-200)
- **Slippage**: Slippage per trade as percentage (0-1%)
- **Transaction Cost**: Transaction cost per trade as percentage (0-1%)
- **Initial Capital**: Starting capital for backtest ($1,000 - $10,000,000)

### 3. Run Backtest

Click "Run Backtest" to execute the strategy on your data. The system will:
- Generate SMA crossover signals
- Apply slippage and transaction costs
- Calculate equity curve
- Compute performance metrics

### 4. Analyze Results

View:
- **Performance Metrics**: Total Return, CAGR, Sharpe Ratio, Max Drawdown, Win Rate, etc.
- **Equity Curve**: Interactive chart showing capital growth over time
- **Price Chart**: Price data with moving averages overlay
- **Trade Log**: Detailed breakdown of all trades

### 5. Export Results

Download:
- Trade Log as CSV
- Equity Curve as CSV

## 🔧 Extending the Dashboard

### Adding New Strategies

The modular design makes it easy to add new strategies:

1. Create a new strategy class in `engine/strategy.py`:
```python
class MyStrategy:
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
    
    def generate_signals(self, data):
        # Your signal generation logic
        return data_with_signals
```

2. Update `engine/__init__.py` to export your new strategy
3. Add UI controls in `app.py` for your strategy parameters

### Adding New Metrics

Add new performance metrics in `engine/metrics.py`:

```python
@staticmethod
def calculate_my_metric(data):
    # Your calculation logic
    return metric_value
```

## 🧪 Testing

Run the unit tests to verify mathematical accuracy:

```bash
pytest tests/
```

Tests cover:
- Sharpe Ratio calculation
- Maximum Drawdown calculation
- Win Rate calculation
- SMA Crossover signal generation
- Position management

## 📈 Performance Metrics Explained

- **Total Return**: Overall percentage return of the strategy
- **CAGR**: Compound Annual Growth Rate
- **Sharpe Ratio**: Risk-adjusted return (higher is better)
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Ratio of total profits to total losses
- **Avg Win/Loss**: Average return per winning/losing trade

## 🛠️ Technology Stack

- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Plotly**: Interactive visualization
- **pytest**: Unit testing

## 📝 Data Format

Your CSV file should follow this format:

```csv
date,open,high,low,close,volume
2023-01-01,100.0,102.5,99.5,101.2,1000000
2023-01-02,101.2,103.0,100.8,102.5,1200000
...
```

## ⚠️ Limitations

- This is a backtesting tool only - no live trading capabilities
- Assumes simple market orders (no limit/stop orders)
- Does not account for position sizing beyond full capital deployment
- Historical data quality affects backtest accuracy

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional strategy types (RSI, MACD, Bollinger Bands)
- Multi-asset portfolio support
- Advanced position sizing algorithms
- Walk-forward analysis
- Monte Carlo simulations

## 📄 License

This project is provided as-is for educational and research purposes.

## 🙏 Acknowledgments

Built with modern Python data science tools to make quantitative strategy testing accessible to everyone.
