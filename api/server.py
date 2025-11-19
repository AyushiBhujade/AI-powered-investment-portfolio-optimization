#!/usr/bin/env python3
"""
API server to serve portfolio configuration and real-time price data to the frontend.
This allows the React frontend to dynamically load portfolio.json and real-time Kafka prices.
"""

import json
import os
import threading
import time
from datetime import datetime
from flask import Flask, jsonify
from flask_cors import CORS
from kafka import KafkaConsumer
import sys

# Add analytics module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from analytics.financial_metrics import calculate_portfolio_metrics

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Path to the portfolio configuration file
PORTFOLIO_CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'portfolio.json')

# Global variables to store real-time price data
current_prices = {}
previous_prices = {}
price_changes = {}
last_update_time = None
portfolio_metrics = {}
metrics_last_calculated = None

# Throttling for metrics calculation
last_metrics_update = 0
METRICS_UPDATE_INTERVAL = 5  # Update metrics at most every 5 seconds

def kafka_consumer_thread():
    """Background thread to consume real-time price data from Kafka"""
    global current_prices, previous_prices, price_changes, last_update_time
    
    try:
        print("🔌 Connecting to Kafka consumer...")
        consumer = KafkaConsumer(
            'market_prices',
            bootstrap_servers=['localhost:9092'],
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset='latest',
            enable_auto_commit=True
        )
        print("✅ Connected to Kafka topic 'market_prices'")
        
        for message in consumer:
            try:
                price_data = message.value
                ticker = price_data['ticker']
                new_price = price_data['price']
                
                # Store previous price before updating
                if ticker in current_prices:
                    previous_prices[ticker] = current_prices[ticker]
                    # Calculate price change
                    price_changes[ticker] = new_price - previous_prices[ticker]
                else:
                    previous_prices[ticker] = new_price
                    price_changes[ticker] = 0
                
                # Update current price
                current_prices[ticker] = new_price
                last_update_time = datetime.now()
                
                print(f"💹 Updated {ticker}: ${new_price:.2f} (Δ: {price_changes[ticker]:+.2f})")
                
                # Trigger metrics recalculation when prices change
                update_metrics_for_price_change()
                
            except Exception as e:
                print(f"❌ Error processing Kafka message: {e}")
                
    except Exception as e:
        print(f"❌ Kafka consumer error: {e}")
        print("⚠️  Using static price data fallback")

def update_metrics_for_price_change():
    """Update financial metrics with throttling to prevent excessive calculations"""
    global portfolio_metrics, metrics_last_calculated, last_metrics_update
    
    current_time = time.time()
    
    # Throttle metrics calculation to prevent excessive updates
    if current_time - last_metrics_update < METRICS_UPDATE_INTERVAL:
        return
    
    try:
        # Load portfolio tickers from config
        with open(PORTFOLIO_CONFIG_PATH, 'r') as f:
            portfolio_data = json.load(f)
        
        tickers = portfolio_data.get('tickers', [])
        
        if tickers:
            # Pass current prices and price changes to make optimization responsive
            portfolio_metrics = calculate_portfolio_metrics(tickers, current_prices, price_changes)
            metrics_last_calculated = datetime.now()
            last_metrics_update = current_time
            print(f"📊 Financial metrics updated with real-time price momentum (throttled to {METRICS_UPDATE_INTERVAL}s intervals)")
        
    except Exception as e:
        print(f"❌ Error updating metrics: {e}")

def calculate_metrics_periodically():
    """Calculate financial metrics periodically"""
    while True:
        update_metrics_for_price_change()
        time.sleep(300)  # Calculate every 5 minutes to reduce load

@app.route('/api/portfolio', methods=['GET'])
def get_portfolio():
    """
    Get current portfolio configuration with real-time price data
    Returns: JSON object with investment, tickers, weights, and real-time prices
    """
    try:
        with open(PORTFOLIO_CONFIG_PATH, 'r') as f:
            portfolio_data = json.load(f)
        
        # Add real-time price data if available
        portfolio_data['prices'] = current_prices.copy()
        portfolio_data['price_changes'] = price_changes.copy()
        portfolio_data['last_price_update'] = last_update_time.isoformat() if last_update_time else None
        
        # Add calculated financial metrics
        if portfolio_metrics:
            # Convert metrics to arrays for frontend compatibility
            tickers = portfolio_data.get('tickers', [])
            expected_returns = []
            volatilities = []
            betas = []
            
            for ticker in tickers:
                if ticker in portfolio_metrics:
                    expected_returns.append(portfolio_metrics[ticker]['expected_return'])
                    volatilities.append(portfolio_metrics[ticker]['volatility'])  # This is beta in your case
                    betas.append(portfolio_metrics[ticker]['beta'])
                else:
                    # Default values if not calculated
                    expected_returns.append(0.10)
                    volatilities.append(1.0)
                    betas.append(1.0)
            
            # Get portfolio-level metrics if available
            portfolio_level_metrics = portfolio_metrics.get('portfolio', {})
            current_sharpe = portfolio_level_metrics.get('sharpe_ratio', 0.0)
            portfolio_return = portfolio_level_metrics.get('expected_return', 0.10)
            portfolio_volatility = portfolio_level_metrics.get('volatility', 0.15)
            
            # Get optimization results
            optimized_metrics = portfolio_level_metrics.get('optimized', {})
            optimal_weights = optimized_metrics.get('weights', portfolio_data.get('weights', []))
            optimal_sharpe = optimized_metrics.get('sharpe_ratio', 1.42)
            optimal_return = optimized_metrics.get('expected_return', 0.16)
            
            # Calculate weight deltas (Target - Current)
            current_weights = portfolio_data.get('weights', [])
            weight_deltas = []
            if len(optimal_weights) == len(current_weights):
                weight_deltas = [(opt - curr) for opt, curr in zip(optimal_weights, current_weights)]
            else:
                weight_deltas = [0.0] * len(current_weights)
            
            portfolio_data['metrics'] = {
                'expectedReturns': expected_returns,
                'volatilities': volatilities,  # Beta values
                'betas': betas,
                'currentWeights': current_weights,
                'targetWeights': optimal_weights,
                'weightDeltas': weight_deltas,
                'currentSharpe': round(current_sharpe, 3),  # Actual calculated Sharpe Ratio
                'portfolioReturn': round(portfolio_return * 100, 2),  # Current portfolio return %
                'portfolioVolatility': round(portfolio_volatility * 100, 2),  # Portfolio volatility %
                'optimalSharpe': round(optimal_sharpe, 3),  # Optimized Sharpe Ratio
                'optimalReturn': round(optimal_return * 100, 2),  # Optimized portfolio return %
                'currentPrices': current_prices,  # Real-time prices from Kafka
                'priceChanges': price_changes,  # Price deltas from Kafka
                'lastUpdateTime': last_update_time.isoformat() if last_update_time else None,
                'last_calculated': metrics_last_calculated.isoformat() if metrics_last_calculated else None
            }
        
        return jsonify(portfolio_data)
    except FileNotFoundError:
        return jsonify({'error': 'Portfolio configuration file not found'}), 404
    except json.JSONDecodeError:
        return jsonify({'error': 'Invalid JSON in portfolio configuration'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'PortFlow API'})

if __name__ == '__main__':
    print("🚀 Starting PortFlow API server...")
    print(f"📁 Portfolio config path: {PORTFOLIO_CONFIG_PATH}")
    print("🌐 Frontend can access portfolio data at: http://localhost:8000/api/portfolio")
    
    # Start Kafka consumer in background thread
    kafka_thread = threading.Thread(target=kafka_consumer_thread, daemon=True)
    kafka_thread.start()
    print("🔄 Started Kafka consumer thread for real-time prices")
    
    # Calculate initial metrics
    print("📊 Calculating initial financial metrics...")
    update_metrics_for_price_change()
    
    app.run(host='0.0.0.0', port=8000, debug=True)