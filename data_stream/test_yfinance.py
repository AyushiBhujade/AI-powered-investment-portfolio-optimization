"""
Simple test to verify yfinance is working
"""

import yfinance as yf
from datetime import datetime

def test_single_stock():
    """Test fetching data for a single stock"""
    print("🧪 Testing Yahoo Finance data fetch...")
    
    try:
        # Test with Apple stock
        ticker = "AAPL"
        stock = yf.Ticker(ticker)
        
        print(f"📈 Fetching data for {ticker}...")
        
        # Get recent data
        hist = stock.history(period="1d", interval="1m")
        
        if not hist.empty:
            latest_price = hist['Close'].iloc[-1]
            latest_volume = hist['Volume'].iloc[-1]
            latest_timestamp = hist.index[-1]
            
            print(f"✅ Success!")
            print(f"   Price: ${latest_price:.2f}")
            print(f"   Volume: {latest_volume:,}")
            print(f"   Timestamp: {latest_timestamp}")
            
            return True
        else:
            print("❌ No data returned")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_single_stock()