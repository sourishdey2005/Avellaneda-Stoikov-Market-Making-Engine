#!/usr/bin/env python
"""
Test script to verify yfinance is working properly
Run this to diagnose data fetching issues
"""

import yfinance as yf
from datetime import datetime, timedelta
import sys
from pathlib import Path

try:
    import yfinance.cache as _yf_cache

    _cache_dir = Path(__file__).resolve().parent / ".yfinance_cache"
    _cache_dir.mkdir(parents=True, exist_ok=True)
    _yf_cache.set_cache_location(str(_cache_dir))
except Exception as e:
    print(f"[WARNING] Unable to configure yfinance cache location: {e}")

def test_yfinance():
    """Test yfinance data fetching"""
    print("=" * 60)
    print("Testing yfinance data fetching...")
    print("=" * 60)
    
    # Test 1: Basic ticker info
    print("\n1. Testing basic ticker info...")
    try:
        ticker = yf.Ticker("AAPL")
        info = ticker.info
        if info:
            print(f"   [OK] Ticker info retrieved successfully")
            print(f"   Company: {info.get('longName', 'N/A')}")
            print(f"   Current Price: ${info.get('currentPrice', 'N/A')}")
        else:
            print(f"   [WARNING] Ticker info is empty")
    except Exception as e:
        print(f"   [FAIL] Failed to get ticker info: {e}")
    
    # Test 2: Download data with period
    print("\n2. Testing data download with period...")
    try:
        data = yf.download("AAPL", period="1mo", progress=False)
        if data is not None and not data.empty:
            print(f"   [OK] Downloaded {len(data)} data points")
            print(f"   Date range: {data.index[0]} to {data.index[-1]}")
            print(f"   Latest close: ${data['Close'].iloc[-1]:.2f}")
        else:
            print(f"   [FAIL] No data returned")
    except Exception as e:
        print(f"   [FAIL] Failed to download data: {e}")
    
    # Test 3: Download data with start/end dates
    print("\n3. Testing data download with start/end dates...")
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        data = yf.download("AAPL", start=start_date, end=end_date, progress=False)
        if data is not None and not data.empty:
            print(f"   [OK] Downloaded {len(data)} data points")
            print(f"   Date range: {data.index[0]} to {data.index[-1]}")
        else:
            print(f"   [FAIL] No data returned")
    except Exception as e:
        print(f"   [FAIL] Failed to download data: {e}")
    
    # Test 4: Test multiple tickers
    print("\n4. Testing multiple tickers...")
    tickers = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]
    for ticker_symbol in tickers:
        try:
            data = yf.download(ticker_symbol, period="5d", progress=False)
            if data is not None and not data.empty:
                print(f"   [OK] {ticker_symbol}: {len(data)} data points")
            else:
                print(f"   [FAIL] {ticker_symbol}: No data returned")
        except Exception as e:
            print(f"   [FAIL] {ticker_symbol}: Failed - {e}")
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)
    
    print("\nTroubleshooting tips:")
    print("1. If all tests fail, check your internet connection")
    print("2. If some tickers fail, they may be delisted or invalid")
    print("3. Try updating yfinance: pip install --upgrade yfinance")
    print("4. Check if you're behind a firewall or proxy")
    print("5. Try using a VPN if you're in a restricted region")

if __name__ == "__main__":
    test_yfinance()
