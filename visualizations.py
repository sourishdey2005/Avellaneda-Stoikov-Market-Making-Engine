"""
Comprehensive Visualization Module for Avellaneda-Stoikov Market Making Engine
70+ unique charts for market analysis
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
from scipy.signal import find_peaks


def create_price_chart(data):
    """1. Price with Bollinger Bands"""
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
    """2. Candlestick Chart"""
    fig = go.Figure(data=[go.Candlestick(
        x=data.index, open=data['Open'], high=data['High'],
        low=data['Low'], close=data['Close'])])
    
    fig.update_layout(title=title, height=400, template='plotly_dark')
    return fig


def create_volume_analysis(data):
    """3. Volume Analysis"""
    colors = ['green' if data['Close'].iloc[i] >= data['Open'].iloc[i] else 'red' 
              for i in range(len(data))]
    
    fig = go.Figure(data=[go.Bar(x=data.index, y=data['Volume'], 
                                  marker_color=colors, name='Volume')])
    fig.update_layout(title='Trading Volume Analysis', height=400, template='plotly_dark')
    return fig


def create_returns_distribution(prices):
    """4. Returns Distribution"""
    returns = np.diff(np.log(prices)) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=returns, nbinsx=50, name='Returns',
                               marker_color='cyan'))
    fig.add_trace(go.Scatter(x=np.linspace(returns.min(), returns.max(), 100),
                             y=stats.norm.pdf(np.linspace(returns.min(), returns.max(), 100),
                                       returns.mean(), returns.std()) * len(returns) * 
                               (returns.max() - returns.min()) / 50,
                             name='Normal Distribution', line=dict(color='red', width=2)))
    
    fig.update_layout(title='Returns Distribution', height=400, template='plotly_dark')
    return fig


def create_volatility_chart(prices):
    """5. Rolling Volatility"""
    returns = np.diff(np.log(prices))
    rolling_vol = pd.Series(returns).rolling(window=20).std() * np.sqrt(252) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=rolling_vol, mode='lines', name='Rolling Volatility (20d)',
                             line=dict(color='yellow', width=2)))
    fig.update_layout(title='Rolling Volatility (Annualized %)', height=400, 
                     template='plotly_dark')
    return fig


def create_cumulative_returns(prices):
    """6. Cumulative Returns"""
    cum_returns = (1 + np.diff(np.log(prices))).cumprod() * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cum_returns, mode='lines', name='Cumulative Returns',
                             line=dict(color='lime', width=2),
                             fill='tozeroy', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Cumulative Returns (%)', height=400, template='plotly_dark')
    return fig


def create_bid_ask_spreads_chart(spreads):
    """7. Bid-Ask Spread Dynamics"""
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=spreads * 10000, mode='lines', name='Spread (bps)',
                             line=dict(color='magenta', width=2)))
    fig.add_trace(go.Scatter(y=pd.Series(spreads * 10000).rolling(20).mean(), 
                             name='SMA20', line=dict(color='cyan', width=2)))
    fig.update_layout(title='Bid-Ask Spread (bps)', height=400, template='plotly_dark')
    return fig


def create_inventory_pnl(inventory, pnl):
    """8. Inventory vs P&L"""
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
    """9. Order Intensity Model"""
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
    """10. Optimal Spreads Over Time"""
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
    """11. Reservation Price Adjustments"""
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
    """12. Trade Distribution"""
    if not trades_list:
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
    """13. Returns Heatmap"""
    returns_pct = np.diff(np.log(prices)) * 100
    
    # Create 2D array for heatmap
    n_periods = len(returns_pct) // window
    heatmap_data = returns_pct[:n_periods * window].reshape(n_periods, window)
    
    fig = go.Figure(data=go.Heatmap(z=heatmap_data, colorscale='RdYlGn',
                                     name='Returns %'))
    fig.update_layout(title='Returns Heatmap', height=400, template='plotly_dark')
    return fig


def create_drawdown_chart(prices):
    """14. Drawdown Analysis"""
    cummax = np.maximum.accumulate(prices)
    drawdown = (prices - cummax) / cummax * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=drawdown, mode='lines', name='Drawdown',
                             line=dict(color='red', width=2),
                             fill='tozeroy', fillcolor='rgba(255,0,0,0.1)'))
    fig.update_layout(title='Drawdown Analysis (%)', height=400, template='plotly_dark')
    return fig


def create_autocorrelation_chart(prices):
    """15. Price Autocorrelation"""
    returns = np.diff(np.log(prices))
    acf_values = [1.0] + [np.corrcoef(returns[:-i], returns[i:])[0, 1] 
                           for i in range(1, min(30, len(returns)//2))]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=list(range(len(acf_values))), y=acf_values,
                         marker_color='cyan', name='ACF'))
    fig.update_layout(title='Price Autocorrelation', height=400, template='plotly_dark')
    return fig


def create_price_levels_distribution(prices):
    """16. Price Levels Distribution"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=prices, nbinsx=50, marker_color='cyan', name='Price'))
    fig.update_layout(title='Price Levels Distribution', height=400, template='plotly_dark')
    return fig


def create_spread_efficiency_chart(spreads, returns):
    """17. Spread vs Volatility Scatter"""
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
    """18. Rolling Sharpe Ratio"""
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
    """19. Realized Variance"""
    returns = np.diff(np.log(prices))
    realized_var = pd.Series(returns**2).rolling(window=20).sum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=realized_var * 10000, mode='lines',
                             name='Realized Variance', line=dict(color='orange', width=2)))
    fig.update_layout(title='Realized Variance (20-day)', height=400, 
                     template='plotly_dark')
    return fig


def create_bid_ask_dynamics(prices, spreads):
    """20. Bid-Ask Dynamics Over Time"""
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
    """21. Inventory Distribution"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=inventory_levels, nbinsx=30, marker_color='cyan',
                               name='Inventory'))
    fig.update_layout(title='Inventory Distribution', height=400, template='plotly_dark')
    return fig


def create_pnl_distribution(pnl_list):
    """22. P&L Distribution"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=pnl_list, nbinsx=30, marker_color='gold', name='P&L'))
    fig.update_layout(title='P&L Distribution', height=400, template='plotly_dark')
    return fig


def create_price_momentum(prices):
    """23. Price Momentum"""
    momentum = np.diff(prices, n=2)
    
    fig = go.Figure()
    colors = ['green' if m > 0 else 'red' for m in momentum]
    fig.add_trace(go.Bar(x=list(range(len(momentum))), y=momentum,
                         marker_color=colors, name='Momentum'))
    fig.update_layout(title='Price Momentum', height=400, template='plotly_dark')
    return fig


def create_turnover_analysis(trades_list):
    """24. Turnover Analysis"""
    if not trades_list:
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
    """25. MLE Calibration Results"""
    params = ['A', 'k', 'sigma']
    values = [calibration_results.get('A', 0), calibration_results.get('k', 0), 
              calibration_results.get('sigma', 0)]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=params, y=values, marker_color='magenta', name='Parameters'))
    fig.update_layout(title='MLE Calibration Results', height=400, template='plotly_dark')
    return fig


def create_spread_forecast(spreads):
    """26. Spread Forecasting"""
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


def create_volume_profile(data):
    """27. Volume Profile"""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data.index, y=data['Volume'], marker_color='teal', name='Volume'))
    fig.update_layout(title='Volume Profile', height=400, template='plotly_dark')
    return fig


def create_price_acceleration(prices):
    """28. Price Acceleration"""
    accel = np.diff(np.diff(prices))
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=accel, mode='lines', name='Acceleration',
                            line=dict(color='purple', width=2)))
    fig.update_layout(title='Price Acceleration', height=400, template='plotly_dark')
    return fig


def create_volatility_regimes(returns):
    """29. Volatility Regimes"""
    fig = go.Figure()
    rolling_vol = pd.Series(returns).rolling(window=10).std() * np.sqrt(252) * 100
    fig.add_trace(go.Scatter(y=rolling_vol, fill='tozeroy', name='10d Vol',
                                line=dict(color='orange')))
    fig.update_layout(title='Volatility Regimes (10-day)', height=400, template='plotly_dark')
    return fig


def create_price_range(data):
    """30. Daily Price Range"""
    price_range = data['High'] - data['Low']
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data.index, y=price_range, marker_color='lime', name='Range'))
    fig.update_layout(title='Daily Price Range', height=400, template='plotly_dark')
    return fig


def create_cumulative_volume(data):
    """31. Cumulative Volume"""
    cum_vol = data['Volume'].cumsum()
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cum_vol, mode='lines', name='Cumulative Volume',
                             line=dict(color='cyan', width=2), fill='tozeroy'))
    fig.update_layout(title='Cumulative Volume', height=400, template='plotly_dark')
    return fig


def create_liquidity_analysis(spreads, volume):
    """32. Estimated Liquidity"""
    liquidity = (1 / spreads) * volume
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=liquidity, mode='lines', name='Liquidity',
                             line=dict(color='cyan', width=2)))
    fig.update_layout(title='Estimated Liquidity', height=400, template='plotly_dark')
    return fig


def create_intraday_volatility(data):
    """33. Intraday Volatility"""
    intraday_vol = (data['High'] - data['Low']) / data['Open']
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data.index, y=intraday_vol * 100, marker_color='magenta', name='Intraday Vol %'))
    fig.update_layout(title='Intraday Volatility %', height=400, template='plotly_dark')
    return fig


def create_gap_analysis(data):
    """34. Daily Gaps"""
    gaps = data['Open'] - data['Close'].shift(1)
    fig = go.Figure()
    gap_colors = ['green' if g > 0 else 'red' for g in gaps]
    fig.add_trace(go.Bar(x=data.index, y=gaps, marker_color=gap_colors, name='Gap Size'))
    fig.update_layout(title='Daily Gaps', height=400, template='plotly_dark')
    return fig


def create_price_velocity(prices):
    """35. Price Velocity"""
    velocity = np.diff(prices)
    fig = go.Figure()
    vel_colors = ['green' if v > 0 else 'red' for v in velocity]
    fig.add_trace(go.Bar(x=list(range(len(velocity))), y=velocity, marker_color=vel_colors, name='Velocity'))
    fig.update_layout(title='Price Velocity (Daily Changes)', height=400, template='plotly_dark')
    return fig


def create_rsi(prices):
    """36. RSI"""
    gains = np.maximum(np.diff(prices), 0)
    losses = np.maximum(-np.diff(prices), 0)
    avg_gain = pd.Series(gains).rolling(window=14).mean()
    avg_loss = pd.Series(losses).rolling(window=14).mean()
    rs = avg_gain / (avg_loss + 1e-10)
    rsi = 100 - (100 / (1 + rs))
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=rsi, mode='lines', name='RSI',
                             line=dict(color='gold', width=2)))
    fig.add_hline(y=70, line_dash='dash', line_color='red', annotation_text='Overbought')
    fig.add_hline(y=30, line_dash='dash', line_color='green', annotation_text='Oversold')
    fig.update_layout(title='Relative Strength Index (RSI)', height=400, template='plotly_dark')
    return fig


def create_macd(prices):
    """37. MACD"""
    ema12 = pd.Series(prices).ewm(span=12, adjust=False).mean()
    ema26 = pd.Series(prices).ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    histogram = macd - signal
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=macd, mode='lines', name='MACD',
                             line=dict(color='cyan', width=2)))
    fig.add_trace(go.Scatter(y=signal, mode='lines', name='Signal',
                             line=dict(color='orange', width=2)))
    fig.add_trace(go.Bar(y=histogram, name='Histogram', marker_color='gray'))
    fig.update_layout(title='MACD', height=400, template='plotly_dark')
    return fig


def create_bollinger_bandwidth(data):
    """38. Bollinger Bandwidth"""
    sma20 = data['Close'].rolling(window=20).mean()
    std20 = data['Close'].rolling(window=20).std()
    bb_upper = sma20 + (std20 * 2)
    bb_lower = sma20 - (std20 * 2)
    bandwidth = (bb_upper - bb_lower) / sma20 * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=bandwidth, mode='lines', name='BB Width',
                             line=dict(color='purple', width=2)))
    fig.update_layout(title='Bollinger Bandwidth (%)', height=400, template='plotly_dark')
    return fig


def create_atr(data):
    """39. Average True Range"""
    high_low = data['High'] - data['Low']
    high_close = np.abs(data['High'] - data['Close'].shift())
    low_close = np.abs(data['Low'] - data['Close'].shift())
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = true_range.rolling(window=14).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=atr, mode='lines', name='ATR',
                             line=dict(color='orange', width=2)))
    fig.update_layout(title='Average True Range (14-day)', height=400, template='plotly_dark')
    return fig


def create_obv(data):
    """40. On-Balance Volume"""
    obv = [0]
    for i in range(1, len(data)):
        if data['Close'].iloc[i] > data['Close'].iloc[i-1]:
            obv.append(obv[-1] + data['Volume'].iloc[i])
        elif data['Close'].iloc[i] < data['Close'].iloc[i-1]:
            obv.append(obv[-1] - data['Volume'].iloc[i])
        else:
            obv.append(obv[-1])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=obv, mode='lines', name='OBV',
                             line=dict(color='cyan', width=2)))
    fig.update_layout(title='On-Balance Volume', height=400, template='plotly_dark')
    return fig


def create_vwap(data):
    """41. Volume Weighted Average Price"""
    vwap = (data['Volume'] * (data['High'] + data['Low'] + data['Close']) / 3).cumsum() / data['Volume'].cumsum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=vwap, mode='lines', name='VWAP',
                             line=dict(color='yellow', width=2)))
    fig.update_layout(title='VWAP', height=400, template='plotly_dark')
    return fig


def create_stochastic(data):
    """42. Stochastic Oscillator"""
    low14 = data['Low'].rolling(window=14).min()
    high14 = data['High'].rolling(window=14).max()
    k = 100 * (data['Close'] - low14) / (high14 - low14)
    d = k.rolling(window=3).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=k, mode='lines', name='%K',
                             line=dict(color='cyan', width=2)))
    fig.add_trace(go.Scatter(y=d, mode='lines', name='%D',
                             line=dict(color='orange', width=2)))
    fig.add_hline(y=80, line_dash='dash', line_color='red')
    fig.add_hline(y=20, line_dash='dash', line_color='green')
    fig.update_layout(title='Stochastic Oscillator', height=400, template='plotly_dark')
    return fig


def create_williams_r(data):
    """43. Williams %R"""
    low14 = data['Low'].rolling(window=14).min()
    high14 = data['High'].rolling(window=14).max()
    williams_r = -100 * (high14 - data['Close']) / (high14 - low14)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=williams_r, mode='lines', name='Williams %R',
                             line=dict(color='magenta', width=2)))
    fig.add_hline(y=-20, line_dash='dash', line_color='red')
    fig.add_hline(y=-80, line_dash='dash', line_color='green')
    fig.update_layout(title='Williams %R', height=400, template='plotly_dark')
    return fig


def create_cci(data):
    """44. Commodity Channel Index"""
    tp = (data['High'] + data['Low'] + data['Close']) / 3
    sma_tp = tp.rolling(window=20).mean()
    mad = tp.rolling(window=20).apply(lambda x: np.abs(x - x.mean()).mean())
    cci = (tp - sma_tp) / (0.015 * mad)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cci, mode='lines', name='CCI',
                             line=dict(color='lime', width=2)))
    fig.add_hline(y=100, line_dash='dash', line_color='red')
    fig.add_hline(y=-100, line_dash='dash', line_color='green')
    fig.update_layout(title='Commodity Channel Index', height=400, template='plotly_dark')
    return fig


def create_mfi(data):
    """45. Money Flow Index"""
    tp = (data['High'] + data['Low'] + data['Close']) / 3
    mf = tp * data['Volume']
    positive_mf = mf.where(tp > tp.shift(1), 0).rolling(window=14).sum()
    negative_mf = mf.where(tp < tp.shift(1), 0).rolling(window=14).sum()
    mfi = 100 - (100 / (1 + positive_mf / negative_mf))
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=mfi, mode='lines', name='MFI',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=80, line_dash='dash', line_color='red')
    fig.add_hline(y=20, line_dash='dash', line_color='green')
    fig.update_layout(title='Money Flow Index', height=400, template='plotly_dark')
    return fig


def create_roc(prices):
    """46. Rate of Change"""
    roc = pd.Series(prices).pct_change(periods=10) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=roc, mode='lines', name='ROC',
                             line=dict(color='orange', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Rate of Change (10-day)', height=400, template='plotly_dark')
    return fig


def create_tema(prices):
    """47. Triple Exponential Moving Average"""
    ema1 = pd.Series(prices).ewm(span=10, adjust=False).mean()
    ema2 = ema1.ewm(span=10, adjust=False).mean()
    ema3 = ema2.ewm(span=10, adjust=False).mean()
    tema = 3 * ema1 - 3 * ema2 + ema3
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=prices, mode='lines', name='Price',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=tema, mode='lines', name='TEMA',
                             line=dict(color='cyan', width=2)))
    fig.update_layout(title='Triple EMA', height=400, template='plotly_dark')
    return fig


def create_dema(prices):
    """48. Double Exponential Moving Average"""
    ema = pd.Series(prices).ewm(span=20, adjust=False).mean()
    dema = 2 * ema - ema.ewm(span=20, adjust=False).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=prices, mode='lines', name='Price',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=dema, mode='lines', name='DEMA',
                             line=dict(color='yellow', width=2)))
    fig.update_layout(title='Double EMA', height=400, template='plotly_dark')
    return fig


def create_keltner_channels(data):
    """49. Keltner Channels"""
    ema20 = data['Close'].ewm(span=20, adjust=False).mean()
    atr = (data['High'] - data['Low']).rolling(window=10).mean()
    upper = ema20 + 2 * atr
    lower = ema20 - 2 * atr
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=ema20, mode='lines', name='EMA20',
                             line=dict(color='blue', width=2)))
    fig.add_trace(go.Scatter(y=upper, mode='lines', name='Upper',
                             line=dict(color='orange', dash='dash')))
    fig.add_trace(go.Scatter(y=lower, mode='lines', name='Lower',
                             line=dict(color='orange', dash='dash'),
                             fill='tonexty', fillcolor='rgba(255,165,0,0.1)'))
    fig.update_layout(title='Keltner Channels', height=400, template='plotly_dark')
    return fig


def create_donchian_channels(data):
    """50. Donchian Channels"""
    upper = data['High'].rolling(window=20).max()
    lower = data['Low'].rolling(window=20).min()
    middle = (upper + lower) / 2
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=upper, mode='lines', name='Upper',
                             line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(y=middle, mode='lines', name='Middle',
                             line=dict(color='yellow', width=2)))
    fig.add_trace(go.Scatter(y=lower, mode='lines', name='Lower',
                             line=dict(color='green', width=2),
                             fill='tonexty', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Donchian Channels', height=400, template='plotly_dark')
    return fig


def create_pivot_points(data):
    """51. Pivot Points"""
    pivot = (data['High'].shift(1) + data['Low'].shift(1) + data['Close'].shift(1)) / 3
    r1 = 2 * pivot - data['Low'].shift(1)
    s1 = 2 * pivot - data['High'].shift(1)
    r2 = pivot + (data['High'].shift(1) - data['Low'].shift(1))
    s2 = pivot - (data['High'].shift(1) - data['Low'].shift(1))
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=pivot, mode='lines', name='Pivot',
                             line=dict(color='yellow', width=2)))
    fig.add_trace(go.Scatter(y=r1, mode='lines', name='R1',
                             line=dict(color='red', width=1, dash='dash')))
    fig.add_trace(go.Scatter(y=s1, mode='lines', name='S1',
                             line=dict(color='green', width=1, dash='dash')))
    fig.update_layout(title='Pivot Points', height=400, template='plotly_dark')
    return fig


def create_fibonacci_retracement(prices):
    """52. Fibonacci Retracement"""
    max_price = max(prices)
    min_price = min(prices)
    diff = max_price - min_price
    
    levels = {
        '0%': max_price,
        '23.6%': max_price - 0.236 * diff,
        '38.2%': max_price - 0.382 * diff,
        '50%': max_price - 0.5 * diff,
        '61.8%': max_price - 0.618 * diff,
        '100%': min_price
    }
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=prices, mode='lines', name='Price',
                             line=dict(color='white', width=1)))
    colors = ['yellow', 'orange', 'red', 'purple', 'blue', 'green']
    for (level, price), color in zip(levels.items(), colors):
        fig.add_hline(y=price, line_dash='dash', line_color=color,
                     annotation_text=level)
    fig.update_layout(title='Fibonacci Retracement', height=400, template='plotly_dark')
    return fig


def create_ichimoku(data):
    """53. Ichimoku Cloud"""
    high9 = data['High'].rolling(window=9).max()
    low9 = data['Low'].rolling(window=9).min()
    tenkan = (high9 + low9) / 2
    
    high26 = data['High'].rolling(window=26).max()
    low26 = data['Low'].rolling(window=26).min()
    kijun = (high26 + low26) / 2
    
    senkou_a = ((tenkan + kijun) / 2).shift(26)
    
    high52 = data['High'].rolling(window=52).max()
    low52 = data['Low'].rolling(window=52).min()
    senkou_b = ((high52 + low52) / 2).shift(26)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=tenkan, mode='lines', name='Tenkan',
                             line=dict(color='blue', width=1)))
    fig.add_trace(go.Scatter(y=kijun, mode='lines', name='Kijun',
                             line=dict(color='red', width=1)))
    fig.add_trace(go.Scatter(y=senkou_a, mode='lines', name='Senkou A',
                             line=dict(color='green', width=1)))
    fig.add_trace(go.Scatter(y=senkou_b, mode='lines', name='Senkou B',
                             line=dict(color='red', width=1),
                             fill='tonexty', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Ichimoku Cloud', height=400, template='plotly_dark')
    return fig


def create_parabolic_sar(data):
    """54. Parabolic SAR"""
    # Simplified SAR calculation
    sar = data['Close'].copy()
    ep = data['High'].iloc[0]
    af = 0.02
    trend = 1
    
    for i in range(1, len(data)):
        if trend == 1:
            sar.iloc[i] = sar.iloc[i-1] + af * (ep - sar.iloc[i-1])
            if data['Low'].iloc[i] < sar.iloc[i]:
                trend = -1
                sar.iloc[i] = ep
                ep = data['Low'].iloc[i]
                af = 0.02
            else:
                if data['High'].iloc[i] > ep:
                    ep = data['High'].iloc[i]
                    af = min(af + 0.02, 0.2)
        else:
            sar.iloc[i] = sar.iloc[i-1] + af * (ep - sar.iloc[i-1])
            if data['High'].iloc[i] > sar.iloc[i]:
                trend = 1
                sar.iloc[i] = ep
                ep = data['High'].iloc[i]
                af = 0.02
            else:
                if data['Low'].iloc[i] < ep:
                    ep = data['Low'].iloc[i]
                    af = min(af + 0.02, 0.2)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=sar, mode='markers', name='SAR',
                             marker=dict(size=3, color='cyan')))
    fig.update_layout(title='Parabolic SAR', height=400, template='plotly_dark')
    return fig


def create_adx(data):
    """55. Average Directional Index"""
    plus_dm = data['High'].diff()
    minus_dm = -data['Low'].diff()
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    tr = pd.concat([data['High'] - data['Low'],
                    abs(data['High'] - data['Close'].shift()),
                    abs(data['Low'] - data['Close'].shift())], axis=1).max(axis=1)
    
    plus_di = 100 * (plus_dm.rolling(window=14).mean() / tr.rolling(window=14).mean())
    minus_di = 100 * (minus_dm.rolling(window=14).mean() / tr.rolling(window=14).mean())
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    adx = dx.rolling(window=14).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=adx, mode='lines', name='ADX',
                             line=dict(color='yellow', width=2)))
    fig.add_trace(go.Scatter(y=plus_di, mode='lines', name='+DI',
                             line=dict(color='green', width=1)))
    fig.add_trace(go.Scatter(y=minus_di, mode='lines', name='-DI',
                             line=dict(color='red', width=1)))
    fig.update_layout(title='Average Directional Index', height=400, template='plotly_dark')
    return fig


def create_aroon(data):
    """56. Aroon Indicator"""
    aroon_up = data['High'].rolling(window=25).apply(lambda x: x.argmax() / 25 * 100)
    aroon_down = data['Low'].rolling(window=25).apply(lambda x: x.argmin() / 25 * 100)
    aroon_osc = aroon_up - aroon_down
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=aroon_up, mode='lines', name='Aroon Up',
                             line=dict(color='green', width=2)))
    fig.add_trace(go.Scatter(y=aroon_down, mode='lines', name='Aroon Down',
                             line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(y=aroon_osc, mode='lines', name='Aroon Osc',
                             line=dict(color='cyan', width=2)))
    fig.update_layout(title='Aroon Indicator', height=400, template='plotly_dark')
    return fig


def create_trix(prices):
    """57. TRIX"""
    ema1 = pd.Series(prices).ewm(span=15, adjust=False).mean()
    ema2 = ema1.ewm(span=15, adjust=False).mean()
    ema3 = ema2.ewm(span=15, adjust=False).mean()
    trix = ema3.pct_change() * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=trix, mode='lines', name='TRIX',
                             line=dict(color='magenta', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='TRIX', height=400, template='plotly_dark')
    return fig


def create_ultimate_oscillator(data):
    """58. Ultimate Oscillator"""
    bp = data['Close'] - pd.concat([data['Low'], data['Close'].shift()], axis=1).min(axis=1)
    tr = pd.concat([data['High'] - data['Low'],
                    abs(data['High'] - data['Close'].shift()),
                    abs(data['Low'] - data['Close'].shift())], axis=1).max(axis=1)
    
    avg7 = bp.rolling(window=7).sum() / tr.rolling(window=7).sum()
    avg14 = bp.rolling(window=14).sum() / tr.rolling(window=14).sum()
    avg28 = bp.rolling(window=28).sum() / tr.rolling(window=28).sum()
    
    uo = 100 * (4 * avg7 + 2 * avg14 + avg28) / 7
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=uo, mode='lines', name='UO',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=70, line_dash='dash', line_color='red')
    fig.add_hline(y=30, line_dash='dash', line_color='green')
    fig.update_layout(title='Ultimate Oscillator', height=400, template='plotly_dark')
    return fig


def create_cmf(data):
    """59. Chaikin Money Flow"""
    mf_multiplier = ((data['Close'] - data['Low']) - (data['High'] - data['Close'])) / (data['High'] - data['Low'])
    mf_volume = mf_multiplier * data['Volume']
    cmf = mf_volume.rolling(window=20).sum() / data['Volume'].rolling(window=20).sum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cmf, mode='lines', name='CMF',
                             line=dict(color='lime', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Chaikin Money Flow', height=400, template='plotly_dark')
    return fig


def create_force_index(data):
    """60. Force Index"""
    fi = data['Close'].diff() * data['Volume']
    fi_13 = fi.ewm(span=13, adjust=False).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=fi_13, mode='lines', name='Force Index',
                             line=dict(color='orange', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Force Index (13)', height=400, template='plotly_dark')
    return fig


def create_eom(data):
    """61. Ease of Movement"""
    dm = ((data['High'] + data['Low']) / 2 - (data['High'].shift() + data['Low'].shift()) / 2)
    br = data['Volume'] / (data['High'] - data['Low']) / 1e6
    eom = dm / br
    eom_14 = eom.rolling(window=14).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=eom_14, mode='lines', name='EOM',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Ease of Movement', height=400, template='plotly_dark')
    return fig


def create_vortex(data):
    """62. Vortex Indicator"""
    tr = pd.concat([data['High'] - data['Low'],
                    abs(data['High'] - data['Close'].shift()),
                    abs(data['Low'] - data['Close'].shift())], axis=1).max(axis=1)
    
    vm_plus = abs(data['High'] - data['Low'].shift())
    vm_minus = abs(data['Low'] - data['High'].shift())
    
    vi_plus = vm_plus.rolling(window=14).sum() / tr.rolling(window=14).sum()
    vi_minus = vm_minus.rolling(window=14).sum() / tr.rolling(window=14).sum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=vi_plus, mode='lines', name='VI+',
                             line=dict(color='green', width=2)))
    fig.add_trace(go.Scatter(y=vi_minus, mode='lines', name='VI-',
                             line=dict(color='red', width=2)))
    fig.update_layout(title='Vortex Indicator', height=400, template='plotly_dark')
    return fig


def create_kst(prices):
    """63. Know Sure Thing"""
    roc1 = pd.Series(prices).pct_change(periods=10) * 100
    roc2 = pd.Series(prices).pct_change(periods=15) * 100
    roc3 = pd.Series(prices).pct_change(periods=20) * 100
    roc4 = pd.Series(prices).pct_change(periods=30) * 100
    
    kst = roc1.rolling(window=10).mean() + roc2.rolling(window=10).mean() * 2 + \
          roc3.rolling(window=10).mean() * 3 + roc4.rolling(window=15).mean() * 4
    signal = kst.rolling(window=9).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=kst, mode='lines', name='KST',
                             line=dict(color='cyan', width=2)))
    fig.add_trace(go.Scatter(y=signal, mode='lines', name='Signal',
                             line=dict(color='orange', width=2)))
    fig.update_layout(title='Know Sure Thing', height=400, template='plotly_dark')
    return fig


def create_coppock(prices):
    """64. Coppock Curve"""
    roc1 = pd.Series(prices).pct_change(periods=14) * 100
    roc2 = pd.Series(prices).pct_change(periods=11) * 100
    coppock = (roc1 + roc2).ewm(span=10, adjust=False).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=coppock, mode='lines', name='Coppock',
                             line=dict(color='magenta', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Coppock Curve', height=400, template='plotly_dark')
    return fig


def create_chande_momentum(prices):
    """65. Chande Momentum Oscillator"""
    diff = pd.Series(prices).diff()
    up_sum = diff.where(diff > 0, 0).rolling(window=14).sum()
    down_sum = (-diff).where(diff < 0, 0).rolling(window=14).sum()
    cmo = 100 * (up_sum - down_sum) / (up_sum + down_sum)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=cmo, mode='lines', name='CMO',
                             line=dict(color='yellow', width=2)))
    fig.add_hline(y=50, line_dash='dash', line_color='red')
    fig.add_hline(y=-50, line_dash='dash', line_color='green')
    fig.update_layout(title='Chande Momentum Oscillator', height=400, template='plotly_dark')
    return fig


def create_detrended_price(prices):
    """66. Detrended Price Oscillator"""
    sma = pd.Series(prices).rolling(window=20).mean()
    dpo = pd.Series(prices) - sma.shift(10)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=dpo, mode='lines', name='DPO',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Detrended Price Oscillator', height=400, template='plotly_dark')
    return fig


def create_price_channel(data):
    """67. Price Channel"""
    upper = data['High'].rolling(window=20).max()
    lower = data['Low'].rolling(window=20).min()
    middle = (upper + lower) / 2
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=upper, mode='lines', name='Upper',
                             line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(y=middle, mode='lines', name='Middle',
                             line=dict(color='yellow', width=2)))
    fig.add_trace(go.Scatter(y=lower, mode='lines', name='Lower',
                             line=dict(color='green', width=2),
                             fill='tonexty', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Price Channel (20)', height=400, template='plotly_dark')
    return fig


def create_mass_index(data):
    """68. Mass Index"""
    ema1 = (data['High'] - data['Low']).ewm(span=9, adjust=False).mean()
    ema2 = ema1.ewm(span=9, adjust=False).mean()
    mass = ema1 / ema2
    mass_sum = mass.rolling(window=25).sum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=mass_sum, mode='lines', name='Mass Index',
                             line=dict(color='orange', width=2)))
    fig.add_hline(y=27, line_dash='dash', line_color='red')
    fig.add_hline(y=26.5, line_dash='dash', line_color='green')
    fig.update_layout(title='Mass Index', height=400, template='plotly_dark')
    return fig


def create_elder_ray(data):
    """69. Elder Ray Index"""
    ema13 = data['Close'].ewm(span=13, adjust=False).mean()
    bull_power = data['High'] - ema13
    bear_power = data['Low'] - ema13
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=bull_power, mode='lines', name='Bull Power',
                             line=dict(color='green', width=2)))
    fig.add_trace(go.Scatter(y=bear_power, mode='lines', name='Bear Power',
                             line=dict(color='red', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Elder Ray Index', height=400, template='plotly_dark')
    return fig


def create_rvi(data):
    """70. Relative Volatility Index"""
    close_change = data['Close'].diff()
    std_up = close_change.where(close_change > 0, 0).rolling(window=10).std()
    std_down = (-close_change).where(close_change < 0, 0).rolling(window=10).std()
    rvi = 100 * std_up / (std_up + std_down)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=rvi, mode='lines', name='RVI',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=50, line_dash='dash', line_color='white')
    fig.update_layout(title='Relative Volatility Index', height=400, template='plotly_dark')
    return fig


def create_price_volume_trend(data):
    """71. Price Volume Trend"""
    pvt = (data['Close'].pct_change() * data['Volume']).cumsum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=pvt, mode='lines', name='PVT',
                             line=dict(color='lime', width=2)))
    fig.update_layout(title='Price Volume Trend', height=400, template='plotly_dark')
    return fig


def create_negative_volume_index(data):
    """72. Negative Volume Index"""
    nvi = [1000]
    for i in range(1, len(data)):
        if data['Volume'].iloc[i] < data['Volume'].iloc[i-1]:
            nvi.append(nvi[-1] * (1 + data['Close'].pct_change().iloc[i]))
        else:
            nvi.append(nvi[-1])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=nvi, mode='lines', name='NVI',
                             line=dict(color='orange', width=2)))
    fig.update_layout(title='Negative Volume Index', height=400, template='plotly_dark')
    return fig


def create_positive_volume_index(data):
    """73. Positive Volume Index"""
    pvi = [1000]
    for i in range(1, len(data)):
        if data['Volume'].iloc[i] > data['Volume'].iloc[i-1]:
            pvi.append(pvi[-1] * (1 + data['Close'].pct_change().iloc[i]))
        else:
            pvi.append(pvi[-1])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=pvi, mode='lines', name='PVI',
                             line=dict(color='magenta', width=2)))
    fig.update_layout(title='Positive Volume Index', height=400, template='plotly_dark')
    return fig


def create_volume_weighted_macd(data):
    """74. Volume Weighted MACD"""
    vw_price = (data['Close'] * data['Volume']) / data['Volume'].rolling(window=20).mean()
    ema12 = vw_price.ewm(span=12, adjust=False).mean()
    ema26 = vw_price.ewm(span=26, adjust=False).mean()
    vw_macd = ema12 - ema26
    signal = vw_macd.ewm(span=9, adjust=False).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=vw_macd, mode='lines', name='VW MACD',
                             line=dict(color='cyan', width=2)))
    fig.add_trace(go.Scatter(y=signal, mode='lines', name='Signal',
                             line=dict(color='orange', width=2)))
    fig.update_layout(title='Volume Weighted MACD', height=400, template='plotly_dark')
    return fig


def create_price_rate_of_change(prices):
    """75. Price Rate of Change (Multiple Periods)"""
    roc5 = pd.Series(prices).pct_change(periods=5) * 100
    roc10 = pd.Series(prices).pct_change(periods=10) * 100
    roc20 = pd.Series(prices).pct_change(periods=20) * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=roc5, mode='lines', name='ROC 5',
                             line=dict(color='cyan', width=1)))
    fig.add_trace(go.Scatter(y=roc10, mode='lines', name='ROC 10',
                             line=dict(color='yellow', width=1)))
    fig.add_trace(go.Scatter(y=roc20, mode='lines', name='ROC 20',
                             line=dict(color='magenta', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Price Rate of Change (Multi-Period)', height=400, template='plotly_dark')
    return fig


def create_volatility_ratio(data):
    """76. Volatility Ratio"""
    short_vol = data['Close'].rolling(window=5).std()
    long_vol = data['Close'].rolling(window=20).std()
    vol_ratio = short_vol / long_vol
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=vol_ratio, mode='lines', name='Vol Ratio',
                             line=dict(color='cyan', width=2)))
    fig.add_hline(y=1, line_dash='dash', line_color='white')
    fig.update_layout(title='Volatility Ratio (5/20)', height=400, template='plotly_dark')
    return fig


def create_price_envelope(data):
    """77. Price Envelope"""
    sma20 = data['Close'].rolling(window=20).mean()
    upper = sma20 * 1.02
    lower = sma20 * 0.98
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=data['Close'], mode='lines', name='Close',
                             line=dict(color='white', width=1)))
    fig.add_trace(go.Scatter(y=sma20, mode='lines', name='SMA20',
                             line=dict(color='blue', width=2)))
    fig.add_trace(go.Scatter(y=upper, mode='lines', name='Upper (2%)',
                             line=dict(color='red', dash='dash')))
    fig.add_trace(go.Scatter(y=lower, mode='lines', name='Lower (2%)',
                             line=dict(color='green', dash='dash'),
                             fill='tonexty', fillcolor='rgba(0,255,0,0.1)'))
    fig.update_layout(title='Price Envelope (2%)', height=400, template='plotly_dark')
    return fig


def create_relative_volume(data):
    """78. Relative Volume"""
    avg_volume = data['Volume'].rolling(window=20).mean()
    rel_volume = data['Volume'] / avg_volume
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data.index, y=rel_volume, marker_color='cyan', name='Rel Volume'))
    fig.add_hline(y=1, line_dash='dash', line_color='white')
    fig.update_layout(title='Relative Volume (20-day Avg)', height=400, template='plotly_dark')
    return fig


def create_volume_oscillator(data):
    """79. Volume Oscillator"""
    short_vol = data['Volume'].rolling(window=5).mean()
    long_vol = data['Volume'].rolling(window=20).mean()
    vol_osc = (short_vol - long_vol) / long_vol * 100
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(y=vol_osc, mode='lines', name='Vol Osc',
                             line=dict(color='lime', width=2)))
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.update_layout(title='Volume Oscillator', height=400, template='plotly_dark')
    return fig


def create_price_density(prices):
    """80. Price Density (Kernel Density)"""
    from scipy.stats import gaussian_kde
    
    kde = gaussian_kde(prices)
    x_range = np.linspace(min(prices), max(prices), 100)
    density = kde(x_range)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x_range, y=density, mode='lines', name='Density',
                             line=dict(color='cyan', width=2), fill='tozeroy',
                             fillcolor='rgba(0,255,255,0.2)'))
    fig.update_layout(title='Price Density Distribution', height=400, template='plotly_dark')
    return fig


def create_all_charts(data, prices, spreads, returns, inventory=None, pnl=None, trades_list=None, calibration_results=None, model=None, gamma=None, sigma=None):
    """Create all 80+ charts"""
    charts = {}
    
    # Market Data Charts (1-20)
    charts['price_bollinger'] = create_price_chart(data)
    charts['candlestick'] = create_candlestick_chart(data.tail(20), "Last 20 Days")
    charts['volume'] = create_volume_analysis(data)
    charts['returns_dist'] = create_returns_distribution(prices)
    charts['volatility'] = create_volatility_chart(prices)
    charts['cumulative_returns'] = create_cumulative_returns(prices)
    charts['bid_ask_spreads'] = create_bid_ask_spreads_chart(spreads)
    charts['drawdown'] = create_drawdown_chart(prices)
    charts['autocorrelation'] = create_autocorrelation_chart(prices)
    charts['price_levels'] = create_price_levels_distribution(prices)
    charts['spread_efficiency'] = create_spread_efficiency_chart(spreads, returns)
    charts['rolling_sharpe'] = create_rolling_sharpe(prices)
    charts['realized_variance'] = create_realized_variance(prices)
    charts['bid_ask_dynamics'] = create_bid_ask_dynamics(prices, spreads)
    charts['price_momentum'] = create_price_momentum(prices)
    charts['volume_profile'] = create_volume_profile(data)
    charts['price_acceleration'] = create_price_acceleration(prices)
    charts['volatility_regimes'] = create_volatility_regimes(returns)
    charts['price_range'] = create_price_range(data)
    charts['cumulative_volume'] = create_cumulative_volume(data)
    
    # Technical Indicators (21-40)
    charts['liquidity'] = create_liquidity_analysis(spreads, data['Volume'].values)
    charts['intraday_vol'] = create_intraday_volatility(data)
    charts['gaps'] = create_gap_analysis(data)
    charts['velocity'] = create_price_velocity(prices)
    charts['rsi'] = create_rsi(prices)
    charts['macd'] = create_macd(prices)
    charts['bb_width'] = create_bollinger_bandwidth(data)
    charts['atr'] = create_atr(data)
    charts['obv'] = create_obv(data)
    charts['vwap'] = create_vwap(data)
    charts['stochastic'] = create_stochastic(data)
    charts['williams_r'] = create_williams_r(data)
    charts['cci'] = create_cci(data)
    charts['mfi'] = create_mfi(data)
    charts['roc'] = create_roc(prices)
    charts['tema'] = create_tema(prices)
    charts['dema'] = create_dema(prices)
    charts['keltner'] = create_keltner_channels(data)
    charts['donchian'] = create_donchian_channels(data)
    charts['pivot'] = create_pivot_points(data)
    
    # Advanced Indicators (41-60)
    charts['fibonacci'] = create_fibonacci_retracement(prices)
    charts['ichimoku'] = create_ichimoku(data)
    charts['parabolic_sar'] = create_parabolic_sar(data)
    charts['adx'] = create_adx(data)
    charts['aroon'] = create_aroon(data)
    charts['trix'] = create_trix(prices)
    charts['ultimate_osc'] = create_ultimate_oscillator(data)
    charts['cmf'] = create_cmf(data)
    charts['force_index'] = create_force_index(data)
    charts['eom'] = create_eom(data)
    charts['vortex'] = create_vortex(data)
    charts['kst'] = create_kst(prices)
    charts['coppock'] = create_coppock(prices)
    charts['chande'] = create_chande_momentum(prices)
    charts['dpo'] = create_detrended_price(prices)
    charts['price_channel'] = create_price_channel(data)
    charts['mass_index'] = create_mass_index(data)
    charts['elder_ray'] = create_elder_ray(data)
    charts['rvi'] = create_rvi(data)
    charts['heatmap'] = create_heatmap_returns(prices)
    
    # Additional Visualizations (61-80)
    charts['price_volume_trend'] = create_price_volume_trend(data)
    charts['negative_volume_index'] = create_negative_volume_index(data)
    charts['positive_volume_index'] = create_positive_volume_index(data)
    charts['volume_weighted_macd'] = create_volume_weighted_macd(data)
    charts['price_rate_of_change'] = create_price_rate_of_change(prices)
    charts['volatility_ratio'] = create_volatility_ratio(data)
    charts['price_envelope'] = create_price_envelope(data)
    charts['relative_volume'] = create_relative_volume(data)
    charts['volume_oscillator'] = create_volume_oscillator(data)
    charts['price_density'] = create_price_density(prices)
    
    # Model & Backtest Charts (81-90)
    if inventory is not None and pnl is not None:
        charts['inventory_pnl'] = create_inventory_pnl(inventory, pnl)
        charts['inventory_dist'] = create_inventory_distribution(inventory)
        charts['pnl_dist'] = create_pnl_distribution(pnl)
    
    if trades_list:
        charts['trade_dist'] = create_trade_distribution(trades_list)
        charts['turnover'] = create_turnover_analysis(trades_list)
    
    if calibration_results:
        charts['mle_results'] = create_mle_analysis_chart(calibration_results)
    
    if model and gamma is not None and sigma is not None:
        charts['optimal_spreads'] = create_optimal_spreads_chart(prices, model, gamma, sigma)
        charts['reservation_price'] = create_reservation_price_chart(prices, model, gamma, sigma)
    
    if calibration_results and model:
        A = calibration_results.get('A', 1.0)
        k = calibration_results.get('k', 1.0)
        charts['order_intensity'] = create_order_intensity_chart(A, k, spreads)
        charts['spread_forecast'] = create_spread_forecast(spreads)
    
    return charts
