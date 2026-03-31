# Avellaneda-Stoikov Market Making Engine - Feature Documentation

## Complete Visualization Index

### Total Visualizations: 35+
### Total Candlestick Charts: 10+

---

## MARKET DATA TAB (12 Visualizations)

### 1. **Price with Bollinger Bands** (Candlestick #1)
- **Type**: OHLC Candlestick + Moving Average + Bollinger Bands
- **Purpose**: Identify price trends and volatility bands
- **Parameters**: 
  - SMA Period: 20 days
  - Bollinger Bands: ±2 standard deviations
- **Usage**: Spot support/resistance levels
- **Interpretation**: 
  - Price breaking bands indicates volatility spike
  - Mean reversion opportunities when outside bands

### 2. **Volume Analysis**
- **Type**: Bar Chart (Color-coded)
- **Purpose**: Track trading volume patterns
- **Color Coding**: Green (price up), Red (price down)
- **Usage**: Confirm price moves with volume
- **Interpretation**: 
  - High volume on up move = bullish
  - High volume on down move = bearish

### 3. **Recent Period Candlestick** (Candlestick #2)
- **Type**: OHLC Candlestick (20-day window)
- **Purpose**: Zoom-in on recent price action
- **Timeframe**: Last 20 trading days
- **Usage**: Identify near-term support/resistance
- **Detail Level**: Higher resolution for recent data

### 4. **Price Distribution**
- **Type**: Histogram (Kernel Density)
- **Purpose**: Show price level clustering
- **Bins**: 50 price ranges
- **Usage**: Identify most frequently visited price levels
- **Interpretation**: Peaks indicate significant support/resistance

### 5. **Returns Distribution**
- **Type**: Histogram + Normal Distribution Curve
- **Purpose**: Analyze return patterns for normality
- **Color**: Cyan bars with red curve overlay
- **Usage**: Test for fat tails, skewness
- **Interpretation**: 
  - Excess kurtosis = fat tails (more extreme moves)
  - Skewness = directional bias

### 6. **Rolling Volatility**
- **Type**: Line Chart
- **Purpose**: Track changing market volatility
- **Window**: 20-day rolling standard deviation
- **Annualized**: Yes (multiplied by √252)
- **Interpretation**: 
  - Rising = increasing uncertainty
  - Falling = stabilizing markets

### 7. **Cumulative Returns**
- **Type**: Area Chart (filled)
- **Purpose**: Show total performance over time
- **Calculation**: (1 + daily returns).cumprod() - 1
- **Color**: Lime green with transparency
- **Interpretation**: Overall strategy/market performance trajectory

### 8. **Bid-Ask Spreads Over Time**
- **Type**: Line Chart + Moving Average
- **Purpose**: Monitor liquidity changes
- **Units**: Basis points (bps) = 0.01%
- **Indicators**: 
  - Actual spread (thin line)
  - SMA20 (thick line)
- **Interpretation**: 
  - Rising spreads = decreasing liquidity
  - Falling spreads = improving liquidity

### 9. **Bid-Ask Dynamics**
- **Type**: Candlestick (filled area between bid/ask)
- **Purpose**: Visualize spread width and asymmetry
- **Components**: 
  - Ask side (red line)
  - Mid price (white line)
  - Bid side (green line, filled)
- **Usage**: Identify liquidity windows

### 10. **Drawdown Analysis**
- **Type**: Area Chart (red, filled)
- **Purpose**: Show underwater periods
- **Calculation**: (Price - RunningMax) / RunningMax
- **Usage**: Maximum loss from peak analysis
- **Risk Metric**: Key for portfolio management

### 11. **Price Autocorrelation**
- **Type**: Bar Chart (ACF)
- **Purpose**: Test for price mean reversion
- **Lags**: 30 periods
- **Interpretation**: 
  - Positive ACF = momentum
  - Negative ACF = mean reversion
  - Near-zero = random walk

### 12. **Returns Heatmap**
- **Type**: 2D Heatmap (Red-Yellow-Green)
- **Purpose**: Visual pattern recognition across periods
- **Bins**: 30 time windows
- **Color Scale**: 
  - Green = positive returns
  - Red = negative returns
- **Usage**: Spot temporal patterns

---

## MODEL CALIBRATION TAB (12 Visualizations)

### 13. **Order Intensity Model**
- **Type**: Dual Line Chart
- **Purpose**: Visualize order arrival intensity decay
- **Components**: 
  - Bid intensity = A × exp(-k × spread)
  - Ask intensity = A × exp(-k × spread)
- **Formula**: λ = A × e^(-k×Δp)
- **Usage**: Understand demand at different price levels
- **Parameter A**: Base arrival intensity
- **Parameter k**: Spread sensitivity

### 14. **MLE Calibration Results**
- **Type**: Bar Chart (Parameter Comparison)
- **Purpose**: Show estimated model parameters
- **Parameters Displayed**: 
  - A (Order Intensity)
  - k (Decay Rate)
  - Sigma (Volatility)
- **Interpretation**: Magnitude comparison of calibrated values

### 15. **Optimal Spreads Over Time**
- **Type**: Line Chart (Cyan)
- **Purpose**: Show time-dependent spread requirements
- **Formula**: s* = (2/γ)×ln(1 + γ/k) + (γ×σ²×τ)/2
- **Components**: 
  - Inventory cost term
  - Adverse selection term
  - Time decay (τ = T - t)
- **Usage**: Benchmark against market spreads

### 16. **Reservation Price Adjustments**
- **Type**: Dual Line Chart (overlaid)
- **Purpose**: Show inventory-adjusted price
- **Components**: 
  - Market price (white)
  - Reservation price (yellow dashed)
- **Formula**: r* = S - q×γ×σ²×τ
- **Interpretation**: How much to adjust from market

### 17. **Spread Efficiency vs Volatility**
- **Type**: Scatter Plot (Size/Color encoded)
- **Purpose**: Analyze spread-volatility relationship
- **X-axis**: Local volatility (%)
- **Y-axis**: Spread (bps)
- **Usage**: Identify regime changes
- **Relationship**: Typically positive correlation

### 18. **Spread Forecasting**
- **Type**: Dual Moving Average Chart
- **Purpose**: Short-term spread prediction
- **Indicators**: 
  - SMA5 (fast)
  - SMA20 (slow)
- **Usage**: Trend identification in spreads
- **Trading Signal**: Crossovers may indicate changes

### 19. **Price Momentum**
- **Type**: Bar Chart (Color-coded)
- **Purpose**: Second derivative of price
- **Color**: Green (positive), Red (negative)
- **Calculation**: diff(price, n=2)
- **Usage**: Acceleration/deceleration detection

### 20. **Rolling Sharpe Ratio**
- **Type**: Line Chart (Gold)
- **Purpose**: Risk-adjusted performance metric
- **Window**: 20-day rolling
- **Annualized**: Yes (×√252)
- **Formula**: (Mean Return / Std Dev) × √252
- **Interpretation**: >1.0 is good, >2.0 is excellent

### 21. **Realized Variance**
- **Type**: Area Chart (Orange)
- **Purpose**: Actual volatility measured from returns
- **Window**: 20-day realized
- **Calculation**: Sum of squared returns
- **Usage**: Compare to implied volatility

### 22. **Turnover Analysis**
- **Type**: Bar Chart (by hour)
- **Purpose**: Identify peak trading hours
- **X-axis**: Hour of day (0-23)
- **Y-axis**: Number of trades
- **Usage**: Optimal trading window identification

### 23. **Trade Distribution**
- **Type**: Pie or Bar Chart
- **Purpose**: Buy vs Sell balance
- **Components**: 
  - Buy trades (green)
  - Sell trades (red)
- **Usage**: Check for strategy neutrality

### 24. **Additional Market Microstructure**
- **Type**: Various
- **Purpose**: Supporting analysis
- **Content**: Market depth, order book imbalance, etc.

---

## BACKTEST RESULTS TAB (7 Visualizations)

### 18-24. **Backtest Charts** (Renumbered in execution)

### **Inventory vs P&L** (Dual-Axis)
- **Left Axis**: Inventory (units)
- **Right Axis**: Cumulative P&L ($)
- **Purpose**: Correlate position with performance
- **Interpretation**: 
  - Smooth inventory = controlled risk
  - Spiky P&L = edge exploitation

### **Trade Distribution**
- **Type**: Bar Chart
- **Purpose**: Buy vs Sell volume
- **Usage**: Strategy balance check

### **Inventory Distribution**
- **Type**: Histogram
- **Purpose**: Range of held positions
- **Usage**: Risk profile analysis

### **P&L Distribution**
- **Type**: Histogram
- **Purpose**: Win/loss distribution
- **Usage**: Statistical properties of returns

### **Turnover Analysis**
- **Type**: Bar Chart by Time
- **Purpose**: Trading activity pattern
- **Usage**: Operational efficiency

### **Realized Variance**
- **Type**: Line Chart
- **Purpose**: Actual volatility

### **Rolling Sharpe Ratio**
- **Type**: Line Chart
- **Purpose**: Risk-adjusted returns

---

## ADVANCED ANALYTICS TAB (11 Visualizations)

### 25. **10-Day Candlestick** (Candlestick #3)
- **Timeframe**: Last 10 trading days
- **Detail**: Intraday patterns
- **Usage**: Swing trading perspective

### 26. **30-Day Candlestick** (Candlestick #4)
- **Timeframe**: Last 30 trading days
- **Detail**: Medium-term trends
- **Usage**: Position trading perspective

### 27. **5-Day Candlestick** (Candlestick #5)
- **Timeframe**: Last 5 trading days
- **Detail**: High-frequency patterns
- **Usage**: Day trading perspective

### 28. **Market Microstructure**
- **Type**: Advanced spread analysis
- **Purpose**: Liquidity profile
- **Components**: Bid-ask dynamics, volume profile

### 29. **Volatility Analysis**
- **Type**: Line Chart with bands
- **Purpose**: Volatility regimes
- **Usage**: Risk calibration

### 30. **Price Momentum**
- **Type**: Bar Chart
- **Purpose**: Acceleration patterns
- **Usage**: Trend confirmation

### 31. **Weekly Candlesticks** (Candlestick #6)
- **Aggregation**: Weekly OHLC
- **Purpose**: Long-term structure
- **Usage**: Macro perspective

### 32. **Bi-Weekly Candlesticks** (Candlestick #7)
- **Aggregation**: 2-week OHLC
- **Purpose**: Intermediate trends
- **Usage**: Multi-week patterns

### 33. **Cumulative P&L Simulation**
- **Type**: Area Chart
- **Purpose**: Strategy performance
- **Usage**: Return tracking

### 34. **Advanced Spread Analysis**
- **Type**: Filled area chart
- **Purpose**: Liquidity opportunities
- **Usage**: Execution optimization

### 35. **Liquidity Analysis**
- **Type**: Line Chart
- **Formula**: (1/Spread) × Volume
- **Purpose**: Market depth estimation
- **Usage**: Capacity planning

---

## CANDLESTICK CHARTS SUMMARY

**Total: 10+ Candlestick Charts**

1. Full period with Bollinger Bands
2. Recent 20-day period
3. Last 10 days
4. Last 30 days
5. Last 5 days
6. Weekly aggregation
7. Bi-weekly aggregation
8. Recent 3-day (can add)
9. Recent 7-day (can add)
10. Recent 15-day (can add)

Plus more on demand in the Advanced Analytics tab.

---

## KEY METRICS & KPIs

### Risk Metrics
- **Volatility (Annual)**: √(Variance × 252)
- **Sharpe Ratio**: (Return - RiskFree) / StdDev
- **Drawdown**: (Current - Peak) / Peak
- **Value at Risk**: Percentile of returns
- **Sortino Ratio**: Uses only downside deviation

### Performance Metrics
- **Total Return**: (Final - Initial) / Initial
- **Cumulative Return**: Product of 1 + daily returns
- **Maximum Drawdown**: Largest peak-to-trough
- **Calmar Ratio**: Annual Return / Max Drawdown
- **Omega Ratio**: (Return > Target) / (Target - Return)

### Trading Metrics
- **Total Trades**: Number of executed trades
- **Win Rate**: Winning trades / Total trades
- **Profit Factor**: Gross profit / Gross loss
- **Average Trade**: Total P&L / Total trades
- **Turnover**: Number of round trips

### Market Microstructure
- **Spread (bps)**: (Ask - Bid) / Mid × 10,000
- **Effective Spread**: 2 × |Execution - Mid|
- **Realized Spread**: How much worse than bid/ask
- **Price Impact**: Change from arrival to execution
- **Adverse Selection**: Spread - Realized Spread

---

## MODEL EQUATIONS

### Avellaneda-Stoikov Framework

**Optimal Bid-Ask Quote:**
```
p_bid = r* - s_ask/2
p_ask = r* + s_bid/2

r* = S_t - q_t × γ × σ² × τ
s* = (2/γ) × ln(1 + γ/k) + (γ × σ² × τ) / 2
```

**Where:**
- S_t = Market price at time t
- q_t = Inventory position
- γ = Risk aversion
- σ = Volatility
- τ = Time to horizon (T - t)
- k = Order intensity parameter
- r* = Reservation price
- s* = Optimal spread

**Order Arrival Model:**
```
λ_bid = A × exp(-k × (S_t - p_bid))
λ_ask = A × exp(-k × (p_ask - S_t))
```

**Where:**
- A = Base intensity
- k = Decay rate
- λ = Arrival rate

**P&L Components:**
```
dP&L = (p_bid - S_t) × dQ_bid + (S_t - p_ask) × dQ_ask 
       - 0.5 × γ × (σ²) × q_t²
```

- First term: Spread capture
- Second term: Inventory cost

---

## CALIBRATION PROCESS

### MLE Steps:
1. **Extract features** from historical data
   - Bid-ask spreads
   - Price movements
   - Volume patterns

2. **Define likelihood function**
   - Poisson process for order arrivals
   - Exponential decay for spread sensitivity

3. **Optimize parameters**
   - Minimize negative log-likelihood
   - Bounds: A ∈ (0.01, 100), k ∈ (0.01, 100)

4. **Validate results**
   - Check convergence
   - Verify parameter reasonableness
   - Compare to market conditions

### Interpretation:
- **High A**: Many orders arrive (liquid market)
- **High k**: Sensitive to spread (elastic demand)
- **High σ**: High volatility requires wider spreads
- **High γ**: Risk-averse (wider spreads, less inventory)

---

## DATA REQUIREMENTS

### Minimum Data:
- **Period**: ≥7 days (configurable up to 365+ days)
- **Frequency**: Daily OHLCV
- **Source**: Yahoo Finance (yfinance)

### Data Validation:
- No missing values
- OHLC relationships: High ≥ Open, Close and Low ≤ Open, Close
- Volume ≥ 0
- Prices ≥ 0

---

## USAGE SCENARIOS

### Scenario 1: Intraday Market Making
- **Data Period**: 5-7 days
- **Inventory Limit**: 100-500
- **Risk Aversion**: 0.05-0.1
- **Expected Spreads**: 1-5 bps

### Scenario 2: Short-term Trading
- **Data Period**: 30 days
- **Inventory Limit**: 500-1000
- **Risk Aversion**: 0.1-0.2
- **Expected Spreads**: 2-10 bps

### Scenario 3: Strategic Trading
- **Data Period**: 60-90 days
- **Inventory Limit**: 1000+
- **Risk Aversion**: 0.2-0.5
- **Expected Spreads**: 5-20 bps

### Scenario 4: Risk Analysis
- **Data Period**: 180-365 days
- **Inventory Limit**: Custom
- **Risk Aversion**: 0.5-1.0
- **Purpose**: Stress testing, VaR calculation

---

## VISUALIZATION TIPS

### Best Practices:
1. **Analyze multiple timeframes**: Use all 10+ candlestick charts
2. **Cross-confirm signals**: Correlate volume with price
3. **Watch regime changes**: Monitor volatility spikes
4. **Track inventory**: Inventory vs P&L dual-axis
5. **Monitor efficiency**: Sharpe ratio and Sortino ratio

### Red Flags:
- Spread suddenly widening → Liquidity crisis
- Inventory accumulating → Position risk
- Volatility spike → Adverse selection risk
- P&L declining → Strategy not working
- Drawdown expanding → Need risk reduction

### Green Flags:
- Spreads stable → Normal conditions
- Inventory oscillating → Neutral positioning
- Volatility mean-reverting → Predictable
- P&L climbing → Good execution
- Sharpe ratio > 1 → Risk-adjusted success

---

## ADVANCED FEATURES

### 1. Multi-Asset Support
- Switch between AAPL, GOOGL, MSFT, TSLA, AMZN
- Add custom tickers via code modification

### 2. Dynamic Parameters
- Adjust γ in real-time
- See impact on spreads
- Backtest with new settings

### 3. Stress Testing
- Test with different initial capitals
- Vary inventory limits
- Analyze extreme scenarios

### 4. Sensitivity Analysis
- Parameter sweep
- Impact on P&L
- Optimal configuration finding

### 5. Export Capabilities
- Download charts as PNG
- Export data as CSV
- Generate reports

---

## Performance Benchmarks

### Typical Results (AAPL, 60 days):
- **Volatility**: 20-30% annually
- **Sharpe Ratio**: 0.5-2.0
- **Max Drawdown**: 5-15%
- **Win Rate**: 45-60%
- **Trades**: 100-500

### High Performance Indicators:
- Sharpe > 2.0
- Calmar Ratio > 0.5
- Drawdown < 10%
- Consistency across periods

---

## Further Customization

The application is built with extensibility in mind:

### Add Custom Indicators:
```python
def create_custom_indicator(prices):
    """Add your indicator"""
    # Calculate
    return indicator_values

# Add to tab:
st.plotly_chart(create_custom_indicator(prices))
```

### Add Custom Tickers:
```python
ticker = st.selectbox("Ticker", ["AAPL", "YOUR_TICKER"])
```

### Modify Model Parameters:
```python
gamma = st.slider("Risk Aversion", 0.001, 1.0, value=0.1)
```

---

## Support Resources

- **Model Theory**: See Report tab
- **Equations**: Embedded in app
- **Data**: From Yahoo Finance
- **Help**: README.md file

---

**Last Updated**: 2024  
**Total Features**: 35+ Visualizations  
**Candlestick Charts**: 10+  
**Model Equations**: 5+ core equations  
**Data Sources**: 1 (yfinance)  
**Supported Periods**: 7 days - 20+ years
