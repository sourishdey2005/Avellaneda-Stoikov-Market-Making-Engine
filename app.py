import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from pathlib import Path
import sys
import plotly.graph_objects as go
import plotly.express as px
from scipy.optimize import minimize
from scipy.stats import norm
import warnings
import textwrap
warnings.filterwarnings('ignore')

# ============================================================================
# BACKTEST METRICS
# ============================================================================

def compute_performance_metrics(portfolio_values, timestamps):
    if not portfolio_values or len(portfolio_values) < 3:
        return {}

    pv = np.array(portfolio_values, dtype=float)
    rets = np.diff(pv) / pv[:-1]
    rets = rets[np.isfinite(rets)]
    if len(rets) == 0:
        return {}

    total_return = (pv[-1] / pv[0]) - 1.0

    mean_ret = float(np.mean(rets))
    std_ret = float(np.std(rets))
    sharpe = (mean_ret / std_ret) * np.sqrt(252) if std_ret > 0 else 0.0

    downside = rets[rets < 0]
    downside_std = float(np.std(downside)) if len(downside) else 0.0
    sortino = (mean_ret / downside_std) * np.sqrt(252) if downside_std > 0 else 0.0

    peak = np.maximum.accumulate(pv)
    drawdown = (pv - peak) / peak
    max_drawdown = float(np.min(drawdown))

    win_rate = float(np.mean(rets > 0))

    return {
        "total_return": float(total_return),
        "sharpe": float(sharpe),
        "sortino": float(sortino),
        "max_drawdown": float(max_drawdown),
        "win_rate": float(win_rate),
        "bars": int(len(pv)),
    }

# Ensure local imports work regardless of the working directory (e.g., `streamlit run` from repo root).
_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

# yfinance 1.x uses a sqlite-backed cache for cookies; ensure it points to a writable location.
try:
    import yfinance.cache as _yf_cache

    _YF_CACHE_DIR = _THIS_DIR / ".yfinance_cache"
    _YF_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    _yf_cache.set_cache_location(str(_YF_CACHE_DIR))
except Exception:
    pass

# Import visualizations module
from visualizations import create_all_charts

# ============================================================================
# PAGE CONFIG & STYLING
# ============================================================================
st.set_page_config(
    page_title="Avellaneda-Stoikov Market Making Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for institutional premium look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    :root {
        --qb-bg: #07111f;
        --qb-panel: rgba(10, 20, 38, 0.6);
        --qb-border: rgba(95, 214, 255, 0.15);
        --qb-accent: #8bf3ff;
        --qb-text: #f8fafc;
        --qb-muted: #94a3b8;
        --qb-success: #10b981;
    }
    
    * { font-family: 'Inter', sans-serif; }
    
    .main {
        background: radial-gradient(circle at top left, rgba(24, 200, 193, 0.08), transparent 30%),
                    radial-gradient(circle at bottom right, rgba(139, 243, 255, 0.05), transparent 30%),
                    linear-gradient(180deg, #07111f 0%, #0b1727 100%);
        color: var(--qb-text);
    }
    
    /* Metrics */
    div[data-testid="stMetric"] {
        background: var(--qb-panel);
        border: 1px solid var(--qb-border);
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    div[data-testid="stMetric"]:hover {
        border-color: rgba(95, 214, 255, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(95, 214, 255, 0.1);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.02);
        border-radius: 12px;
        padding: 6px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        padding: 10px 20px;
        border: none;
        color: var(--qb-muted);
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(139, 243, 255, 0.1);
        color: var(--qb-accent);
        border: 1px solid rgba(139, 243, 255, 0.2);
    }
    
    /* Headers */
    h1, h2, h3 { color: var(--qb-text); font-weight: 700; letter-spacing: -0.02em; }
    h1 {
        background: linear-gradient(135deg, #ffffff 0%, var(--qb-accent) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #040a12;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Buttons */
    .stButton > button {
        background: rgba(139, 243, 255, 0.1);
        color: var(--qb-accent);
        border: 1px solid var(--qb-border);
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background: rgba(139, 243, 255, 0.2);
        color: #ffffff;
        border-color: var(--qb-accent);
        box-shadow: 0 0 15px rgba(139, 243, 255, 0.15);
    }
    
    /* Info/Success/Warning Boxes */
    .stAlert {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        color: var(--qb-text);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.02);
        border-radius: 4px;
    }
    
    /* Professional Footer */
    .pro-footer {
        margin-top: 4rem;
        padding: 2.5rem 1rem;
        border-top: 1px solid var(--qb-border);
        background: radial-gradient(circle at center, rgba(139, 243, 255, 0.03) 0%, transparent 70%);
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 2rem;
        color: var(--qb-muted);
    }
    
    .footer-brand {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .footer-brand-icon {
        font-size: 2.5rem;
    }
    .footer-brand-text h4 { margin: 0; color: var(--qb-text); font-size: 1.2rem; }
    .footer-brand-text p { margin: 0; font-size: 0.9rem; color: var(--qb-muted); }
    
    .footer-stats {
        display: flex;
        gap: 4rem;
        text-align: center;
    }
    .footer-stat { display: flex; flex-direction: column; gap: 0.25rem; }
    .stat-val { font-size: 1.75rem; font-weight: 700; color: var(--qb-accent); }
    .stat-label { font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: var(--qb-muted); }
    
    .footer-credits {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 1.25rem;
        font-size: 0.95rem;
    }
    .footer-btn {
        background: rgba(139, 243, 255, 0.1);
        color: var(--qb-accent) !important;
        border: 1px solid var(--qb-border);
        padding: 10px 24px;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .footer-btn:hover {
        background: rgba(139, 243, 255, 0.2);
        color: #fff !important;
        box-shadow: 0 0 20px rgba(139, 243, 255, 0.2);
        transform: translateY(-1px);
    }
    
    hr { border-color: rgba(255,255,255,0.05); }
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
        self.returns = np.diff(np.log(prices)) if len(prices) > 1 else np.array([])
        returns_std = float(np.nan_to_num(np.std(self.returns), nan=0.0))
        self.sigma = returns_std * np.sqrt(252)  # Annualized
        
    def likelihood(self, params):
        """Negative log-likelihood for optimization"""
        A, k = params
        if A <= 0 or k <= 0:
            return 1e10
        
        # Exponential decay intensity model
        intensity = A * np.exp(-k * self.bid_ask_spread)
        intensity_mean = float(np.nanmean(intensity))

        if not np.isfinite(intensity_mean) or intensity_mean <= 0:
            return 1e10
        
        # Poisson-like likelihood
        lambda_param = intensity_mean * len(self.prices)
        spread_mean = float(np.nanmean(self.bid_ask_spread))
        threshold = spread_mean * 0.5
        observed_events = len(
            self.prices[1:][np.abs(np.diff(self.prices)) > threshold]
        )
        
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
        
    def run(
        self,
        initial_capital=100000,
        inventory_limit=1000,
        order_size=1,
        intensity_scale=1.0,
        seed=42,
        commission_bps=0.0,
        slippage_bps=0.0,
        inventory_penalty_mult=1.0,
        max_trade_prob=0.25,
    ):
        """Run backtest.

        Notes:
            - Uses a Poisson arrival model per bar with p = 1 - exp(-lambda).
            - `intensity_scale` increases/decreases trade frequency (useful when calibrations are small).
            - P&L is mark-to-market (portfolio value - initial_capital).
        """
        position = 0
        cash_balance = float(initial_capital)
        portfolio_values = []
        rng = np.random.default_rng(int(seed))

        self.portfolio_values = []
        self.trades = []
        self.inventory = []
        self.cash = []
        self.pnl = []

        order_size = int(order_size)
        if order_size <= 0:
            raise ValueError("order_size must be >= 1")

        commission_rate = float(commission_bps) / 10000.0
        slippage_rate = float(slippage_bps) / 10000.0
        
        for i in range(1, len(self.prices) - 1):
            S = self.prices[i]
            t = i / len(self.prices)  # Normalized time
            
            sigma = self.model.sigma
            bid, ask, spread = self.model.compute_spreads(S, t, position, sigma)
            
            # Order arrival model
            delta_bid = max(S - bid, 0.0)
            delta_ask = max(ask - S, 0.0)
            bid_intensity = float(self.A * np.exp(-self.k * delta_bid)) * float(intensity_scale)
            ask_intensity = float(self.A * np.exp(-self.k * delta_ask)) * float(intensity_scale)

            # Map intensity to per-step arrival probability using a Poisson model.
            # This avoids the previous hardcoded `* 0.001` scaling which often produced 0 trades.
            p_bid = 1.0 - float(np.exp(-max(bid_intensity, 0.0)))
            p_ask = 1.0 - float(np.exp(-max(ask_intensity, 0.0)))
            p_bid = min(max(p_bid, 0.0), float(max_trade_prob))
            p_ask = min(max(p_ask, 0.0), float(max_trade_prob))
            
            # Stochastic order arrival
            if rng.random() < p_bid and position + order_size <= inventory_limit:
                # Buy order
                fill_price = float(bid) * (1.0 + slippage_rate)
                commission = fill_price * order_size * commission_rate

                position += order_size
                cash_balance -= fill_price * order_size + commission
                self.trades.append({
                    'timestamp': self.timestamps[i],
                    'type': 'BUY',
                    'price': fill_price,
                    'position': position
                })
            
            if rng.random() < p_ask and position - order_size >= -inventory_limit:
                # Sell order
                fill_price = float(ask) * (1.0 - slippage_rate)
                commission = fill_price * order_size * commission_rate

                position -= order_size
                cash_balance += fill_price * order_size - commission
                self.trades.append({
                    'timestamp': self.timestamps[i],
                    'type': 'SELL',
                    'price': fill_price,
                    'position': position
                })
            
            # Inventory cost (adverse selection)
            inventory_cost = float(inventory_penalty_mult) * 0.5 * self.gamma * (sigma**2) * (position**2)
            cash_balance -= inventory_cost
            
            self.inventory.append(position)
            self.cash.append(cash_balance)

            portfolio_value = cash_balance + position * S
            portfolio_values.append(portfolio_value)
            pnl_value = portfolio_value - initial_capital
            self.pnl.append(pnl_value)
        
        final_portfolio_value = (cash_balance + position * self.prices[-1]) if len(self.prices) else cash_balance
        total_pnl = final_portfolio_value - initial_capital
        self.portfolio_values = portfolio_values
        return {
            'final_position': position,
            'final_cash': cash_balance,
            'total_pnl': total_pnl,
            'final_portfolio_value': final_portfolio_value,
            'trades': len(self.trades),
            'max_inventory': max(self.inventory) if self.inventory else 0,
            'min_inventory': min(self.inventory) if self.inventory else 0,
            'portfolio_values': portfolio_values,
        }

# ============================================================================
# DATA FETCHING & PROCESSING
# ============================================================================

@st.cache_data
def fetch_market_data(ticker, days):
    """Fetch market data with fallback providers.

    Returns:
        (dataframe, source_name)
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    data = None
    data_source = None
    yf_error = None

    try:
        data = yf.download(ticker, start=start_date, end=end_date, progress=False)
        data_source = "yfinance"
    except Exception as e:
        yf_error = e

    # yfinance may return MultiIndex columns (e.g., multiple tickers). Normalize to OHLCV frame.
    if data is not None and not getattr(data, "empty", True):
        if isinstance(data.columns, pd.MultiIndex):
            if ticker in data.columns.get_level_values(0):
                data = data[ticker]
            elif ticker in data.columns.get_level_values(-1):
                data = data.xs(ticker, level=-1, axis=1)
            else:
                data = data.droplevel(0, axis=1)
    else:
        # Fallback: Stooq via pandas-datareader (if installed)
        try:
            from pandas_datareader import data as pdr

            data = pdr.DataReader(ticker, "stooq", start_date, end_date).sort_index()
            data_source = "stooq"
        except ModuleNotFoundError:
            detail = f"yfinance failed ({yf_error})" if yf_error else "yfinance returned no data"
            raise ValueError(
                f"No market data returned for ticker '{ticker}'. {detail}. "
                "Install pandas-datareader to enable Stooq fallback: `pip install pandas-datareader`."
            )
        except Exception as e:
            detail = f"yfinance failed ({yf_error})" if yf_error else "yfinance returned no data"
            raise ValueError(
                f"No market data returned for ticker '{ticker}'. {detail}. Stooq fallback failed ({e})."
            )

    required_cols = {"Close", "High", "Low", "Volume"}
    if not required_cols.issubset(set(map(str, data.columns))):
        missing = sorted(required_cols - set(map(str, data.columns)))
        raise ValueError(f"Missing required columns from data provider: {missing}")

    data = data.dropna(subset=["Close", "High", "Low"])
    if data.empty:
        raise ValueError(f"All rows contained NaNs for ticker '{ticker}'.")
    return data, data_source

def prepare_intraday_data(data):
    """Prepare intraday data with bid-ask spreads"""
    prices = data['Close'].values
    volumes = data['Volume'].values
    
    # Estimate bid-ask spread from high-low and volume
    spreads = (data['High'] - data['Low']).values / data['Close'].values
    spreads = np.maximum(spreads, 0.0001)  # Minimum spread
    
    return prices, spreads

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(
            textwrap.dedent(
                """
                <div style="padding: 0.9rem 1.1rem; border: 1px solid rgba(95, 214, 255, 0.16); border-radius: 16px;
                            background: linear-gradient(135deg, rgba(0, 212, 255, 0.10), rgba(255, 255, 255, 0.02));
                            box-shadow: 0 10px 26px rgba(0,0,0,0.22);">
                    <div style="font-size: 2.05rem; font-weight: 850; letter-spacing: 0.2px; line-height: 1.1;
                                background: linear-gradient(90deg, #8bf3ff, #00d4ff, #a78bfa);
                                -webkit-background-clip: text; background-clip: text; color: transparent;">
                        Avellaneda–Stoikov Market Making Engine
                    </div>
                    <div style="margin-top: 0.35rem; font-size: 0.98rem; color: #cbd5e1;">
                        Professional algorithmic market-making analysis with MLE calibration
                    </div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            textwrap.dedent(
                f"""
                <div style="display:flex; justify-content:flex-end;">
                    <div style="padding: 0.75rem 0.95rem; border-radius: 14px; border: 1px solid rgba(95, 214, 255, 0.16);
                                background: rgba(255,255,255,0.03); color: #e2e8f0; text-align:right;">
                        <div style="font-size: 0.72rem; text-transform: uppercase; letter-spacing: 1px; color: #94a3b8;">As of</div>
                        <div style="font-size: 0.95rem; font-weight: 800;">{datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
                    </div>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
    
    st.divider()
    
    # Sidebar controls
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        
        # 100+ Top Tickers
        tickers = [
            # US Tech
            "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "NFLX", "AMD", "INTC",
            "CRM", "ADBE", "PYPL", "NFLX", "CMCSA", "PEP", "AVGO", "TXN", "QCOM", "COST",
            # US Finance
            "JPM", "BAC", "WFC", "GS", "MS", "C", "BLK", "SCHW", "AXP", "V",
            "MA", "COF", "USB", "PNC", "TFC", "BK", "STT", "FITB", "RF", "KEY",
            # US Healthcare
            "JNJ", "UNH", "PFE", "ABT", "TMO", "MRK", "ABBV", "LLY", "BMY", "AMGN",
            "MDT", "DHR", "SYK", "ISRG", "GILD", "VRTX", "REGN", "BIIB", "MRNA", "ZTS",
            # US Consumer
            "WMT", "PG", "KO", "PEP", "COST", "NKE", "SBUX", "MCD", "DIS", "CMCSA",
            "VZ", "T", "CHTR", "NFLX", "ROKU", "SPOT", "ABNB", "UBER", "LYFT", "DASH",
            # US Energy
            "XOM", "CVX", "COP", "EOG", "SLB", "MPC", "PSX", "VLO", "OXY", "HAL",
            # US Industrial
            "CAT", "DE", "HON", "UPS", "FDX", "LMT", "RTX", "BA", "GE", "MMM",
            # International
            "TSM", "ASML", "SAP", "NVO", "TM", "SONY", "Samsung", "BABA", "JD", "PDD",
            # ETFs
            "SPY", "QQQ", "IWM", "DIA", "VTI", "VOO", "VEA", "VWO", "BND", "AGG"
        ]
        
        ticker = st.selectbox("Select Ticker", tickers, index=0)
        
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
        
        order_size = st.number_input("Order Size (shares)", min_value=1, value=1, step=1)
        intensity_scale = st.slider(
            "Trade Frequency Scale",
            min_value=0.01,
            max_value=10.0,
            value=1.0,
            step=0.01,
            help="Scales order-arrival intensity. Increase if you see 0 trades.",
        )
        max_trade_prob = st.slider(
            "Max Trade Prob / Bar",
            min_value=0.01,
            max_value=0.95,
            value=0.25,
            step=0.01,
            help="Caps per-bar fill probability to avoid unrealistic overtrading.",
        )
        commission_bps = st.number_input(
            "Commission (bps)",
            min_value=0.0,
            value=0.0,
            step=0.1,
            help="Applied to notional each trade.",
        )
        slippage_bps = st.number_input(
            "Slippage (bps)",
            min_value=0.0,
            value=0.0,
            step=0.1,
            help="Moves fills against you relative to quoted bid/ask.",
        )
        inventory_penalty_mult = st.slider(
            "Inventory Penalty Mult",
            min_value=0.0,
            max_value=10.0,
            value=1.0,
            step=0.1,
        )
        seed = st.number_input("Random Seed", min_value=0, value=42, step=1)

        run_backtest = st.button("▶️ Run Backtest", use_container_width=True)
        
        st.markdown("---")
        st.markdown("#### 💡 Data Options")
        
        # Removed the 'Force Sample Data' checkbox as we want to enforce real data
        # use_sample = st.checkbox("Force Sample Data", value=False, 
        #                         help="Check this to use generated sample data instead of live market data")
        # if use_sample:
        #     st.success("✅ Sample data mode enabled")
        
        # Add cache clearing button
        if st.button("🔄 Clear Cache & Retry", use_container_width=True):
            st.cache_data.clear()
            st.success("Cache cleared! Please refresh the page.")
        
        st.markdown("---")
        st.markdown("#### 📊 Visualization Info")
        st.info("70+ unique charts available across all tabs")
    
    # Main content area
    data_source = "Unknown"
    
    try:
        # Fetch live data with new robust function
        with st.spinner(f"Fetching {ticker} data..."):
            data, data_source = fetch_market_data(ticker, days)
                
            st.success(f"✅ Successfully loaded {len(data)} data points for {ticker}")
            
            # Show data info
            with st.expander("📊 Data Info"):
                st.write(f"**Ticker:** {ticker}")
                st.write(f"**Data Points:** {len(data)}")
                st.write(f"**Date Range:** {data.index[0].strftime('%Y-%m-%d')} to {data.index[-1].strftime('%Y-%m-%d')}")
                st.write(f"**Latest Close:** ${data['Close'].iloc[-1]:.2f}")
                st.write(f"**Columns:** {list(data.columns)}")
        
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
        
        # TAB 1: Market Data - 70+ Visualizations
        with tab1:
            st.markdown("### Market Data Overview - 70+ Visualizations")
            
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
            
            # Create all charts using the visualizations module
            charts = create_all_charts(data, prices, spreads, returns)
            
            # Display charts in organized sections
            st.markdown("#### 📈 Price Analysis")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_bollinger'], use_container_width=True, key="tab1_price_bollinger")
            with col2:
                st.plotly_chart(charts['candlestick'], use_container_width=True, key="tab1_candlestick")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_levels'], use_container_width=True, key="tab1_price_levels")
            with col2:
                st.plotly_chart(charts['price_range'], use_container_width=True, key="tab1_price_range")
            
            st.markdown("#### 📊 Volume Analysis")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['volume'], use_container_width=True, key="tab1_volume")
            with col2:
                st.plotly_chart(charts['volume_profile'], use_container_width=True, key="tab1_volume_profile")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['cumulative_volume'], use_container_width=True, key="tab1_cumulative_volume")
            with col2:
                st.plotly_chart(charts['obv'], use_container_width=True, key="tab1_obv")
            
            st.markdown("#### 📉 Returns & Volatility")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['returns_dist'], use_container_width=True, key="tab1_returns_dist")
            with col2:
                st.plotly_chart(charts['volatility'], use_container_width=True, key="tab1_volatility")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['cumulative_returns'], use_container_width=True, key="tab1_cumulative_returns")
            with col2:
                st.plotly_chart(charts['volatility_regimes'], use_container_width=True, key="tab1_volatility_regimes")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['realized_variance'], use_container_width=True, key="tab1_realized_variance")
            with col2:
                st.plotly_chart(charts['intraday_vol'], use_container_width=True, key="tab1_intraday_vol")
            
            st.markdown("#### 💹 Bid-Ask & Spread Analysis")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['bid_ask_spreads'], use_container_width=True, key="tab1_bid_ask_spreads")
            with col2:
                st.plotly_chart(charts['bid_ask_dynamics'], use_container_width=True, key="tab1_bid_ask_dynamics")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['spread_efficiency'], use_container_width=True, key="tab1_spread_efficiency")
            with col2:
                st.plotly_chart(charts['liquidity'], use_container_width=True, key="tab1_liquidity")
            
            st.markdown("#### 📊 Technical Indicators")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['rsi'], use_container_width=True, key="tab1_rsi")
            with col2:
                st.plotly_chart(charts['macd'], use_container_width=True, key="tab1_macd")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['stochastic'], use_container_width=True, key="tab1_stochastic")
            with col2:
                st.plotly_chart(charts['williams_r'], use_container_width=True, key="tab1_williams_r")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['cci'], use_container_width=True, key="tab1_cci")
            with col2:
                st.plotly_chart(charts['mfi'], use_container_width=True, key="tab1_mfi")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['roc'], use_container_width=True, key="tab1_roc_1")
            with col2:
                st.plotly_chart(charts['atr'], use_container_width=True, key="tab1_atr")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['vwap'], use_container_width=True, key="tab1_vwap")
            with col2:
                st.plotly_chart(charts['bb_width'], use_container_width=True, key="tab1_bb_width")
            
            st.markdown("#### 📈 Moving Averages & Channels")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['tema'], use_container_width=True, key="tab1_tema")
            with col2:
                st.plotly_chart(charts['dema'], use_container_width=True, key="tab1_dema")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['keltner'], use_container_width=True, key="tab1_keltner")
            with col2:
                st.plotly_chart(charts['donchian'], use_container_width=True, key="tab1_donchian")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_channel'], use_container_width=True, key="tab1_price_channel")
            with col2:
                st.plotly_chart(charts['ichimoku'], use_container_width=True, key="tab1_ichimoku")
            
            st.markdown("#### 📊 Momentum & Oscillators")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_momentum'], use_container_width=True, key="tab1_price_momentum")
            with col2:
                st.plotly_chart(charts['price_acceleration'], use_container_width=True, key="tab1_price_acceleration")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['velocity'], use_container_width=True, key="tab1_velocity")
            with col2:
                st.plotly_chart(charts['roc'], use_container_width=True, key="tab1_roc_2")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['trix'], use_container_width=True, key="tab1_trix")
            with col2:
                st.plotly_chart(charts['ultimate_osc'], use_container_width=True, key="tab1_ultimate_osc")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['cmf'], use_container_width=True, key="tab1_cmf")
            with col2:
                st.plotly_chart(charts['force_index'], use_container_width=True, key="tab1_force_index")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['eom'], use_container_width=True, key="tab1_eom")
            with col2:
                st.plotly_chart(charts['vortex'], use_container_width=True, key="tab1_vortex")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['kst'], use_container_width=True, key="tab1_kst")
            with col2:
                st.plotly_chart(charts['coppock'], use_container_width=True, key="tab1_coppock")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['chande'], use_container_width=True, key="tab1_chande")
            with col2:
                st.plotly_chart(charts['dpo'], use_container_width=True, key="tab1_dpo")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['mass_index'], use_container_width=True, key="tab1_mass_index")
            with col2:
                st.plotly_chart(charts['elder_ray'], use_container_width=True, key="tab1_elder_ray")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['rvi'], use_container_width=True, key="tab1_rvi")
            with col2:
                st.plotly_chart(charts['adx'], use_container_width=True, key="tab1_adx")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['aroon'], use_container_width=True, key="tab1_aroon")
            with col2:
                st.plotly_chart(charts['parabolic_sar'], use_container_width=True, key="tab1_parabolic_sar")
            
            st.markdown("#### 📊 Support/Resistance & Patterns")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['pivot'], use_container_width=True, key="tab1_pivot")
            with col2:
                st.plotly_chart(charts['fibonacci'], use_container_width=True, key="tab1_fibonacci")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['drawdown'], use_container_width=True, key="tab1_drawdown")
            with col2:
                st.plotly_chart(charts['autocorrelation'], use_container_width=True, key="tab1_autocorrelation_1")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['heatmap'], use_container_width=True, key="tab1_heatmap")
            with col2:
                st.plotly_chart(charts['gaps'], use_container_width=True, key="tab1_gaps")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['rolling_sharpe'], use_container_width=True, key="tab1_rolling_sharpe")
            with col2:
                st.plotly_chart(charts['autocorrelation'], use_container_width=True, key="tab1_autocorrelation_2")
            
            st.markdown("#### 📊 Additional Market Analysis")
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_volume_trend'], use_container_width=True, key="tab1_price_volume_trend")
            with col2:
                st.plotly_chart(charts['negative_volume_index'], use_container_width=True, key="tab1_negative_volume_index")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['positive_volume_index'], use_container_width=True, key="tab1_positive_volume_index")
            with col2:
                st.plotly_chart(charts['volume_weighted_macd'], use_container_width=True, key="tab1_volume_weighted_macd")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_rate_of_change'], use_container_width=True, key="tab1_price_rate_of_change")
            with col2:
                st.plotly_chart(charts['volatility_ratio'], use_container_width=True, key="tab1_volatility_ratio")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_envelope'], use_container_width=True, key="tab1_price_envelope")
            with col2:
                st.plotly_chart(charts['relative_volume'], use_container_width=True, key="tab1_relative_volume")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['volume_oscillator'], use_container_width=True, key="tab1_volume_oscillator")
            with col2:
                st.plotly_chart(charts['price_density'], use_container_width=True, key="tab1_price_density")
        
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
                
                **Optimal Spread:**
                $$s^* = \\frac{{2}}{{\\gamma}} \\ln\\left(1 + \\frac{{\\gamma}}{{k}}\\right) + \\frac{{\\gamma \\sigma^2 \\tau}}{{2}}$$
                
                **Reservation Price:**
                $$r^* = S_t - q_t \\gamma \\sigma^2 \\tau$$
                
                **Order Intensity:**
                $$\\lambda^{{bid}} = A e^{{-k(S_t - p_t^{{bid}})}}$$
                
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
            
            # Create calibration charts
            calib_charts = create_all_charts(data, prices, spreads, returns, 
                                           calibration_results=calib_results,
                                           model=model, gamma=gamma, sigma=sigma)
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(calib_charts['order_intensity'], use_container_width=True, key="tab2_order_intensity")
            with col2:
                st.plotly_chart(calib_charts['mle_results'], use_container_width=True, key="tab2_mle_results")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(calib_charts['optimal_spreads'], use_container_width=True, key="tab2_optimal_spreads")
            with col2:
                st.plotly_chart(calib_charts['reservation_price'], use_container_width=True, key="tab2_reservation_price")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(calib_charts['spread_forecast'], use_container_width=True, key="tab2_spread_forecast")
            with col2:
                st.plotly_chart(charts['spread_efficiency'], use_container_width=True, key="tab2_spread_efficiency")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['volatility_ratio'], use_container_width=True, key="tab2_volatility_ratio")
            with col2:
                st.plotly_chart(charts['price_envelope'], use_container_width=True, key="tab2_price_envelope")
        
        # TAB 3: Backtest Results
        with tab3:
            st.markdown("### Strategy Backtest Results")

            backtest_params = {
                "initial_capital": float(initial_capital),
                "inventory_limit": int(inventory_limit),
                "order_size": int(order_size),
                "intensity_scale": float(intensity_scale),
                "max_trade_prob": float(max_trade_prob),
                "commission_bps": float(commission_bps),
                "slippage_bps": float(slippage_bps),
                "inventory_penalty_mult": float(inventory_penalty_mult),
                "seed": int(seed),
            }
            
            if run_backtest:
                with st.spinner("Running backtest..."):
                    backtester = BacktestEngine(prices, returns, timestamps, model, A, k, gamma)
                    backtest_results = backtester.run(
                        initial_capital=initial_capital,
                        inventory_limit=inventory_limit,
                        order_size=order_size,
                        intensity_scale=intensity_scale,
                        seed=seed,
                        commission_bps=commission_bps,
                        slippage_bps=slippage_bps,
                        inventory_penalty_mult=inventory_penalty_mult,
                        max_trade_prob=max_trade_prob,
                    )

                    st.session_state["backtest_store"] = {
                        "params": backtest_params,
                        "results": backtest_results,
                        "series": {
                            "inventory": backtester.inventory,
                            "pnl": backtester.pnl,
                            "trades": backtester.trades,
                            "portfolio_values": backtest_results.get("portfolio_values", []),
                        },
                    }
                    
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

                    buy_hold_value = float(initial_capital) * float(prices[-1] / prices[0])
                    buy_hold_pnl = buy_hold_value - float(initial_capital)
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Buy & Hold P&L", f"${buy_hold_pnl:.2f}",
                                 delta=f"{(buy_hold_pnl / initial_capital * 100):.2f}%")
                    with col2:
                        st.metric("Buy & Hold Final Value", f"${buy_hold_value:.2f}")

                    with st.expander("Backtest Settings Used"):
                        st.json(backtest_params)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Max Inventory", backtest_results['max_inventory'])
                    with col2:
                        st.metric("Min Inventory", backtest_results['min_inventory'])

                    perf = compute_performance_metrics(backtest_results.get("portfolio_values", []), timestamps)
                    if perf:
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Sharpe (ann.)", f"{perf['sharpe']:.2f}")
                        with col2:
                            st.metric("Sortino (ann.)", f"{perf['sortino']:.2f}")
                        with col3:
                            st.metric("Win Rate", f"{perf['win_rate'] * 100:.1f}%")
                        with col4:
                            st.metric("Max Drawdown", f"{perf['max_drawdown'] * 100:.2f}%")

                    pv = backtest_results.get("portfolio_values", [])
                    if pv:
                        x = timestamps[1 : 1 + len(pv)]
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(x=x, y=pv, mode="lines", name="Portfolio Value",
                                                 line=dict(color="cyan", width=2)))
                        fig.update_layout(title="Equity Curve", height=400, template="plotly_dark",
                                          xaxis_title="Time", yaxis_title="Portfolio Value ($)")
                        st.plotly_chart(fig, use_container_width=True, key="tab3_equity_curve")
                    
                    st.divider()
                    
                    # Create backtest charts
                    backtest_charts = create_all_charts(data, prices, spreads, returns,
                                                      inventory=backtester.inventory,
                                                      pnl=backtester.pnl,
                                                      trades_list=backtester.trades)
                    
                    # Performance charts
                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(backtest_charts['inventory_pnl'], use_container_width=True, key="tab3_inventory_pnl")
                    with col2:
                        if backtester.trades:
                            st.plotly_chart(backtest_charts['trade_dist'], use_container_width=True, key="tab3_trade_dist")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(backtest_charts['inventory_dist'], use_container_width=True, key="tab3_inventory_dist")
                    with col2:
                        st.plotly_chart(backtest_charts['pnl_dist'], use_container_width=True, key="tab3_pnl_dist")
                    
                    if backtester.trades:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.plotly_chart(backtest_charts['turnover'], use_container_width=True, key="tab3_turnover")
                        with col2:
                            st.plotly_chart(charts['price_momentum'], use_container_width=True, key="tab3_price_momentum")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(charts['realized_variance'], use_container_width=True, key="tab3_realized_variance")
                    with col2:
                        st.plotly_chart(charts['rolling_sharpe'], use_container_width=True, key="tab3_rolling_sharpe")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(charts['volatility_ratio'], use_container_width=True, key="tab3_volatility_ratio")
                    with col2:
                        st.plotly_chart(charts['price_rate_of_change'], use_container_width=True, key="tab3_price_rate_of_change")
            else:
                store = st.session_state.get("backtest_store")
                if store and store.get("params") == backtest_params:
                    backtest_results = store["results"]
                    series = store["series"]

                    metrics = compute_performance_metrics(series.get("portfolio_values", []), timestamps)

                    # Key metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric(
                            "Total P&L",
                            f"${backtest_results['total_pnl']:.2f}",
                            delta=f"{(backtest_results['total_pnl'] / initial_capital * 100):.2f}%",
                        )
                    with col2:
                        st.metric("Final Portfolio Value", f"${backtest_results['final_portfolio_value']:.2f}")
                    with col3:
                        st.metric("Total Trades", backtest_results["trades"])
                    with col4:
                        st.metric("Final Position", f"{backtest_results['final_position']}")

                    buy_hold_value = float(initial_capital) * float(prices[-1] / prices[0])
                    buy_hold_pnl = buy_hold_value - float(initial_capital)
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Buy & Hold P&L", f"${buy_hold_pnl:.2f}",
                                 delta=f"{(buy_hold_pnl / initial_capital * 100):.2f}%")
                    with col2:
                        st.metric("Buy & Hold Final Value", f"${buy_hold_value:.2f}")

                    with st.expander("Backtest Settings Used"):
                        st.json(backtest_params)

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Max Inventory", backtest_results["max_inventory"])
                    with col2:
                        st.metric("Min Inventory", backtest_results["min_inventory"])
                    with col3:
                        if metrics:
                            st.metric("Sharpe (ann.)", f"{metrics['sharpe']:.2f}")
                    with col4:
                        if metrics:
                            st.metric("Max Drawdown", f"{metrics['max_drawdown'] * 100:.2f}%")

                    st.divider()

                    pv = series.get("portfolio_values") or []
                    if pv:
                        x = timestamps[1 : 1 + len(pv)]
                        fig = go.Figure()
                        fig.add_trace(
                            go.Scatter(
                                x=x,
                                y=pv,
                                mode="lines",
                                name="Portfolio Value",
                                line=dict(color="cyan", width=2),
                            )
                        )
                        fig.update_layout(
                            title="Equity Curve",
                            height=400,
                            template="plotly_dark",
                            xaxis_title="Time",
                            yaxis_title="Portfolio Value ($)",
                        )
                        st.plotly_chart(fig, use_container_width=True, key="tab3_equity_curve")

                    backtest_charts = create_all_charts(
                        data,
                        prices,
                        spreads,
                        returns,
                        inventory=series.get("inventory"),
                        pnl=series.get("pnl"),
                        trades_list=series.get("trades"),
                    )

                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(backtest_charts['inventory_pnl'], use_container_width=True, key="tab3_inventory_pnl")
                    with col2:
                        if series.get("trades"):
                            st.plotly_chart(backtest_charts['trade_dist'], use_container_width=True, key="tab3_trade_dist")

                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(backtest_charts['inventory_dist'], use_container_width=True, key="tab3_inventory_dist")
                    with col2:
                        st.plotly_chart(backtest_charts['pnl_dist'], use_container_width=True, key="tab3_pnl_dist")

                    if series.get("trades"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.plotly_chart(backtest_charts['turnover'], use_container_width=True, key="tab3_turnover")
                        with col2:
                            st.plotly_chart(charts['price_momentum'], use_container_width=True, key="tab3_price_momentum")

                elif store:
                    st.warning("Backtest parameters changed. Click 'Run Backtest' to refresh results.")
                else:
                    st.info("👆 Click 'Run Backtest' in the sidebar to execute the strategy")
        
        # TAB 4: Advanced Analytics
        with tab4:
            st.markdown("### Advanced Analytics Dashboard")
            
            # Display remaining charts
            st.markdown("#### 📊 Additional Analysis")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['candlestick'], use_container_width=True, key="tab4_candlestick")
            with col2:
                st.plotly_chart(charts['price_bollinger'], use_container_width=True, key="tab4_price_bollinger")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['ichimoku'], use_container_width=True, key="tab4_ichimoku")
            with col2:
                st.plotly_chart(charts['parabolic_sar'], use_container_width=True, key="tab4_parabolic_sar")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['adx'], use_container_width=True, key="tab4_adx")
            with col2:
                st.plotly_chart(charts['aroon'], use_container_width=True, key="tab4_aroon")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['vwap'], use_container_width=True, key="tab4_vwap")
            with col2:
                st.plotly_chart(charts['obv'], use_container_width=True, key="tab4_obv")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_volume_trend'], use_container_width=True, key="tab4_price_volume_trend")
            with col2:
                st.plotly_chart(charts['negative_volume_index'], use_container_width=True, key="tab4_negative_volume_index")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['positive_volume_index'], use_container_width=True, key="tab4_positive_volume_index")
            with col2:
                st.plotly_chart(charts['volume_weighted_macd'], use_container_width=True, key="tab4_volume_weighted_macd")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_rate_of_change'], use_container_width=True, key="tab4_price_rate_of_change")
            with col2:
                st.plotly_chart(charts['volatility_ratio'], use_container_width=True, key="tab4_volatility_ratio")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['price_envelope'], use_container_width=True, key="tab4_price_envelope")
            with col2:
                st.plotly_chart(charts['relative_volume'], use_container_width=True, key="tab4_relative_volume")
            
            col1, col2 = st.columns(2)
            with col1:
                st.plotly_chart(charts['volume_oscillator'], use_container_width=True, key="tab4_volume_oscillator")
            with col2:
                st.plotly_chart(charts['price_density'], use_container_width=True, key="tab4_price_density")
        
        # TAB 5: Report
        with tab5:
            st.markdown("### Executive Summary Report")
            
            st.success(f"✅ This report uses live market data from {data_source}.")
            
            st.markdown(f"""
            ## Market Analysis Report - {ticker}
            **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            **Data Source:** {data_source}
            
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
            
            ### Model Equations
            
            **Optimal Spread:**
            $$s^* = \\frac{{2}}{{\\gamma}} \\ln\\left(1 + \\frac{{\\gamma}}{{k}}\\right) + \\frac{{\\gamma \\sigma^2 \\tau}}{{2}}$$
            
            **Reservation Price:**
            $$r^* = S_t - q_t \\gamma \\sigma^2 \\tau$$
            
            **Order Intensity:**
            $$\\lambda^{{bid}} = A e^{{-k(S_t - p_t^{{bid}})}}$$
            """)

    except Exception as e:
        st.error(f"❌ Application Error: {str(e)}")
        st.info("""
        **Troubleshooting Tips:**
        
        1. **Ensure 'pandas_datareader' is installed:** Run `pip install pandas-datareader`. This is crucial for the Stooq fallback.
        2. **Check ticker spelling** - Use uppercase: AAPL, GOOGL, MSFT, TSLA, AMZN, META, NFLX.
        3. **Verify internet connection** - Live data fetching requires internet access.
        4. **Try a different ticker** - Some symbols may be delisted or invalid.
        5. **Reduce time period** - Try fewer days (e.g., 30 instead of 365).
        6. **Clear cache** - Use the "Clear Cache & Retry" button in the sidebar.
        7. **Update libraries** - Run: `pip install --upgrade yfinance pandas numpy plotly scipy streamlit pandas-datareader`
        
        **Common Issues:**
        - "No module named 'pandas_datareader'" - Install the library as mentioned above.
        - "Insufficient data" - The ticker might be very illiquid or recently listed.
        - "Expecting value" - Network or API issue.
        - "index out of bounds" - No data returned.
        """)

    # Footer - Rendered at the bottom of the main interface
    st.markdown("""
    <div style="margin-top: 4rem; padding: 2.5rem 1rem; border-top: 1px solid rgba(95, 214, 255, 0.15); background: radial-gradient(circle at center, rgba(139, 243, 255, 0.03) 0%, transparent 70%); display: flex; flex-direction: column; align-items: center; gap: 2rem; color: #94a3b8;">
        <div style="display: flex; align-items: center; gap: 1rem;">
            <div>
                <h4 style="margin: 0; color: #f8fafc; font-size: 1.2rem;">Avellaneda-Stoikov Market Making Engine</h4>
                <p style="margin: 0; font-size: 0.9rem; color: #94a3b8;">Professional Algorithmic Trading Analysis</p>
            </div>
        </div>
        <div style="display: flex; gap: 4rem; text-align: center; flex-wrap: wrap; justify-content: center;">
            <div style="display: flex; flex-direction: column; gap: 0.25rem;">
                <span style="font-size: 1.75rem; font-weight: 700; color: #8bf3ff;">80+</span>
                <span style="font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: #94a3b8;">Visualizations</span>
            </div>
            <div style="display: flex; flex-direction: column; gap: 0.25rem;">
                <span style="font-size: 1.75rem; font-weight: 700; color: #8bf3ff;">50+</span>
                <span style="font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: #94a3b8;">Technical Indicators</span>
            </div>
            <div style="display: flex; flex-direction: column; gap: 0.25rem;">
                <span style="font-size: 1.75rem; font-weight: 700; color: #8bf3ff;">5</span>
                <span style="font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; color: #94a3b8;">Analysis Tabs</span>
            </div>
        </div>
        <div style="display: flex; flex-direction: column; align-items: center; gap: 1.25rem; font-size: 0.95rem;">
            <p style="margin: 0;">Made with love by <strong style="color: #f8fafc;">Sourish Dey</strong></p>
            <a href="https://sourishdeyportfolio.vercel.app/" target="_blank" style="background: rgba(139, 243, 255, 0.1); color: #8bf3ff; border: 1px solid rgba(95, 214, 255, 0.15); padding: 10px 24px; border-radius: 8px; text-decoration: none; font-weight: 600; transition: all 0.3s ease;">Visit Portfolio</a>
        </div>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
