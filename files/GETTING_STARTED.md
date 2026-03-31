# Quick Start Guide - Avellaneda-Stoikov Market Making Engine

## 🚀 Installation (5 minutes)

### Step 1: Download Python
- **Windows**: https://www.python.org/downloads/ (Choose Python 3.10+)
- **macOS**: `brew install python@3.11`
- **Linux**: `sudo apt-get install python3.10`

### Step 2: Download Files
Extract all downloaded files to a folder:
```
avellaneda-stoikov/
├── avellaneda_stoikov_mm.py
├── requirements.txt
├── run.sh (or run.bat for Windows)
├── README.md
└── FEATURES.md
```

### Step 3: Run the Application

**Windows:**
```bash
double-click run.bat
```

**macOS/Linux:**
```bash
chmod +x run.sh
./run.sh
```

**Manual (all platforms):**
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run avellaneda_stoikov_mm.py
```

**App opens at:** `http://localhost:8501`

---

## 📊 First Use Guide

### 1. **Select a Stock**
In the left sidebar, choose from: AAPL, GOOGL, MSFT, TSLA, AMZN

### 2. **Set Time Period**
- Minimum: 7 days
- Recommended: 30-60 days
- Maximum: 365+ days

### 3. **View Market Data**
Click "Market Data" tab to see:
- Current price and change
- Volatility
- Volume analysis
- 10+ candlestick charts

### 4. **Check Model Calibration**
Click "Model Calibration" tab to see:
- Estimated parameters (A, k, σ)
- Order intensity model
- Optimal spreads
- Reservation prices

### 5. **Run Backtest**
- Adjust initial capital (default: $100,000)
- Set inventory limit (default: 500 shares)
- Click "Run Backtest" button
- View results and charts

### 6. **Analyze Results**
- Check P&L, trades, and inventory
- Review 35+ visualizations
- Study the Executive Report

---

## ⚙️ Parameter Guide

### Risk Aversion (γ)
- **Range**: 0.001 to 1.0
- **Default**: 0.1
- **Effect**:
  - Higher = Wider spreads, less inventory risk
  - Lower = Narrower spreads, more inventory risk

### Initial Capital
- **Range**: $1,000 to $1,000,000
- **Default**: $100,000
- **Effect**: Starting cash for trading

### Inventory Limit
- **Range**: 10 to 1,000 shares
- **Default**: 500
- **Effect**: Maximum position size allowed

---

## 📈 What Each Tab Shows

### 📈 Market Data (Tab 1)
- Price with Bollinger Bands
- Volume analysis
- Returns distribution
- Volatility metrics
- 10+ candlestick charts

### 🔧 Model Calibration (Tab 2)
- MLE calibration results
- Order intensity model
- Optimal spreads
- Reservation prices
- Spread efficiency

### 💰 Backtest Results (Tab 3)
- P&L and portfolio value
- Trade statistics
- Inventory tracking
- P&L distribution
- Performance metrics

### 📊 Advanced Analytics (Tab 4)
- Multiple timeframe analysis
- Weekly/bi-weekly charts
- Liquidity analysis
- Momentum charts
- Microstructure analysis

### 📋 Report (Tab 5)
- Executive summary
- Model equations
- Calibration results
- Key insights

---

## 🎯 Interpretation Guide

### Key Metrics

**Volatility (Annual)**
- What: Annualized standard deviation of returns
- High (>50%): Risky market, wider spreads needed
- Low (<15%): Stable market, tighter spreads possible

**Average Spread (bps)**
- What: Average bid-ask spread in basis points
- 1 bps = 0.01%
- Lower = More liquid
- Higher = Less liquid

**Order Intensity (A)**
- What: Base number of orders arriving
- Higher = More orders (liquid)
- Lower = Fewer orders (illiquid)

**Decay Parameter (k)**
- What: How fast demand decreases with spread
- Higher = Very price sensitive
- Lower = Inelastic demand

**Total P&L**
- What: Total profit/loss from strategy
- Positive = Strategy made money
- Negative = Strategy lost money

**Final Position**
- What: Net inventory at end
- Should be close to 0 (market neutral)
- Large position = residual risk

---

## 💡 Example Scenarios

### Scenario 1: Analyze AAPL with 30 Days
1. Select "AAPL"
2. Set days to 30
3. Click "Market Data" tab
4. Review price action and volatility
5. Click "Model Calibration"
6. See estimated spreads

**Expected Results:**
- Volatility: ~20-30%
- Avg Spread: 1-3 bps
- Parameter A: 1-10
- Parameter k: 0.5-2

### Scenario 2: Run Full Backtest
1. Set initial capital to $100,000
2. Set inventory limit to 500
3. Click "Run Backtest"
4. Wait for results
5. Review P&L and statistics
6. Check "Advanced Analytics"

**Expected Results:**
- 100-500 trades
- 40-60% win rate
- Sharpe ratio: 0.5-2.0
- Max drawdown: 5-15%

### Scenario 3: Compare Risk Levels
1. Run first backtest with γ=0.05 (aggressive)
2. Note P&L and max drawdown
3. Increase γ to 0.2 (conservative)
4. Run backtest again
5. Compare results

**Expected Behavior:**
- Higher γ → Wider spreads, safer, lower P&L
- Lower γ → Narrower spreads, riskier, higher P&L

---

## 🔍 Chart Interpretation

### Price with Bollinger Bands
- **Blue line**: 20-day moving average (trend)
- **Orange dashed**: Bollinger band boundaries
- **Candlesticks**: Individual days (green up, red down)
- **Signal**: Extremes suggest mean reversion

### Returns Distribution
- **Bars**: Frequency of each return size
- **Red curve**: Normal distribution overlay
- **Signal**: Fat tails mean more extreme moves than expected

### Rolling Volatility
- **Rising line**: Market uncertainty increasing
- **Falling line**: Market stabilizing
- **Signal**: High vol requires wider spreads

### Bid-Ask Dynamics
- **Green area**: Bid side (lower prices)
- **Red line**: Ask side (higher prices)
- **Width**: Spread size
- **Signal**: Wider spread = less liquid

### Inventory vs P&L
- **Blue line**: Holding position size
- **Green line**: Cumulative profit/loss
- **Signal**: Inventory should stay small, P&L should rise

---

## ⚠️ Common Issues & Fixes

### Issue: "No data returned from yfinance"
**Fix:**
- Check ticker spelling (use CAPS: AAPL not aapl)
- Verify internet connection
- Try a different ticker

### Issue: "App runs slowly"
**Fix:**
- Use fewer days (try 30 instead of 365)
- Close other applications
- Restart the app (press 'C' in terminal)

### Issue: "Charts not showing"
**Fix:**
- Refresh browser (F5)
- Clear cache (Ctrl+Shift+Delete)
- Try incognito mode

### Issue: "MLE Convergence Failed"
**Fix:**
- Normal for extreme parameters
- Try different γ value
- Select different time period

---

## 📚 Learning Resources

### Inside the App:
1. **Report Tab**: Shows all model equations
2. **FEATURES.md**: Detailed explanation of all 35 charts
3. **README.md**: Technical documentation

### Academic Reference:
- **Paper**: Avellaneda & Stoikov (2008)
  "High-Frequency Trading in a Limit Order Book"
- **Topic**: Optimal spread selection
- **Math Level**: Advanced (PhD-level)

### Key Concepts:
1. **Market Making**: Profiting from spread
2. **Inventory Risk**: Cost of holding positions
3. **Adverse Selection**: Cost of bad fills
4. **Volatility Smile**: Non-linear option pricing
5. **Microstructure**: How markets really work

---

## 🎓 Understanding the Model

### Simple Explanation:
The Avellaneda-Stoikov model answers: *"What should I bid and ask?"*

**Answer depends on:**
1. **Current price** (S_t)
   - Quote around market price
   
2. **My inventory** (q_t)
   - Long? Quote wider on offer side
   - Short? Quote wider on bid side
   
3. **Market volatility** (σ)
   - High vol? Quote wider (more risk)
   - Low vol? Quote tighter (less risk)
   
4. **Time remaining** (τ = T - t)
   - Run out of time? Adjust hard
   - Plenty of time? Gradual adjustment
   
5. **Risk aversion** (γ)
   - Risk averse? Quote wide (safer)
   - Risk seeking? Quote tight (more trades)

### The Equation:
```
Optimal Spread = Base Spread + Inventory Cost + Time Cost
               = (2/γ)×ln(1+γ/k) + (γ×σ²×τ)/2
```

### What It Does:
- ✅ Maximizes expected profit
- ✅ Minimizes inventory risk
- ✅ Adapts to market conditions
- ✅ Accounts for adverse selection

---

## 🚀 Next Steps

1. **Run Example**: AAPL for 30 days, default parameters
2. **Explore Charts**: Click through all 35+ visualizations
3. **Understand Results**: Read the Report tab
4. **Adjust Parameters**: Change γ, see impact
5. **Compare Strategies**: Run multiple backtests
6. **Deep Dive**: Read FEATURES.md for technical details
7. **Experiment**: Try different tickers and time periods

---

## 📊 Data Sources

**Real Data From:**
- Yahoo Finance (yfinance library)
- Daily OHLCV data
- All major stocks supported

**What's Included:**
- Open, High, Low, Close prices
- Trading volume
- Historical data going back 20+ years

---

## 💬 Support Tips

### If Something Doesn't Work:
1. Check internet connection
2. Restart the application
3. Use shorter time period (30 days)
4. Try different ticker
5. Read README.md for troubleshooting

### If You Want to Learn More:
1. Read FEATURES.md (comprehensive guide)
2. Study Report tab equations
3. Read academic paper (Avellaneda & Stoikov 2008)
4. Experiment with parameters
5. Backtest different scenarios

---

## 🎯 Success Checklist

- [ ] App installed and running
- [ ] Can fetch data from yfinance
- [ ] Model calibrates successfully
- [ ] View all 5 tabs without errors
- [ ] Can adjust parameters
- [ ] Run backtest completes
- [ ] Charts display correctly
- [ ] Understand key metrics
- [ ] Read Report tab
- [ ] Experiment with different tickers

---

## 📞 Troubleshooting Checklist

- [ ] Python 3.8+ installed
- [ ] All files in same folder
- [ ] requirements.txt available
- [ ] Internet connection working
- [ ] Firewall not blocking localhost:8501
- [ ] No other app using port 8501
- [ ] Ticker symbol correct (uppercase)
- [ ] Date range valid and reasonable

---

**Ready to get started? Run the app and select a ticker!** 🚀

For detailed technical documentation, see README.md  
For visualization guide, see FEATURES.md  
For model theory, check the Report tab in the app
