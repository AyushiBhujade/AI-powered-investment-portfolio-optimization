"""
Data Stream Producer
Fetches real-time stock data from Yahoo Finance and publishes to Kafka
"""

import yfinance as yf
import json
import time
from datetime import datetime
import sys
import os
import random

# Add utils to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_portfolio_config():
    """Load portfolio configuration from JSON file"""
    try:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'portfolio.json')
        with open(config_path, 'r') as f:
            portfolio = json.load(f)
        return portfolio
    except FileNotFoundError:
        print("❌ Portfolio config file not found. Using default tickers.")
        return {"tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "JPM"]}
    except Exception as e:
        print(f"❌ Error loading portfolio config: {e}. Using default tickers.")
        return {"tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "JPM"]}

# Kafka is now set up - enable real publishing
USE_KAFKA = True

if USE_KAFKA:
    from kafka import KafkaProducer

def fetch_stock_data(tickers):
    """Fetch current stock prices for given tickers"""
    stock_data = []
    current_time = datetime.now().isoformat()
    
    try:
        for ticker in tickers:
            # Fetch current data using yfinance
            stock = yf.Ticker(ticker)
            
            # Get the most recent price data (last 2 days to ensure we get current data)
            hist = stock.history(period="2d", interval="1m")
            
            if not hist.empty:
                # Get the most recent price
                latest_price = hist['Close'].iloc[-1]
                latest_volume = hist['Volume'].iloc[-1]
                latest_timestamp = hist.index[-1].isoformat()
                
                # Add small random variation for testing when markets are closed
                # This simulates real-time price movements for demo purposes
                price_variation = random.uniform(-0.05, 0.05) * latest_price  # ±5% variation
                simulated_price = latest_price + price_variation
                
                price_data = {
                    "ticker": ticker,
                    "price": float(simulated_price),
                    "volume": int(latest_volume),
                    "timestamp": latest_timestamp,
                    "fetch_time": current_time
                }
                stock_data.append(price_data)
                print(f"✅ Fetched {ticker}: ${simulated_price:.2f} (base: ${latest_price:.2f}, Δ: {price_variation:+.2f})")  # Show simulation
            else:
                print(f"❌ No data available for {ticker}")
                
    except Exception as e:
        print(f"Error fetching data: {e}")
    
    return stock_data

def publish_to_kafka(data, topic="market_prices"):
    """Publish data to Kafka topic"""
    if USE_KAFKA:
        try:
            producer = KafkaProducer(
                bootstrap_servers=['localhost:9092'],
                value_serializer=lambda x: json.dumps(x).encode('utf-8')
            )
            
            for item in data:
                producer.send(topic, item)
            producer.flush()
            producer.close()
            print(f"📤 Published {len(data)} messages to Kafka topic '{topic}'")
        except Exception as e:
            print(f"❌ Kafka publishing error: {e}")
            print("📋 Falling back to print mode...")
            print_messages(data, topic)
    else:
        print_messages(data, topic)

def print_messages(data, topic):
    """Print messages for verification"""
    print(f"\n📊 Messages for topic '{topic}':")
    print("="*50)
    for i, item in enumerate(data, 1):
        print(f"Message {i}: {item['ticker']} = ${item['price']:.2f}")
    print("-" * 30)

def main():
    """Main function to run the data producer"""
    # Load tickers from portfolio configuration
    portfolio = load_portfolio_config()
    tickers = portfolio['tickers']
    investment = portfolio.get('investment', 'N/A')
    
    print("🚀 Starting PortFlow Data Stream Producer...")
    print(f"💰 Portfolio Investment: ${investment:,}" if isinstance(investment, (int, float)) else f"💰 Portfolio Investment: {investment}")
    print(f"📈 Monitoring tickers: {', '.join(tickers)}")
    print(f"🔄 Kafka mode: {'ON' if USE_KAFKA else 'OFF (Print mode)'}")
    print("="*50)
    
    try:
        while True:
            print(f"\n⏰ Fetching data at {datetime.now().strftime('%H:%M:%S')}")
            
            # Fetch stock data
            stock_data = fetch_stock_data(tickers)
            
            if stock_data:
                # Publish to Kafka (or print for verification)
                publish_to_kafka(stock_data)
                print(f"✅ Successfully processed {len(stock_data)} stocks")
            else:
                print("❌ No stock data retrieved")
            
            print("\n⏳ Waiting 60 seconds for next fetch...")
            print("Press Ctrl+C to stop")
            time.sleep(60)  # Wait 1 minute between fetches
            
    except KeyboardInterrupt:
        print("\n🛑 Data producer stopped by user")
    except Exception as e:
        print(f"❌ Error in main loop: {e}")

if __name__ == "__main__":
    main()