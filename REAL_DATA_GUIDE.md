# Guide: Using Real-Time Market Data

## Overview

This guide explains how to use the Avellaneda-Stoikov Market Making Engine with real-time market data from Yahoo Finance.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Test yfinance (Recommended)
Before running the app, test if yfinance is working properly:
```bash
python test_yfinance.py
```

This will verify:
- ✅ Basic ticker info retrieval
- ✅ Data download with period
- ✅ Data download with start/end dates
- ✅ Multiple ticker downloads

### 3. Run the App
```bash
streamlit run app.py
```

### 4. Use Real-Time Data
- **Uncheck** "Use Sample Data (for testing)" in the sidebar
- Select a ticker (AAPL, GOOGL, MSFT, TSLA, AMZN, META, NFLX)
- Set time period (7-365 days)
- The app will fetch live data from Yahoo Finance

## How It Works

### Data Fetching Process

1. **Primary Method:** `yf.download()` with start/end dates
2. **Fallback 1:** `ticker.history()` with start/end dates
3. **Fallback 2:** `yf.download()` with period parameter
4. **Final Fallback:** Sample data generation

### Error Handling

The app includes comprehensive error handling:

- **Retry Logic:** 3 attempts with 2-second delays
- **Multiple Approaches:** Tries different yfinance methods
- **Data Validation:** Checks for empty data, missing columns, NaN values
- **User Feedback:** Clear error messages and troubleshooting tips

### Sample Data Mode

If live data fetch fails, the app automatically falls back to sample data:
- Realistic price movements using geometric Brownian motion
- Proper OHLCV data structure
- Based on real base prices for common tickers
- Perfect for learning and demonstration

## Troubleshooting

### Issue: "No data returned for ticker 'AAPL'"

**Possible Causes:**
1. Internet connection issue
2. Ticker symbol is delisted or invalid
3. yfinance API issue
4. Firewall or proxy blocking access

**Solutions:**
1. Check your internet connection
2. Verify ticker symbol is valid on Yahoo Finance
3. Update yfinance: `pip install --upgrade yfinance`
4. Run `python test_yfinance.py` to diagnose
5. Try using a VPN if you're in a restricted region

### Issue: "Expecting value: line 1 column 1 (char 0)"

**Possible Causes:**
1. yfinance API returning invalid JSON
2. Network timeout
3. Rate limiting

**Solutions:**
1. Update yfinance: `pip install --upgrade yfinance`
2. Try again later (may be temporary API issue)
3. Use sample data mode for now
4. Check if you're behind a firewall or proxy

### Issue: "No timezone found, symbol may be delisted"

**Possible Causes:**
1. Ticker symbol is delisted
2. Ticker symbol is invalid
3. Data not available for selected period

**Solutions:**
1. Use a different ticker symbol
2. Verify the symbol is still active on Yahoo Finance
3. Try a different time period
4. Use sample data mode for now

## Using the Test Script

The `test_yfinance.py` script helps diagnose data fetching issues:

```bash
python test_yfinance.py
```

**What It Tests:**
1. **Basic Ticker Info:** Retrieves company name and current price
2. **Period Download:** Downloads 1 month of data
3. **Date Range Download:** Downloads 30 days of data
4. **Multiple Tickers:** Tests AAPL, GOOGL, MSFT, TSLA, AMZN

**Interpreting Results:**
- ✅ **[OK]:** Test passed successfully
- ❌ **[FAIL]:** Test failed - check error message
- ⚠️ **[WARNING]:** Test passed with warnings

## Cache Management

The app uses Streamlit's caching to improve performance:

- **Cache Duration:** Data is cached for the session
- **Clear Cache:** Click "🔄 Clear Cache & Retry" button in sidebar
- **Force Refresh:** Clear cache and refresh the page

## Best Practices

### For Real-Time Data

1. **Use Valid Tickers:** Only use tickers that are actively traded
2. **Reasonable Time Periods:** 30-90 days is optimal
3. **Stable Internet:** Ensure stable internet connection
4. **Update Regularly:** Keep yfinance updated

### For Learning & Testing

1. **Use Sample Data:** Check "Use Sample Data" for testing
2. **Experiment Freely:** Sample data is safe for experimentation
3. **Understand Model:** Focus on learning the Avellaneda-Stoikov model
4. **Test Strategies:** Use sample data to test different parameters

## Supported Tickers

The app supports any ticker available on Yahoo Finance:

### US Stocks
- **AAPL:** Apple Inc.
- **GOOGL:** Alphabet Inc.
- **MSFT:** Microsoft Corporation
- **TSLA:** Tesla Inc.
- **AMZN:** Amazon.com Inc.
- **META:** Meta Platforms Inc.
- **NFLX:** Netflix Inc.

### Other Assets
- **SPY:** S&P 500 ETF
- **QQQ:** Nasdaq 100 ETF
- **BTC-USD:** Bitcoin
- **ETH-USD:** Ethereum

### Adding Custom Tickers

You can add any Yahoo Finance ticker:
1. Find ticker symbol on Yahoo Finance
2. Enter it in the ticker selection
3. The app will fetch data if available

## Performance Tips

### Faster Data Fetching
- Use fewer days (30 instead of 365)
- Close other applications
- Ensure stable internet connection

### Better Results
- Use actively traded tickers
- Use reasonable time periods (30-90 days)
- Adjust model parameters based on volatility

## Common Scenarios

### Scenario 1: First Time User
1. Install dependencies
2. Run `python test_yfinance.py` to verify setup
3. Run `streamlit run app.py`
4. Use sample data mode to explore features
5. Switch to live data when ready

### Scenario 2: Data Fetch Fails
1. Check error message
2. Run `python test_yfinance.py` to diagnose
3. Try updating yfinance
4. Use sample data mode as fallback
5. Check internet connection

### Scenario 3: Want to Test Strategies
1. Use sample data mode
2. Experiment with different parameters
3. Understand the model behavior
4. Switch to live data for real trading

## Support

### Getting Help
1. Check error messages carefully
2. Run `python test_yfinance.py` to diagnose
3. Review troubleshooting section
4. Check Yahoo Finance for ticker validity

### Reporting Issues
If you encounter issues:
1. Run `python test_yfinance.py` and share output
2. Share error messages from the app
3. Describe your environment (OS, Python version)
4. Include steps to reproduce the issue

## Conclusion

The Avellaneda-Stoikov Market Making Engine is designed to work seamlessly with both live and sample data. Use live data for real trading analysis, and sample data for learning and experimentation.

**Happy Trading!** 📊
