import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from scipy.optimize import minimize
from scipy.stats import norm
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# PAGE CONFIG & STYLING
# ============================================================================
st.set_page_config(
    page_title="Avellaneda-Stoikov Market Making Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium look
st.markdown("""
<style>
    * {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .main {
        padding: 2rem;
        background: linear-gradient(135deg, #0f0f1e 0%, #1a1a2e 100%);
        color: #e0e0e0;
    }
    
    .stMetric {
        background: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #00d4ff;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 10px 20px;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #00d4ff;
        color: #0f0f1e;
    }
    
    h1, h2, h3 {
        color: #00d4ff;
        font-weight: 700;
    }
    
    .info-box {
        background: rgba(0, 212, 255, 0.1);
        border-left: 4px solid #00d4ff;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    .success-box {
        background: rgba(34, 197, 94, 0.1);
        border-left: 4px solid #22c55e;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    .warning-box {
        background: rgba(245, 158, 11, 0.1);
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# AVELLANEDA-STOIKOV MODEL
# ============================================================================

class AvellanedaStoikov:
    """Avellaneda-Stoikov Market Making Model"""
    
    def __init__(self, T, gamma, A, k, sigma):
        """
        Initialize AS model parameters
        T: Time horizon (in years)
        gamma: Risk aversion coefficient
        A: Order arrival intensity parameter
        k: Order intensity decay parameter
        sigma: Volatility
        """
        self.T = T
        self.gamma = gamma
        self.A = A
        self.k = k
        self.sigma = sigma
        
    def optimal_spread(self, t, q, sigma):
        """Calculate optimal spread"""
        tau = self.T - t
        if tau <= 0:
            return 0
        return (2 / self.gamma) * np.log(1 + self.gamma / self.k) + \
               (self.gamma * sigma**2 * tau) / 2
    
    def optimal_reservation_price(self, S, t, q, sigma):
        """Calculate reservation price (midprice adjustment for inventory)"""
        tau = self.T - t
        if tau <= 0:
            return S
        return S - q * self.gamma * sigma**2 * tau
    
    def compute_spreads(self, S, t, q, sigma):
        """Compute bid and ask spreads"""
        spread = self.optimal_spread(t, q, sigma)
        r_opt = self.optimal_reservation_price(S, t, q, sigma)
        
        bid = r_opt - spread / 2
        ask = r_opt + spread / 2
        
        return bid, ask, spread

class MLECalibrator:
    """MLE-based calibration for order arrival intensity"""
    
    def __init__(self, prices, bid_ask_spread):
        self.prices = prices
        self.bid_ask_spread = bid_ask_spread
        self.returns = np.diff(np.log(prices))
        self.sigma = np.std(self.returns) * np.sqrt(252)  # Annualized
        
    def likelihood(self, params):
        """Negative log-likelihood for optimization"""
        A, k = params
        if A <= 0 or k <= 0:
            return 1e10
        
        # Exponential decay intensity model
        intensity = A * np.exp(-k * self.bid_ask_spread)
        
        if intensity <= 0:
            return 1e10
        
        # Poisson-like likelihood
        lambda_param = intensity * len(self.prices)
        observed_events = len(self.prices[1:][np.abs(np.diff(self.prices)) > 
                                              self.bid_ask_spread.mean() * 0.5])
        
        if observed_events == 0:
            return 1e10
        
        nll = -observed_events * np.log(lambda_param) + lambda_param
        return nll
    
    def calibrate(self):
        """Perform MLE calibration"""
        x0 = [1.0, 1.0]
        bounds = [(0.01, 100), (0.01, 100)]
        
        result = minimize(self.likelihood, x0, bounds=bounds, method='L-BFGS-B')
        
        return {
            'A': result.x[0],
            'k': result.x[1],
            'sigma': self.sigma,
            'likelihood': -result.fun,
            'success': result.success
        }

class BacktestEngine:
    """Backtesting engine for market making strategy"""
    
    def __init__(self, prices, returns, timestamps, model, A, k, gamma):
        self.prices = prices
        self.returns = returns
        self.timestamps = timestamps
        self.model = model
        self.A = A
        self.k = k
        self.gamma = gamma
        self.trades = []
        self.inventory = []
        self.pnl = []
        self.cash = []
        
    def run(self, initial_capital=100000, inventory_limit=1000):
        """Run backtest"""
        position = 0
        cash_balance = initial_capital
        total_pnl = 0
        cash_positions = []
        
        for i in range(1, len(self.prices) - 1):
            S = self.prices[i]
            t = i / len(self.prices)  # Normalized time
            
            sigma = self.model.sigma
            bid, ask, spread = self.model.compute_spreads(S, t, position, sigma)
            
            # Order arrival model
            bid_intensity = self.A * np.exp(-self.k * (S - bid))
            ask_intensity = self.A * np.exp(-self.k * (ask - S))
            
            # Stochastic order arrival
            np.random.seed(42 + i)
            if np.random.random() < bid_intensity * 0.001 and position < inventory_limit:
                # Buy order
                position += 1
                cash_balance -= bid
                total_pnl += bid - S
                self.trades.append({
                    'timestamp': self.timestamps[i],
                    'type': 'BUY',
                    'price': bid,
                    'position': position
                })
            
            if np.random.random() < ask_intensity * 0.001 and position > -inventory_limit:
                # Sell order
                position -= 1
                cash_balance += ask
                total_pnl += S - ask
                self.trades.append({
                    'timestamp': self.timestamps[i],
                    'type': 'SELL',
                    'price': ask,
                    'position': position
                })
            
            # Inventory cost (adverse selection)
            inventory_cost = 0.5 * self.gamma * (sigma**2) * (position**2)
            total_pnl -= inventory_cost
            
            self.inventory.append(position)
            self.cash.append(cash_balance)
            self.pnl.append(total_pnl)
            cash_positions.append(cash_balance + position * S)
        
        return {
            'final_position': position,
            'final_cash': cash_balance,
            'total_pnl': total_pnl,
            'final_portfolio_value': cash_balance + position * self.prices[-1],
            'trades': len(self.trades),
            'max_inventory': max(self.inventory) if self.inventory else 0,
            'min_inventory': min(self.inventory) if self.inventory else 0,
        }

# ============================================================================
# DATA FETCHING & PROCESSING
# ============================================================================

@st.cache_data
def fetch_market_data(ticker, days):
    """Fetch data from yfinance"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    data = yf.download(ticker, start=start_date, end=end_date, progress=False)
    return data

def prepare_intraday_data(data):
    """Prepare intraday data with bid-ask spreads"""
    prices = data['Close'].values
    volumes = data['Volume'].values
    
    # Estimate bid-ask spread from high-low and volume
    spreads = (data['High'] - data['Low']).values / data['Close'].values
    spreads = np.maximum(spreads, 0.0001)  # Minimum spread
    
    return prices, spreads

# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_price_chart(data):
    """1. Price with bollinger bands"""
    sma20 = data['Close'].rolling(window=20).mean()
    std20 = data['Close'].rolling(window=20).std()
    bb_upper = sma20 + (std20 * 2)
    bb_lower = sma20 - (std20 * 2)
    
    fig = go.Figure()
    fig.add_trace(go.Candlestick(x=data.index, open=data['Open'], high=data['High'],
                                  low=data['Low'], close=data['Close'], name='Price'))
    fig.add_trace(go.Scatter(x=data.index, y=sma20, name='SMA20', 
                             line=dict(color='blue', width=2)))
    fig.add_trace(go.Scatter(x=data.index, y=bb_upper, name='BB Upper',
                             line=dict(color='orange', dash='dash')))
    fig.add_trace(go.Scatter(x=data.index, y=bb_lower, name='BB Lower',
                             line=dict(color='orange', dash='dash'),
                             fill='tonexty', fillcolor='rgba(255,165,0,0.1)'))
    
    fig.update_layout(title='Price with Bollinger Bands', height=400,
                     template='plotly_dark', hovermode='x unified')
    return fig

def create_candlestick_chart(data, title='Candlestick Chart'):
    """2-11. Multiple candlestick charts with different periods"""
    fig = go.Figure(data=[go.Candlestick(
        x=data.index, open=data['Open'], high=data['High'],
        low=data['Low'], close=data['Close'])])
    
    fig.update_layout(title=title, height=400, template='plotly_dark')
    return fig

def create_volume_analysis(data):
    """12. Volume analysis"""
    colors = ['green' if data['Close'].iloc[i] >= data['Open'].iloc[i] else 'red' 
              for i in range(len(data))]
    
    fig = go.Figure(data=[go.Bar(x=data.index, y=data['Volume'], 
                                  marker_color=colors, name='Volume')])
    fig.update_layout(title='Trading Volume Analysis', height=400, template='plotly_dark')
    return fig

def create_returns_distribution(prices):
    """13. Returns distribution histogram"""
    returns = np.diff(np.log(prices)) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=returns, nbinsx=50, name='Returns',
                               marker_color='cyan'))
    fig.add_trace(go.Scatter(x=np.linspace(returns.min(), returns.max(), 100),
                             y=norm.pdf(np.linspace(returns.min(), returns.max(), 100),
                                       returns.mean(), returns.std()) * len(returns) * 
                               (returns.max() - returns.min()) / 50,
                             name='Normal Distribution', line=dict(color='red', width=2)))
    
    fig.update_layout(title='Returns Distribution', height=400, template='plotly_dark')
    return fig

def create_volatility_chart(prices):
    """14. Rolling volatility"""
    returns = np.diff(np.log(prices))
    rolling_vol = pd.Series(returns).rolling(window=20).std() * np.sqrt(252) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=rolling_vol, mode='lines', name='Rolling Volatility (20d)',
                             line=dict(color='yellow', width=2)))
    fig.update_layout(title='Rolling Volatility (Annualized %)', height=400, 
                     template='plotly_dark')
    return fig

def create_cumulative_returns(prices):
    """15. Cumulative returns"""
    cum_returns = (1 + np.diff(np.log(prices))).cumprod() * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cum_returns, mode='lines', name='Cumulative Returns',
                             line=dict(color='lime', width=2),
                             fill='tozeroy', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Cumulative Returns (%)', height=400, template='plotly_dark')
    return fig

def create_bid_ask_spreads_chart(spreads):
    """16. Bid-ask spread dynamics"""
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=spreads * 10000, mode='lines', name='Spread (bps)',
                             line=dict(color='magenta', width=2)))
    fig.add_trace(go.Scatter(y=pd.Series(spreads * 10000).rolling(20).mean(), 
                             name='SMA20', line=dict(color='cyan', width=2)))
    fig.update_layout(title='Bid-Ask Spread (bps)', height=400, template='plotly_dark')
    return fig

def create_inventory_pnl(inventory, pnl):
    """17. Inventory vs P&L"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(y=inventory, mode='lines', name='Inventory',
                             line=dict(color='blue', width=2), yaxis='y1'))
    fig.add_trace(go.Scatter(y=pnl, mode='lines', name='P&L',
                             line=dict(color='green', width=2), yaxis='y2'))
    
    fig.update_layout(
        title='Inventory vs P&L',
        height=400,
        template='plotly_dark',
        yaxis=dict(title='Inventory', title_font=dict(color='blue')),
        yaxis2=dict(title='P&L', title_font=dict(color='green'), anchor='x', overlaying='y')
    )
    return fig

def create_order_intensity_chart(A, k, spreads):
    """18. Order intensity model"""
    bid_intensity = A * np.exp(-k * spreads)
    ask_intensity = A * np.exp(-k * spreads)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=bid_intensity, mode='lines', name='Bid Intensity',
                             line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(y=ask_intensity, mode='lines', name='Ask Intensity',
                             line=dict(color='green', width=2)))
    fig.update_layout(title='Order Arrival Intensity', height=400, template='plotly_dark')
    return fig

def create_optimal_spreads_chart(prices, model, gamma, sigma):
    """19. Optimal spreads over time"""
    optimal_spreads = []
    for t_idx in range(len(prices)):
        t = t_idx / len(prices)
        spread = model.optimal_spread(t, 0, sigma)
        optimal_spreads.append(spread * 10000)  # Convert to bps
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=optimal_spreads, mode='lines', name='Optimal Spread',
                             line=dict(color='cyan', width=2)))
    fig.update_layout(title='Optimal Spreads Over Time (bps)', height=400, 
                     template='plotly_dark')
    return fig

def create_reservation_price_chart(prices, model, gamma, sigma):
    """20. Reservation price adjustments"""
    reservations = []
    for t_idx in range(len(prices)):
        t = t_idx / len(prices)
        r = model.optimal_reservation_price(prices[t_idx], t, 0, sigma)
        reservations.append(r)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=prices, mode='lines', name='Market Price',
                             line=dict(color='white', width=2)))
    fig.add_trace(go.Scatter(y=reservations, mode='lines', name='Reservation Price',
                             line=dict(color='yellow', width=2, dash='dash')))
    fig.update_layout(title='Reservation Price Adjustments', height=400, 
                     template='plotly_dark')
    return fig

def create_trade_distribution(trades_list):
    """21. Trade distribution"""
    if not trades_list:
        st.warning("No trades to display")
        return None
    
    trade_types = pd.DataFrame(trades_list)
    trade_counts = trade_types['type'].value_counts()
    
    fig = go.Figure(data=[
        go.Bar(x=trade_counts.index, y=trade_counts.values,
               marker=dict(color=['green', 'red']))
    ])
    fig.update_layout(title='Trade Type Distribution', height=400, template='plotly_dark')
    return fig

def create_heatmap_returns(prices, window=30):
    """22. Returns heatmap by hour/day"""
    returns_pct = np.diff(np.log(prices)) * 100
    
    # Create 2D array for heatmap
    n_periods = len(returns_pct) // window
    heatmap_data = returns_pct[:n_periods * window].reshape(n_periods, window)
    
    fig = go.Figure(data=go.Heatmap(z=heatmap_data, colorscale='RdYlGn',
                                     name='Returns %'))
    fig.update_layout(title='Returns Heatmap', height=400, template='plotly_dark')
    return fig

def create_drawdown_chart(prices):
    """23. Drawdown analysis"""
    cummax = np.maximum.accumulate(prices)
    drawdown = (prices - cummax) / cummax * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=drawdown, mode='lines', name='Drawdown',
                             line=dict(color='red', width=2),
                             fill='tozeroy', fillcolor='rgba(255,0,0,0.1)'))
    fig.update_layout(title='Drawdown Analysis (%)', height=400, template='plotly_dark')
    return fig

def create_autocorrelation_chart(prices):
    """24. Price autocorrelation"""
    returns = np.diff(np.log(prices))
    acf_values = [1.0] + [np.corrcoef(returns[:-i], returns[i:])[0, 1] 
                           for i in range(1, min(30, len(returns)//2))]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=list(range(len(acf_values))), y=acf_values,
                         marker_color='cyan', name='ACF'))
    fig.update_layout(title='Price Autocorrelation', height=400, template='plotly_dark')
    return fig

def create_price_levels_distribution(prices):
    """25. Price levels distribution"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=prices, nbinsx=50, marker_color='cyan', name='Price'))
    fig.update_layout(title='Price Levels Distribution', height=400, template='plotly_dark')
    return fig

def create_spread_efficiency_chart(spreads, returns):
    """26. Spread vs volatility scatter"""
    volatility_local = pd.Series(returns).rolling(window=5).std()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=volatility_local * 100, y=spreads * 10000,
                             mode='markers', marker=dict(size=5, color='cyan'),
                             name='Spread vs Vol'))
    fig.update_layout(title='Spread Efficiency (Spread vs Volatility)', height=400,
                     template='plotly_dark', xaxis_title='Volatility (%)',
                     yaxis_title='Spread (bps)')
    return fig

def create_rolling_sharpe(prices):
    """27. Rolling Sharpe ratio"""
    returns = np.diff(np.log(prices)) * 100
    rolling_sharpe = []
    
    for i in range(20, len(returns)):
        window_returns = returns[i-20:i]
        sharpe = (np.mean(window_returns) / np.std(window_returns)) * np.sqrt(252)
        rolling_sharpe.append(sharpe)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=rolling_sharpe, mode='lines', name='Rolling Sharpe',
                             line=dict(color='gold', width=2)))
    fig.update_layout(title='Rolling Sharpe Ratio (20-day window)', height=400,
                     template='plotly_dark')
    return fig

def create_realized_variance(prices):
    """28. Realized variance"""
    returns = np.diff(np.log(prices))
    realized_var = pd.Series(returns**2).rolling(window=20).sum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=realized_var * 10000, mode='lines',
                             name='Realized Variance', line=dict(color='orange', width=2)))
    fig.update_layout(title='Realized Variance (20-day)', height=400, 
                     template='plotly_dark')
    return fig

def create_bid_ask_dynamics(prices, spreads):
    """29. Bid-Ask dynamics over time"""
    bid_prices = prices - (spreads / 2)
    ask_prices = prices + (spreads / 2)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=ask_prices, mode='lines', name='Ask',
                             line=dict(color='red', width=1)))
    fig.add_trace(go.Scatter(y=prices, mode='lines', name='Mid',
                             line=dict(color='white', width=2)))
    fig.add_trace(go.Scatter(y=bid_prices, mode='lines', name='Bid',
                             line=dict(color='green', width=1),
                             fill='tonexty', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Bid-Ask Dynamics', height=400, template='plotly_dark')
    return fig

def create_inventory_distribution(inventory_levels):
    """30. Inventory distribution histogram"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=inventory_levels, nbinsx=30, marker_color='cyan',
                               name='Inventory'))
    fig.update_layout(title='Inventory Distribution', height=400, template='plotly_dark')
    return fig

def create_pnl_distribution(pnl_list):
    """31. P&L distribution"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=pnl_list, nbinsx=30, marker_color='gold', name='P&L'))
    fig.update_layout(title='P&L Distribution', height=400, template='plotly_dark')
    return fig

def create_price_momentum(prices):
    """32. Price momentum (velocity)"""
    momentum = np.diff(prices, n=2)
    
    fig = go.Figure()
    colors = ['green' if m > 0 else 'red' for m in momentum]
    fig.add_trace(go.Bar(x=list(range(len(momentum))), y=momentum,
                         marker_color=colors, name='Momentum'))
    fig.update_layout(title='Price Momentum', height=400, template='plotly_dark')
    return fig

def create_turnover_analysis(trades_list):
    """33. Turnover analysis"""
    if not trades_list:
        st.warning("No trades to display")
        return None
    
    df_trades = pd.DataFrame(trades_list)
    df_trades['hour'] = pd.to_datetime(df_trades['timestamp']).dt.hour
    turnover = df_trades.groupby('hour').size()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=turnover.index, y=turnover.values,
                         marker_color='cyan', name='Trade Count'))
    fig.update_layout(title='Turnover by Hour', height=400, template='plotly_dark')
    return fig

def create_mle_analysis_chart(calibration_results):
    """34. MLE calibration results"""
    params = list(calibration_results.keys())
    values = [calibration_results[p] if isinstance(calibration_results[p], (int, float)) 
              else 0 for p in params if p != 'success']
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=params[:-1], y=values, marker_color='magenta', name='Parameters'))
    fig.update_layout(title='MLE Calibration Results', height=400, template='plotly_dark')
    return fig

def create_spread_forecast(spreads):
    """35. Spread forecasting with trend"""
    ma_short = pd.Series(spreads).rolling(window=5).mean()
    ma_long = pd.Series(spreads).rolling(window=20).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=spreads * 10000, mode='lines', name='Actual Spread',
                             line=dict(color='cyan', width=1)))
    fig.add_trace(go.Scatter(y=ma_short * 10000, mode='lines', name='SMA5',
                             line=dict(color='yellow', width=2)))
    fig.add_trace(go.Scatter(y=ma_long * 10000, mode='lines', name='SMA20',
                             line=dict(color='red', width=2)))
    fig.update_layout(title='Spread Forecasting', height=400, template='plotly_dark')
    return fig

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("# 📊 Avellaneda-Stoikov Market Making Engine")
        st.markdown("Professional algorithmic market-making analysis with MLE calibration")
    with col2:
        st.markdown(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    st.divider()
    
    # Sidebar controls
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        
        ticker = st.selectbox("Select Ticker", ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"],
                              key="ticker_select")
        
        days = st.slider("Historical Data (days)", min_value=7, max_value=365, 
                        value=60, step=7)
        
        st.markdown("#### Model Parameters")
        gamma = st.slider("Risk Aversion (γ)", min_value=0.001, max_value=1.0, 
                         value=0.1, step=0.01)
        
        T = days / 365  # Time horizon in years
        
        st.markdown("---")
        st.markdown("#### Backtest Parameters")
        initial_capital = st.number_input("Initial Capital ($)", min_value=1000, 
                                         value=100000, step=10000)
        inventory_limit = st.slider("Inventory Limit", min_value=10, max_value=1000,
                                   value=500, step=50)
        
        run_backtest = st.button("▶️ Run Backtest", use_container_width=True)
    
    # Main content area
    try:
        # Fetch data
        data = fetch_market_data(ticker, days)
        prices = data['Close'].values
        returns = np.diff(np.log(prices))
        timestamps = data.index
        
        # Estimate bid-ask spreads
        spreads = (data['High'] - data['Low']).values / data['Close'].values
        spreads = np.maximum(spreads, 0.0001)
        
        # ====== TAB 1: MARKET DATA & ANALYSIS ======
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📈 Market Data", "🔧 Model Calibration", "💰 Backtest Results", 
            "📊 Advanced Analytics", "📋 Report"
        ])
        
        # TAB 1: Market Data
        with tab1:
            st.markdown("### Market Data Overview")
            
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                st.metric("Current Price", f"${prices[-1]:.2f}", 
                         f"{((prices[-1] - prices[0]) / prices[0] * 100):.2f}%")
            with col2:
                st.metric("Volatility (Annual)", f"{np.std(returns) * np.sqrt(252) * 100:.2f}%")
            with col3:
                st.metric("Avg Spread (bps)", f"{spreads.mean() * 10000:.2f}")
            with col4:
                st.metric("Price Range", f"${prices.min():.2f} - ${prices.max():.2f}")
            with col5:
                st.metric("Data Points", f"{len(prices):,}")
            
            st.divider()
            
            # Price charts (Candlestick charts 1-10)
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Chart 1: Full Period Candlestick")
                st.plotly_chart(create_price_chart(data), use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 2: Volume Analysis")
                st.plotly_chart(create_volume_analysis(data), use_container_width=True)
            
            # More candlestick charts
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 3: Recent Period (Last 20 days)")
                recent_data = data.tail(20)
                st.plotly_chart(create_candlestick_chart(recent_data, "Last 20 Days"), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 4: Price Distribution")
                st.plotly_chart(create_price_levels_distribution(prices), 
                              use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 5: Returns Distribution")
                st.plotly_chart(create_returns_distribution(prices), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 6: Rolling Volatility")
                st.plotly_chart(create_volatility_chart(prices), use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 7: Cumulative Returns")
                st.plotly_chart(create_cumulative_returns(prices), use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 8: Bid-Ask Spreads")
                st.plotly_chart(create_bid_ask_spreads_chart(spreads), 
                              use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 9: Bid-Ask Dynamics")
                st.plotly_chart(create_bid_ask_dynamics(prices, spreads), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 10: Drawdown Analysis")
                st.plotly_chart(create_drawdown_chart(prices), use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 11: Price Autocorrelation")
                st.plotly_chart(create_autocorrelation_chart(prices), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 12: Heatmap Returns")
                st.plotly_chart(create_heatmap_returns(prices), use_container_width=True)
        
        # TAB 2: Model Calibration
        with tab2:
            st.markdown("### MLE Calibration & Model Parameters")
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.markdown("#### Estimation Parameters")
                st.info("Calibrating order arrival intensity model using Maximum Likelihood Estimation...")
                
                # Perform MLE calibration
                calibrator = MLECalibrator(prices, spreads)
                calib_results = calibrator.calibrate()
                
                A = calib_results['A']
                k = calib_results['k']
                sigma = calib_results['sigma']
                
                st.markdown("**Calibration Results:**")
                st.metric("Order Intensity (A)", f"{A:.4f}")
                st.metric("Decay Parameter (k)", f"{k:.4f}")
                st.metric("Volatility (σ)", f"{sigma:.4f}")
                st.metric("Log-Likelihood", f"{calib_results['likelihood']:.2f}")
                st.metric("Convergence", "✅ Success" if calib_results['success'] else "❌ Failed")
            
            with col2:
                st.markdown("#### Model Specification")
                st.markdown(f"""
                **Avellaneda-Stoikov Equations:**
                
                Optimal Spread:
                $$s^* = \\frac{{2}}{{\\gamma}} \\ln\\left(1 + \\frac{{\\gamma}}{{k}}\\right) + \\frac{{\\gamma \\sigma^2 \\tau}}{{2}}$$
                
                Reservation Price:
                $$r^* = S_t - q_t \\gamma \\sigma^2 \\tau$$
                
                **Calibrated Parameters:**
                - A (Intensity): {A:.4f}
                - k (Decay): {k:.4f}
                - σ (Volatility): {sigma:.4f}
                - γ (Risk Aversion): {gamma:.4f}
                - T (Time Horizon): {T:.4f} years
                """)
            
            st.divider()
            
            # Create model
            model = AvellanedaStoikov(T=T, gamma=gamma, A=A, k=k, sigma=sigma)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 13: Order Intensity Model")
                st.plotly_chart(create_order_intensity_chart(A, k, spreads), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 14: MLE Results")
                st.plotly_chart(create_mle_analysis_chart(calib_results), 
                              use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 15: Optimal Spreads")
                st.plotly_chart(create_optimal_spreads_chart(prices, model, gamma, sigma), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 16: Reservation Price")
                st.plotly_chart(create_reservation_price_chart(prices, model, gamma, sigma), 
                              use_container_width=True)
            
            st.markdown("#### Chart 17: Spread Efficiency")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(create_spread_efficiency_chart(spreads, returns), 
                              use_container_width=True)
            with col2:
                st.plotly_chart(create_spread_forecast(spreads), use_container_width=True)
        
        # TAB 3: Backtest Results
        with tab3:
            st.markdown("### Strategy Backtest Results")
            
            if run_backtest:
                with st.spinner("Running backtest..."):
                    backtester = BacktestEngine(prices, returns, timestamps, model, A, k, gamma)
                    backtest_results = backtester.run(initial_capital, inventory_limit)
                    
                    # Key metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total P&L", f"${backtest_results['total_pnl']:.2f}",
                                 delta=f"{(backtest_results['total_pnl'] / initial_capital * 100):.2f}%")
                    with col2:
                        st.metric("Final Portfolio Value", 
                                 f"${backtest_results['final_portfolio_value']:.2f}")
                    with col3:
                        st.metric("Total Trades", backtest_results['trades'])
                    with col4:
                        st.metric("Final Position", f"{backtest_results['final_position']}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Max Inventory", backtest_results['max_inventory'])
                    with col2:
                        st.metric("Min Inventory", backtest_results['min_inventory'])
                    
                    st.divider()
                    
                    # Performance charts
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("#### Chart 18: Inventory vs P&L")
                        st.plotly_chart(create_inventory_pnl(backtester.inventory, 
                                                             backtester.pnl), 
                                       use_container_width=True)
                    
                    with col2:
                        st.markdown("#### Chart 19: Trade Distribution")
                        if backtester.trades:
                            st.plotly_chart(create_trade_distribution(backtester.trades), 
                                          use_container_width=True)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("#### Chart 20: Inventory Distribution")
                        st.plotly_chart(create_inventory_distribution(backtester.inventory), 
                                       use_container_width=True)
                    
                    with col2:
                        st.markdown("#### Chart 21: P&L Distribution")
                        st.plotly_chart(create_pnl_distribution(backtester.pnl), 
                                       use_container_width=True)
                    
                    if backtester.trades:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown("#### Chart 22: Turnover Analysis")
                            st.plotly_chart(create_turnover_analysis(backtester.trades), 
                                          use_container_width=True)
                        with col2:
                            st.markdown("#### Chart 23: Price Momentum")
                            st.plotly_chart(create_price_momentum(prices), 
                                          use_container_width=True)
                    
                    # Additional analytics
                    st.markdown("#### Chart 24: Realized Variance")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(create_realized_variance(prices), 
                                       use_container_width=True)
                    with col2:
                        st.plotly_chart(create_rolling_sharpe(prices), use_container_width=True)
            else:
                st.info("👆 Click 'Run Backtest' in the sidebar to execute the strategy")
        
        # TAB 4: Advanced Analytics
        with tab4:
            st.markdown("### Advanced Analytics Dashboard")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 25: Candlestick (10d window)")
                data_10d = data.tail(10)
                st.plotly_chart(create_candlestick_chart(data_10d, "10-Day Period"), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 26: Candlestick (30d window)")
                data_30d = data.tail(30)
                st.plotly_chart(create_candlestick_chart(data_30d, "30-Day Period"), 
                              use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 27: Candlestick (5d window)")
                data_5d = data.tail(5)
                st.plotly_chart(create_candlestick_chart(data_5d, "5-Day Period"), 
                              use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 28: Market Microstructure")
                st.plotly_chart(create_bid_ask_spreads_chart(spreads), 
                              use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Chart 29: Volatility Smile")
                st.plotly_chart(create_volatility_chart(prices), use_container_width=True)
            
            with col2:
                st.markdown("#### Chart 30: Price Momentum")
                st.plotly_chart(create_price_momentum(prices), use_container_width=True)
            
            st.markdown("#### Chart 31: Candlestick (Weekly)")
            weekly_data = data.resample('W').agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last'
            })
            st.plotly_chart(create_candlestick_chart(weekly_data, "Weekly Candlesticks"), 
                          use_container_width=True)
            
            st.markdown("#### Chart 32: Candlestick (Bi-Weekly)")
            biweekly_data = data.resample('2W').agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last'
            })
            st.plotly_chart(create_candlestick_chart(biweekly_data, "Bi-Weekly Candlesticks"), 
                          use_container_width=True)
            
            st.markdown("#### Chart 33: Cumulative P&L Simulation")
            st.plotly_chart(create_cumulative_returns(prices), use_container_width=True)
            
            st.markdown("#### Chart 34: Advanced Spread Analysis")
            st.plotly_chart(create_bid_ask_dynamics(prices, spreads), 
                          use_container_width=True)
            
            st.markdown("#### Chart 35: Liquidity Analysis")
            liquidity = (1 / spreads) * data['Volume'].values
            fig = go.Figure()
            fig.add_trace(go.Scatter(y=liquidity, mode='lines', name='Liquidity',
                                    line=dict(color='cyan', width=2)))
            fig.update_layout(title='Estimated Liquidity (1/Spread × Volume)', 
                            height=400, template='plotly_dark')
            st.plotly_chart(fig, use_container_width=True)
        
        # TAB 5: Report
        with tab5:
            st.markdown("### Executive Summary Report")
            
            st.markdown(f"""
            ## Market Analysis Report - {ticker}
            **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            ### Overview
            - **Ticker:** {ticker}
            - **Data Period:** {days} days
            - **Current Price:** ${prices[-1]:.2f}
            - **Price Change:** {((prices[-1] - prices[0]) / prices[0] * 100):.2f}%
            
            ### Market Statistics
            - **Volatility (Annual):** {np.std(returns) * np.sqrt(252) * 100:.2f}%
            - **Average Spread:** {spreads.mean() * 10000:.2f} bps
            - **Price Range:** ${prices.min():.2f} - ${prices.max():.2f}
            - **Total Returns:** {(prices[-1] - prices[0]) / prices[0] * 100:.2f}%
            
            ### Model Calibration
            - **Order Intensity (A):** {A:.6f}
            - **Decay Parameter (k):** {k:.6f}
            - **Estimated Volatility:** {sigma:.6f}
            - **Risk Aversion:** {gamma:.4f}
            - **Time Horizon:** {T:.4f} years
            
            ### Avellaneda-Stoikov Model
            The model prescribes optimal bid-ask spreads that balance:
            1. **Inventory Risk:** Penalizes large positions
            2. **Adverse Selection:** Widens spreads when volatility is high
            3. **Order Arrival:** Adapts to market conditions
            
            ### Key Insights
            - Data contains {len(prices):,} price observations
            - Estimated spread efficiency: {(spreads.mean() / np.std(returns)):.2f}
            - Max observed volatility: {np.std(returns) * np.sqrt(252) * 100:.2f}%
            """)
            
            st.markdown("""
            ### Model Equations Used
            
            **Optimal Spread:**
            $$s^* = \\frac{2}{\\gamma} \\ln\\left(1 + \\frac{\\gamma}{k}\\right) + \\frac{\\gamma \\sigma^2 \\tau}{2}$$
            
            **Reservation Price:**
            $$r^* = S_t - q_t \\gamma \\sigma^2 \\tau$$
            
            **Order Intensity:**
            $$\\lambda^{bid} = A e^{-k(S_t - p_t^{bid})}$$
            """)

    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.info("Please ensure the selected ticker and time period are valid")

if __name__ == "__main__":
    main()
