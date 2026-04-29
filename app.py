import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io

from engine import SMACrossover, Backtester, PerformanceMetrics


# Page configuration
st.set_page_config(
    page_title="Quant Dashboard - Trading Strategy Backtester",
    page_icon="📈",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2e4053;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #7f8c8d;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">📈 Quant Dashboard</p>', unsafe_allow_html=True)
st.markdown("Risk-free trading strategy backtesting with historical data")

# Sidebar for parameters
st.sidebar.header("Strategy Parameters")

# Moving average parameters
short_window = st.sidebar.slider(
    "Short SMA Window",
    min_value=5,
    max_value=50,
    value=10,
    step=1,
    help="Period for short-term moving average"
)

long_window = st.sidebar.slider(
    "Long SMA Window",
    min_value=10,
    max_value=200,
    value=30,
    step=1,
    help="Period for long-term moving average"
)

# Risk parameters
st.sidebar.header("Risk Parameters")

slippage = st.sidebar.slider(
    "Slippage (%)",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.01,
    help="Slippage per trade as percentage"
)

transaction_cost = st.sidebar.slider(
    "Transaction Cost (%)",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.01,
    help="Transaction cost per trade as percentage"
)

initial_capital = st.sidebar.number_input(
    "Initial Capital ($)",
    min_value=1000,
    max_value=10000000,
    value=100000,
    step=1000,
    help="Starting capital for backtest"
)

# Data upload section
st.header("Data Ingestion")

uploaded_file = st.file_uploader(
    "Upload OHLCV CSV Data",
    type=['csv'],
    help="Upload a CSV file with columns: date, open, high, low, close, volume"
)

# Sample data option
st.info("📁 Sample data files are available in the /data directory. You can also upload your own CSV file.")

# Data generation buttons
col_data1, col_data2, col_data3 = st.columns(3)

with col_data1:
    if st.button("📊 Load Sample Data"):
        try:
            sample_data = pd.read_csv("data/sample_data.csv")
            sample_data['date'] = pd.to_datetime(sample_data['date'])
            sample_data.set_index('date', inplace=True)
            st.session_state.data = sample_data
            st.success(f"Sample data loaded: {len(sample_data)} records")
        except FileNotFoundError:
            st.error("Sample data not found")

with col_data2:
    if st.button("📈 Load Volatile Data (More Signals)"):
        try:
            # Generate on-the-fly if file doesn't exist
            from data.volatile_data_generator import generate_volatile_market_data
            volatile_data = generate_volatile_market_data(2000, volatility=0.025)
            volatile_data['date'] = pd.to_datetime(volatile_data['date'])
            volatile_data.set_index('date', inplace=True)
            st.session_state.data = volatile_data
            st.success(f"Volatile data loaded: {len(volatile_data)} records (High volatility = more signals)")
        except Exception as e:
            st.error(f"Error: {e}")

with col_data3:
    if st.button("🔄 Load Trending Data (Alternating)"):
        try:
            from data.volatile_data_generator import generate_trending_data
            trending_data = generate_trending_data(2000, trend_strength=0.002)
            trending_data['date'] = pd.to_datetime(trending_data['date'])
            trending_data.set_index('date', inplace=True)
            st.session_state.data = trending_data
            st.success(f"Trending data loaded: {len(trending_data)} records (Trend cycles = frequent crossovers)")
        except Exception as e:
            st.error(f"Error: {e}")

# Initialize session state
if 'data' not in st.session_state:
    st.session_state.data = None
if 'backtest_results' not in st.session_state:
    st.session_state.backtest_results = None
if 'trade_log' not in st.session_state:
    st.session_state.trade_log = None
if 'metrics' not in st.session_state:
    st.session_state.metrics = None

# Process uploaded data
if uploaded_file is not None:
    try:
        data = pd.read_csv(uploaded_file)
        
        # Standardize column names
        data.columns = data.columns.str.lower()
        
        # Check for required columns
        required_cols = ['open', 'high', 'low', 'close']
        missing_cols = [col for col in required_cols if col not in data.columns]
        
        if missing_cols:
            st.error(f"Missing required columns: {missing_cols}")
        else:
            # Process date column if present
            if 'date' in data.columns:
                data['date'] = pd.to_datetime(data['date'])
                data.set_index('date', inplace=True)
            
            st.session_state.data = data
            st.success("Data uploaded successfully!")
            st.dataframe(data.head())
            
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")

# Run backtest button
if st.session_state.data is not None:
    st.header("Backtest Execution")
    
    if st.button("Run Backtest", type="primary"):
        with st.spinner("Running backtest..."):
            # Initialize strategy
            strategy = SMACrossover(short_window=short_window, long_window=long_window)
            
            # Generate signals
            data_with_signals = strategy.generate_signals(st.session_state.data)
            data_with_positions = strategy.get_positions(data_with_signals)
            
            # Initialize backtester
            backtester = Backtester(
                initial_capital=initial_capital,
                slippage=slippage / 100,
                transaction_cost=transaction_cost / 100
            )
            
            # Run backtest
            equity_curve, trade_log = backtester.run_backtest(data_with_positions)
            
            # Debug info
            st.write(f"Data points: {len(data_with_positions)}")
            st.write(f"Signals generated: {data_with_signals['signal'].sum()}")
            st.write(f"Trades executed: {len(trade_log)}")
            
            # Calculate metrics
            metrics = PerformanceMetrics.calculate_all_metrics(
                equity_curve,
                trade_log,
                risk_free_rate=0.0
            )
            
            # Store results in session state
            st.session_state.backtest_results = equity_curve
            st.session_state.trade_log = trade_log
            st.session_state.metrics = metrics
            
            st.success("Backtest completed successfully!")

# Display results
if st.session_state.backtest_results is not None:
    st.header("Performance Metrics")
    
    metrics = st.session_state.metrics
    
    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Return", f"{metrics['total_return']:.2%}")
        st.metric("CAGR", f"{metrics['cagr']:.2%}")
    
    with col2:
        st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
        st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2%}")
    
    with col3:
        st.metric("Win Rate", f"{metrics['win_rate']:.2%}")
        st.metric("Total Trades", f"{metrics['total_trades']}")
    
    with col4:
        st.metric("Avg Win", f"{metrics['avg_win']:.2%}")
        st.metric("Avg Loss", f"{metrics['avg_loss']:.2%}")
    
    # Additional metrics
    col5, col6 = st.columns(2)
    with col5:
        st.metric("Winning Trades", f"{metrics['winning_trades']}")
        st.metric("Losing Trades", f"{metrics['losing_trades']}")
    
    with col6:
        st.metric("Profit Factor", f"{metrics['profit_factor']:.2f}")
        st.metric("Max DD Duration", f"{metrics['max_drawdown_duration']} periods")
    
    # Equity Curve Chart
    st.header("Equity Curve")
    
    equity_curve = st.session_state.backtest_results
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=('Equity Curve', 'Drawdown')
    )
    
    # Equity curve
    fig.add_trace(
        go.Scatter(
            x=equity_curve.index,
            y=equity_curve['equity'],
            name='Equity',
            line=dict(color='#1f77b4', width=2)
        ),
        row=1, col=1
    )
    
    # Drawdown
    fig.add_trace(
        go.Scatter(
            x=equity_curve.index,
            y=equity_curve['drawdown'] * 100,
            name='Drawdown',
            fill='tozeroy',
            line=dict(color='#e74c3c', width=1)
        ),
        row=2, col=1
    )
    
    fig.update_layout(
        height=600,
        showlegend=True,
        hovermode='x unified'
    )
    
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Equity ($)", row=1, col=1)
    fig.update_yaxes(title_text="Drawdown (%)", row=2, col=1)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Price Chart with SMAs and Trade Markers
    st.header("Price & Moving Averages with Trade Signals")

    data_with_signals = SMACrossover(short_window, long_window).generate_signals(st.session_state.data)

    fig2 = go.Figure()

    # Price line
    fig2.add_trace(
        go.Scatter(
            x=data_with_signals.index,
            y=data_with_signals['close'],
            name='Close Price',
            line=dict(color='#2c3e50', width=1),
            opacity=0.7
        )
    )

    # SMA lines
    fig2.add_trace(
        go.Scatter(
            x=data_with_signals.index,
            y=data_with_signals['sma_short'],
            name=f'SMA {short_window}',
            line=dict(color='#27ae60', width=1.5)
        )
    )

    fig2.add_trace(
        go.Scatter(
            x=data_with_signals.index,
            y=data_with_signals['sma_long'],
            name=f'SMA {long_window}',
            line=dict(color='#e67e22', width=1.5)
        )
    )

    # Add trade entry/exit markers
    trade_log = st.session_state.trade_log
    if len(trade_log) > 0:
        # Entry markers (green triangles up)
        fig2.add_trace(
            go.Scatter(
                x=trade_log['entry_date'],
                y=trade_log['entry_price'],
                mode='markers',
                marker=dict(symbol='triangle-up', size=12, color='green'),
                name='Buy Signal',
                hovertemplate='Entry: %{x}<br>Price: $%{y:.2f}<extra></extra>'
            )
        )

        # Exit markers (red triangles down)
        fig2.add_trace(
            go.Scatter(
                x=trade_log['exit_date'],
                y=trade_log['exit_price'],
                mode='markers',
                marker=dict(symbol='triangle-down', size=12, color='red'),
                name='Sell Signal',
                hovertemplate='Exit: %{x}<br>Price: $%{y:.2f}<br>PnL: %{customdata:,.2f}<extra></extra>',
                customdata=trade_log['pnl_dollars']
            )
        )

        # Signal arrows on the signal line
        signal_data = data_with_signals[data_with_signals['signal'] != 0].copy()
        buy_signals = signal_data[signal_data['signal'] == 1]
        sell_signals = signal_data[signal_data['signal'] == -1]

        if len(buy_signals) > 0:
            fig2.add_trace(
                go.Scatter(
                    x=buy_signals.index,
                    y=buy_signals['close'] * 0.98,
                    mode='markers',
                    marker=dict(symbol='arrow-up', size=15, color='green', opacity=0.6),
                    name='Crossover (Buy)',
                    showlegend=False
                )
            )

        if len(sell_signals) > 0:
            fig2.add_trace(
                go.Scatter(
                    x=sell_signals.index,
                    y=sell_signals['close'] * 1.02,
                    mode='markers',
                    marker=dict(symbol='arrow-down', size=15, color='red', opacity=0.6),
                    name='Crossunder (Sell)',
                    showlegend=False
                )
            )

    fig2.update_layout(
        title="Price with Moving Averages & Trade Signals",
        xaxis_title="Date",
        yaxis_title="Price",
        height=500,
        hovermode='x unified'
    )

    st.plotly_chart(fig2, use_container_width=True)
    
    # Trade Log Section
    st.header("Trade Log & Analysis")

    trade_log = st.session_state.trade_log

    if len(trade_log) > 0:
        # Trade Statistics Cards
        st.subheader("Trade Statistics")

        total_pnl = trade_log['pnl_dollars'].sum()
        avg_trade_pnl = trade_log['pnl_dollars'].mean()
        max_winner = trade_log['pnl_dollars'].max()
        max_loser = trade_log['pnl_dollars'].min()
        avg_duration = trade_log['duration'].mean()

        col_t1, col_t2, col_t3, col_t4 = st.columns(4)
        with col_t1:
            st.metric("Total PnL", f"${total_pnl:,.2f}", delta=f"{total_pnl/initial_capital*100:.1f}%")
        with col_t2:
            st.metric("Avg Trade PnL", f"${avg_trade_pnl:,.2f}")
        with col_t3:
            st.metric("Best Trade", f"${max_winner:,.2f}")
        with col_t4:
            st.metric("Avg Duration", f"{avg_duration:.1f} days")

        # PnL Distribution Chart
        st.subheader("Trade PnL Distribution")
        fig_pnl = go.Figure()

        colors = ['green' if x > 0 else 'red' for x in trade_log['pnl_dollars']]
        fig_pnl.add_trace(go.Bar(
            x=list(range(len(trade_log))),
            y=trade_log['pnl_dollars'],
            marker_color=colors,
            name='Trade PnL'
        ))
        fig_pnl.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_pnl.update_layout(
            title="Individual Trade PnL",
            xaxis_title="Trade Number",
            yaxis_title="PnL ($)",
            height=300,
            showlegend=False
        )
        st.plotly_chart(fig_pnl, use_container_width=True)

        # Cumulative PnL Chart
        st.subheader("Cumulative PnL")
        trade_log['cumulative_pnl'] = trade_log['pnl_dollars'].cumsum()

        fig_cum = go.Figure()
        fig_cum.add_trace(go.Scatter(
            x=list(range(len(trade_log))),
            y=trade_log['cumulative_pnl'],
            fill='tozeroy',
            line=dict(color='#1f77b4', width=2),
            name='Cumulative PnL'
        ))
        fig_cum.update_layout(
            title="Cumulative Profit & Loss",
            xaxis_title="Trade Number",
            yaxis_title="Cumulative PnL ($)",
            height=300
        )
        st.plotly_chart(fig_cum, use_container_width=True)

        # Trade Log Table with enhanced formatting
        st.subheader("Detailed Trade Log")

        # Format the trade log for display
        display_log = trade_log.copy()
        display_log['entry_date'] = pd.to_datetime(display_log['entry_date']).dt.strftime('%Y-%m-%d')
        display_log['exit_date'] = pd.to_datetime(display_log['exit_date']).dt.strftime('%Y-%m-%d')
        display_log['return'] = display_log['return'].apply(lambda x: f"{x:.2%}")
        display_log['pnl_dollars'] = display_log['pnl_dollars'].apply(lambda x: f"${x:,.2f}")
        display_log['entry_price'] = display_log['entry_price'].apply(lambda x: f"${x:.2f}")
        display_log['exit_price'] = display_log['exit_price'].apply(lambda x: f"${x:.2f}")
        display_log['shares'] = display_log['shares'].apply(lambda x: f"{x:,.0f}")

        st.dataframe(display_log, use_container_width=True)

        # Export functionality
        st.subheader("Export Results")

        col_e1, col_e2 = st.columns(2)

        with col_e1:
            csv_trade = trade_log.to_csv(index=False)
            st.download_button(
                label="Download Trade Log (CSV)",
                data=csv_trade,
                file_name='trade_log.csv',
                mime='text/csv'
            )

        with col_e2:
            csv_equity = equity_curve.to_csv()
            st.download_button(
                label="Download Equity Curve (CSV)",
                data=csv_equity,
                file_name='equity_curve.csv',
                mime='text/csv'
            )
    else:
        st.info("No trades were executed during the backtest period.")

# Footer
st.markdown("---")
st.markdown("""
**Built with:** Streamlit, Pandas, NumPy, Plotly  
**Architecture:** Modular design for easy strategy expansion
""")
