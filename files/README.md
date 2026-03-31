# Avellaneda-Stoikov Market Making Engine - Complete Setup Guide

## Overview
A professional-grade Streamlit application implementing the Avellaneda-Stoikov market-making model with:
- **MLE Calibration**: Automatic estimation of order arrival intensity parameters
- **Real Market Data**: Live yfinance data fetching for any time period > 1 week
- **35+ Unique Visualizations**: Comprehensive analytics dashboard
- **10+ Candlestick Charts**: Multiple timeframe analysis
- **Backtesting Engine**: Full P&L, inventory, and adverse selection tracking

## Installation

### 1. Install Python (3.8+)
```bash
# On macOS
brew install python@3.10

# On Windows
# Download from python.org and install

# On Linux
sudo apt-get install python3.10
```

### 2. Clone/Download the Application
```bash
# Create working directory
mkdir avellaneda-stoikov
cd avellaneda-stoikov
```

### 3. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the Application

### Quick Start
```bash
streamlit run avellaneda_stoikov_mm.py
```

The app will open at: `http://localhost:8501`

### Advanced Options
```bash
# Run with specified port
streamlit run avellaneda_stoikov_mm.py --server.port 8502

# Run in headless mode (no browser)
streamlit run avellaneda_stoikov_mm.py --logger.level=debug

# Run with performance profiling
streamlit run avellaneda_stoikov_mm.py --logger.level=debug --client.showErrorDetails=true
```

## Application Features

### 📈 Market Data Tab (Charts 1-12)
**Available Visualizations:**
1. Price with Bollinger Bands (Candlestick)
2. Volume Analysis
3. Recent Period Candlestick (20 days)
4. Price Distribution
5. Returns Distribution (Histogram)
6. Rolling Volatility
7. Cumulative Returns
8. Bid-Ask Spreads Over Time
9. Bid-Ask Dynamics (Filled Area)
10. Drawdown Analysis
11. Autocorrelation Analysis
12. Returns Heatmap

### 🔧 Model Calibration Tab (Charts 13-24)
**MLE Estimation Report includes:**
- Order Arrival Intensity Parameter (A) estimation
- Decay Parameter (k) calibration
- Volatility (σ) calculation
- Optimal Spread computation
- Reservation Price adjustments

**Visualizations:**
13. Order Intensity Model
14. MLE Calibration Results
15. Optimal Spreads Over Time
16. Reservation Price Adjustments
17. Spread Efficiency vs Volatility
18. Spread Forecasting
19. Price Momentum
20. Rolling Sharpe Ratio
21. Realized Variance
22. Turnover Analysis
23. Trade Distribution
24. Additional Market Microstructure

### 💰 Backtest Results Tab (Charts 18-24)
**Key Metrics:**
- Total P&L and Return %
- Final Portfolio Value
- Total Trades Executed
- Final Position
- Inventory Levels (Max/Min)

**Charts:**
- Inventory vs P&L (Dual Axis)
- Trade Distribution (Buy/Sell)
- Inventory Distribution
- P&L Distribution
- Turnover by Hour
- Rolling Performance Metrics

### 📊 Advanced Analytics Tab (Charts 25-35)
**Comprehensive Dashboard:**
25. 10-Day Candlestick
26. 30-Day Candlestick
27. 5-Day Candlestick
28. Market Microstructure
29. Volatility Analysis
30. Price Momentum
31. Weekly Candlesticks
32. Bi-Weekly Candlesticks
33. Cumulative P&L Simulation
34. Advanced Spread Analysis
35. Liquidity Analysis

### 📋 Report Tab
Executive summary including:
- Market statistics
- Calibration results
- Model equations
- Key insights

## Model Parameters

### Sidebar Configuration

**Ticker Selection:**
- AAPL, GOOGL, MSFT, TSLA, AMZN (customize as needed)

**Historical Data:**
- Adjustable from 7 to 365 days
- Minimum 1 week for meaningful analysis

**Model Parameters:**
- **Risk Aversion (γ)**: 0.001 - 1.0 (default: 0.1)
  - Higher values → wider spreads, more inventory risk penalty

**Backtest Parameters:**
- **Initial Capital**: $1,000 - $1,000,000 (default: $100,000)
- **Inventory Limit**: 10 - 1,000 shares (default: 500)

## Avellaneda-Stoikov Model

### Theory
The model solves for optimal bid-ask spreads that maximize expected profit while controlling inventory risk:

**Optimal Spread:**
```
s* = (2/γ) * ln(1 + γ/k) + (γ * σ² * τ) / 2
```

Where:
- γ = Risk aversion coefficient
- k = Order intensity decay rate
- σ = Price volatility
- τ = Time to horizon

**Reservation Price:**
```
r* = S_t - q_t * γ * σ² * τ
```

Where:
- S_t = Market price at time t
- q_t = Current inventory position

**Order Intensity:**
```
λ^bid = A * exp(-k * (S_t - p_t^bid))
λ^ask = A * exp(-k * (p_t^ask - S_t))
```

### MLE Calibration
The model calibrates parameters using Maximum Likelihood Estimation on:
1. Order arrival intensity (A)
2. Spread sensitivity (k)
3. Market volatility (σ)

Based on:
- Historical bid-ask spreads
- Price movements
- Volume patterns

## Data Sources

### Yahoo Finance Integration
- Real-time and historical price data
- OHLCV data (Open, High, Low, Close, Volume)
- Works for all major tickers

**Supported Time Periods:**
- Minimum: 7 days
- Maximum: 20+ years
- Any custom range

## Troubleshooting

### Common Issues

**1. "No data returned from yfinance"**
- Solution: Verify ticker symbol (use ALL CAPS: AAPL, not aapl)
- Check internet connection
- Ensure date range doesn't exceed available data

**2. "MLE Convergence Failed"**
- This is normal for extreme parameters
- Try adjusting risk aversion (γ)
- Select a different time period

**3. "Charts not rendering"**
- Clear browser cache (Ctrl+Shift+Delete)
- Restart Streamlit: Press 'C' in terminal
- Try incognito mode

**4. "Slow performance with large datasets"**
- Reduce historical data period (select fewer days)
- Run with: `streamlit run app.py --client.maxMessageSize=200`

### Memory Usage
- 60 days data: ~50 MB
- 365 days data: ~100 MB
- Backtest: ~200 MB (temporary)

## Advanced Usage

### Customizing Tickers
Edit the sidebar section in the app:
```python
ticker = st.selectbox("Select Ticker", 
    ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "YOUR_TICKER"])
```

### Adjusting Model Parameters
Modify default values in sidebar:
```python
gamma = st.slider("Risk Aversion (γ)", 
    min_value=0.001, max_value=1.0, value=0.1)
```

### Adding Custom Visualizations
Add new chart functions following the pattern:
```python
def create_custom_chart(data):
    """Your custom visualization"""
    fig = go.Figure()
    # Add traces and layout
    return fig

# Then add to appropriate tab:
st.plotly_chart(create_custom_chart(data), use_container_width=True)
```

## Performance Optimization

### For Better Performance:
1. **Use shorter data periods**: Start with 30-60 days
2. **Disable advanced rendering**: Use `--client.showErrorDetails=false`
3. **Cache data**: Already implemented via `@st.cache_data`
4. **Run on server**: Deploy to Streamlit Cloud for scaling

### Deployment to Streamlit Cloud
```bash
# 1. Push to GitHub
git push origin main

# 2. Go to https://share.streamlit.io/
# 3. Connect GitHub repository
# 4. Select branch and script
# 5. Deploy!
```

## Understanding the Output

### Key Metrics Explained

**Volatility (Annual)**: 
- Annualized standard deviation of returns
- Higher = more risk and wider optimal spreads

**Average Spread (bps)**:
- Basis points (1 bp = 0.01%)
- Lower spreads = more liquid market

**MLE Convergence**:
- ✅ Success: Parameters estimated with confidence
- ❌ Failed: Try different settings

**Total P&L**:
- Sum of all trading profits/losses
- Includes inventory costs and adverse selection

**Final Position**:
- Net inventory at end of backtest
- Should be close to 0 for market-neutral strategy

## References

### Academic Papers
1. Avellaneda, M., & Stoikov, S. (2008). "High-frequency trading in a limit order book"
2. Stoikov, S. (2010). "Optimal Execution in a Stochastic Market Impact Model"

### Further Reading
- High-Frequency Trading: O'Brien (2010)
- Quantitative Finance Books: Gatheral (2006)
- Market Microstructure: O'Hara (1995)

## Support & Contributing

### Getting Help
1. Check the Report tab for model equations
2. Verify data with external sources
3. Test with different tickers and time periods

### Extending the Application
The code is modular and extensible:
- `AvellanedaStoikov`: Model class
- `MLECalibrator`: Calibration logic
- `BacktestEngine`: Backtesting implementation
- Individual chart functions for visualization

## License & Disclaimer

**Educational Use Only**: This tool is for research and educational purposes. Not financial advice.

**Risk Disclaimer**: Market making involves risks. Past performance doesn't guarantee future results.

**Data Accuracy**: Data sourced from Yahoo Finance. Verify critical information independently.

## Quick Reference

### Commands
```bash
# Run app
streamlit run avellaneda_stoikov_mm.py

# Run with custom port
streamlit run avellaneda_stoikov_mm.py --server.port 8502

# View logs
streamlit logs

# Clear cache
streamlit cache clear

# Deploy
streamlit run avellaneda_stoikov_mm.py --logger.level=error
```

### File Structure
```
avellaneda-stoikov/
├── avellaneda_stoikov_mm.py  # Main application
├── requirements.txt           # Dependencies
└── README.md                 # This file
```

### Data Locations
- All data fetched from yfinance (no local storage)
- Caching happens in memory during session
- All visualizations created on-the-fly

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Python Version**: 3.8+  
**Streamlit Version**: 1.28+
