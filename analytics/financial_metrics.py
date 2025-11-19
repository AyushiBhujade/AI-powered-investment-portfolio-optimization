"""
Financial Metrics Calculator
Calculates CAPM expected returns, Beta, and volatility for portfolio stocks
"""

import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import yaml
import os
import json
from scipy.optimize import minimize
import os

def load_config():
    """Load configuration from settings.yaml"""
    try:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'settings.yaml')
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return {'risk_free_rate': 0.04, 'market_index': '^GSPC'}  # Default values

def get_historical_data(ticker, period='1y'):
    """Get historical price data for a stock"""
    try:
        stock = yf.Ticker(ticker)
        # Use auto_adjust=True to handle API changes
        hist = stock.history(period=period, auto_adjust=True)
        if hist.empty:
            print(f"⚠️  No historical data for {ticker}")
            return None
        return hist['Close']
    except Exception as e:
        print(f"❌ Error fetching data for {ticker}: {e}")
        return None

def get_price_data_for_tickers(tickers, period='1y'):
    """Get historical price data for multiple tickers"""
    try:
        # Create empty DataFrame
        price_data = pd.DataFrame()
        
        for ticker in tickers:
            hist = get_historical_data(ticker, period)
            if hist is not None:
                price_data[ticker] = hist
        
        # Also get market data (S&P 500)
        market_ticker = '^GSPC'  # S&P 500
        market_hist = get_historical_data(market_ticker, period)
        if market_hist is not None:
            price_data[market_ticker] = market_hist
        
        return price_data
    
    except Exception as e:
        print(f"❌ Error fetching price data: {e}")
        return pd.DataFrame()

def calculate_returns(prices):
    """Calculate daily returns from price data"""
    return prices.pct_change().dropna()

def calculate_beta(stock_returns, market_returns):
    """
    Calculate Beta using covariance method
    
    Beta = Covariance(Stock, Market) / Variance(Market)
    """
    try:
        # Remove any NaN values
        stock_clean = stock_returns.dropna()
        market_clean = market_returns.dropna()
        
        # Align the data
        aligned_data = pd.concat([stock_clean, market_clean], axis=1).dropna()
        
        if len(aligned_data) < 30:  # Need minimum data points
            return 1.0  # Default beta
        
        stock_aligned = aligned_data.iloc[:, 0]
        market_aligned = aligned_data.iloc[:, 1]
        
        # Calculate beta
        covariance = np.cov(stock_aligned, market_aligned)[0, 1]
        market_variance = np.var(market_aligned)
        
        if market_variance == 0:
            return 1.0
        
        beta = covariance / market_variance
        return beta
        
    except Exception as e:
        print(f"❌ Error calculating beta: {e}")
        return 1.0

def calculate_expected_return_capm(beta, risk_free_rate, market_risk_premium=0.08):
    """
    Calculate expected return using CAPM
    
    Expected Return = Risk-Free Rate + Beta × Market Risk Premium
    
    Args:
        beta: Stock's beta coefficient
        risk_free_rate: Risk-free rate from config
        market_risk_premium: Market risk premium (default: 8% historical average)
    """
    return risk_free_rate + (beta * market_risk_premium)

def adjust_expected_return_for_momentum(base_expected_return, price_change_percent, momentum_weight=0.3):
    """
    Adjust expected return based on recent price momentum
    
    Args:
        base_expected_return: CAPM-based expected return
        price_change_percent: Recent price change as percentage (e.g., 0.05 for 5% gain)
        momentum_weight: Weight given to momentum adjustment (0.3 = 30%)
    
    Returns:
        Adjusted expected return incorporating price momentum
    """
    try:
        # Convert price change to momentum signal
        # Positive price changes increase expected return, negative decrease it
        momentum_adjustment = price_change_percent * momentum_weight
        
        # Apply momentum adjustment to base expected return
        adjusted_return = base_expected_return + momentum_adjustment
        
        # Ensure reasonable bounds (don't let it go negative or too extreme)
        adjusted_return = max(0.01, min(0.50, adjusted_return))  # Between 1% and 50%
        
        return adjusted_return
        
    except Exception as e:
        print(f"❌ Error adjusting expected return for momentum: {e}")
        return base_expected_return

def calculate_volatility(returns):
    """
    Calculate annualized volatility (standard deviation)
    
    Args:
        returns: Daily returns series
    
    Returns:
        Annualized volatility
    """
    try:
        daily_vol = returns.std()
        # Annualize volatility (multiply by sqrt of trading days)
        annualized_vol = daily_vol * np.sqrt(252)
        return annualized_vol
    except Exception as e:
        print(f"❌ Error calculating volatility: {e}")
        return 0.20  # Default 20%

def calculate_correlation_matrix(returns_data, tickers):
    """
    Calculate correlation matrix for portfolio assets
    
    Args:
        returns_data: DataFrame with returns for all assets
        tickers: List of ticker symbols
    
    Returns:
        Correlation matrix
    """
    try:
        # Filter returns data for our tickers
        portfolio_returns = returns_data[tickers].dropna()
        correlation_matrix = portfolio_returns.corr()
        return correlation_matrix
    except Exception as e:
        print(f"❌ Error calculating correlation matrix: {e}")
        # Return identity matrix as fallback (no correlation)
        return pd.DataFrame(np.eye(len(tickers)), index=tickers, columns=tickers)

def calculate_portfolio_return(weights, expected_returns):
    """
    Calculate portfolio expected return
    
    Args:
        weights: List of portfolio weights
        expected_returns: List of individual asset expected returns
    
    Returns:
        Portfolio expected return
    """
    try:
        portfolio_return = sum(w * r for w, r in zip(weights, expected_returns))
        return portfolio_return
    except Exception as e:
        print(f"❌ Error calculating portfolio return: {e}")
        return 0.10  # Default 10%

def calculate_portfolio_volatility(weights, volatilities, correlation_matrix):
    """
    Calculate portfolio volatility using modern portfolio theory
    
    Args:
        weights: List of portfolio weights
        volatilities: List of individual asset volatilities
        correlation_matrix: Correlation matrix of assets
    
    Returns:
        Portfolio volatility
    """
    try:
        n = len(weights)
        portfolio_variance = 0
        
        # Calculate portfolio variance
        for i in range(n):
            for j in range(n):
                correlation = correlation_matrix.iloc[i, j] if i != j else 1.0
                portfolio_variance += (weights[i] * weights[j] * 
                                     volatilities[i] * volatilities[j] * correlation)
        
        portfolio_volatility = np.sqrt(portfolio_variance)
        return portfolio_volatility
    except Exception as e:
        print(f"❌ Error calculating portfolio volatility: {e}")
        return 0.15  # Default 15%

def calculate_sharpe_ratio(portfolio_return, risk_free_rate, portfolio_volatility):
    """
    Calculate Sharpe Ratio for portfolio
    
    Args:
        portfolio_return: Portfolio expected return
        risk_free_rate: Risk-free rate
        portfolio_volatility: Portfolio volatility
    
    Returns:
        Sharpe Ratio
    """
    try:
        if portfolio_volatility == 0:
            return 0
        
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility
        return sharpe_ratio
    except Exception as e:
        print(f"❌ Error calculating Sharpe ratio: {e}")
        return 0

def negative_sharpe_ratio(weights, expected_returns, cov_matrix, risk_free_rate):
    """
    Objective function for optimization - negative Sharpe ratio
    (We minimize this to maximize Sharpe ratio)
    
    Args:
        weights: Portfolio weights
        expected_returns: Array of expected returns
        cov_matrix: Covariance matrix
        risk_free_rate: Risk-free rate
    
    Returns:
        Negative Sharpe ratio
    """
    try:
        portfolio_return = np.dot(weights, expected_returns)
        portfolio_variance = np.dot(weights.T, np.dot(cov_matrix, weights))
        portfolio_volatility = np.sqrt(portfolio_variance)
        
        if portfolio_volatility == 0:
            return -0  # Return 0 if no volatility
            
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility
        return -sharpe_ratio  # Negative because we minimize
    except Exception as e:
        print(f"❌ Error in objective function: {e}")
        return -0

def optimize_portfolio_weights(expected_returns, returns_data, risk_free_rate):
    """
    Find optimal portfolio weights using Mean-Variance Optimization
    Maximizes Sharpe Ratio subject to constraints
    
    Args:
        expected_returns: Array of expected returns for each asset
        returns_data: Historical returns data for covariance calculation
        risk_free_rate: Risk-free rate
    
    Returns:
        Dictionary with optimal weights, return, volatility, and Sharpe ratio
    """
    try:
        # Calculate covariance matrix from historical returns
        cov_matrix = returns_data.cov().values
        n_assets = len(expected_returns)
        
        # Constraints: weights sum to 1
        constraints = ({'type': 'eq', 'fun': lambda weights: np.sum(weights) - 1})
        
        # Bounds: each weight between 0 and 1 (no short selling)
        bounds = tuple((0, 1) for _ in range(n_assets))
        
        # Initial guess: equal weights
        initial_weights = np.array([1.0/n_assets] * n_assets)
        
        # Optimize
        result = minimize(
            negative_sharpe_ratio,
            initial_weights,
            args=(expected_returns, cov_matrix, risk_free_rate),
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        if result.success:
            optimal_weights = result.x
            optimal_return = np.dot(optimal_weights, expected_returns)
            optimal_variance = np.dot(optimal_weights.T, np.dot(cov_matrix, optimal_weights))
            optimal_volatility = np.sqrt(optimal_variance)
            optimal_sharpe = -result.fun  # Convert back to positive
            
            return {
                'weights': optimal_weights.tolist(),
                'expected_return': optimal_return,
                'volatility': optimal_volatility,
                'sharpe_ratio': optimal_sharpe,
                'success': True
            }
        else:
            print(f"❌ Optimization failed: {result.message}")
            return {
                'weights': initial_weights.tolist(),
                'expected_return': 0.10,
                'volatility': 0.15,
                'sharpe_ratio': 0.40,
                'success': False
            }
            
    except Exception as e:
        print(f"❌ Error in portfolio optimization: {e}")
        n_assets = len(expected_returns)
        return {
            'weights': [1.0/n_assets] * n_assets,
            'expected_return': 0.10,
            'volatility': 0.15,
            'sharpe_ratio': 0.40,
            'success': False
        }

def calculate_portfolio_metrics(tickers, current_prices=None, price_changes=None):
    """
    Calculate comprehensive financial metrics for portfolio stocks
    
    Args:
        tickers: List of stock ticker symbols
        current_prices: Dict of current real-time prices (optional)
        price_changes: Dict of price changes from Kafka (optional)
    
    Returns:
        Dictionary with metrics for each stock
    """
    config = load_config()
    risk_free_rate = config.get('risk_free_rate', 0.04)
    
    print(f"🔧 Calculating financial metrics for {len(tickers)} stocks...")
    print(f"📊 Using risk-free rate: {risk_free_rate*100:.1f}%")
    
    # Fetch historical data
    price_data = get_price_data_for_tickers(tickers)
    
    if price_data.empty:
        print("❌ No historical data available, using default values")
        return create_default_metrics(tickers)
    
    # Calculate returns
    returns_data = calculate_returns(price_data)
    
    # Market returns (from config)
    market_ticker = config.get('market_index', '^GSPC')
    market_returns = returns_data[market_ticker] if market_ticker in returns_data.columns else None
    
    metrics = {}
    
    for ticker in tickers:
        if ticker not in returns_data.columns:
            print(f"⚠️  {ticker}: No data available, using defaults")
            metrics[ticker] = {
                'beta': 1.0,
                'expected_return': 0.10,  # 10% default
                'volatility': 0.20,      # 20% default
                'data_quality': 'Poor'
            }
            continue
        
        stock_returns = returns_data[ticker]
        
        # Calculate Beta
        if market_returns is not None:
            beta = calculate_beta(stock_returns, market_returns)
        else:
            beta = 1.0  # Default if no market data
        
        # Calculate Expected Return using CAPM
        base_expected_return = calculate_expected_return_capm(beta, risk_free_rate)
        
        # Adjust expected return based on real-time price momentum
        expected_return = base_expected_return
        if price_changes and ticker in price_changes and current_prices and ticker in current_prices:
            current_price = current_prices[ticker]
            price_change = price_changes[ticker]
            
            # Calculate percentage change
            if current_price > 0:
                price_change_percent = price_change / current_price
                # Apply momentum adjustment
                expected_return = adjust_expected_return_for_momentum(
                    base_expected_return, price_change_percent
                )
        
        # Calculate Volatility
        volatility = calculate_volatility(stock_returns)
        
        metrics[ticker] = {
            'beta': beta,
            'expected_return': expected_return,
            'volatility': beta,  # Display beta in volatility column as requested
            'actual_volatility': volatility,  # Store actual volatility for calculations
            'data_quality': 'Good' if len(stock_returns) > 200 else 'Fair',
            # Store both base and adjusted returns for debugging
            'base_expected_return': base_expected_return,
            'momentum_adjustment': expected_return - base_expected_return if expected_return != base_expected_return else 0
        }
        
        print(f"✅ {ticker}: Beta={beta:.2f}, E(R)={expected_return*100:.1f}%, Vol={volatility*100:.1f}%")
    
    # Calculate portfolio-level metrics
    portfolio_metrics = calculate_portfolio_level_metrics(metrics, tickers, returns_data, risk_free_rate)
    metrics['portfolio'] = portfolio_metrics
    
    return metrics

def calculate_portfolio_level_metrics(individual_metrics, tickers, returns_data, risk_free_rate):
    """
    Calculate portfolio-level metrics including Sharpe Ratio
    
    Args:
        individual_metrics: Dictionary of individual stock metrics
        tickers: List of ticker symbols
        returns_data: Historical returns data
        risk_free_rate: Risk-free rate
    
    Returns:
        Dictionary with portfolio-level metrics
    """
    try:
        # Load portfolio weights
        import json
        portfolio_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'portfolio.json')
        with open(portfolio_path, 'r') as f:
            portfolio_data = json.load(f)
        
        weights = portfolio_data.get('weights', [])
        
        # Ensure weights match tickers
        if len(weights) != len(tickers):
            print("⚠️  Weights and tickers length mismatch, using equal weights")
            weights = [1.0/len(tickers)] * len(tickers)
        
        # Extract individual metrics
        expected_returns = [individual_metrics[ticker]['expected_return'] for ticker in tickers]
        volatilities = [individual_metrics[ticker].get('actual_volatility', 
                       individual_metrics[ticker]['volatility']) for ticker in tickers]
        
        # Calculate correlation matrix
        correlation_matrix = calculate_correlation_matrix(returns_data, tickers)
        
        # Calculate current portfolio metrics
        portfolio_return = calculate_portfolio_return(weights, expected_returns)
        portfolio_volatility = calculate_portfolio_volatility(weights, volatilities, correlation_matrix)
        sharpe_ratio = calculate_sharpe_ratio(portfolio_return, risk_free_rate, portfolio_volatility)
        
        # Calculate optimized portfolio using Mean-Variance Optimization
        expected_returns_array = np.array(expected_returns)
        optimization_result = optimize_portfolio_weights(expected_returns_array, returns_data[tickers], risk_free_rate)
        
        print(f"📊 Current Portfolio Metrics:")
        print(f"   Expected Return: {portfolio_return*100:.2f}%")
        print(f"   Volatility: {portfolio_volatility*100:.2f}%") 
        print(f"   Sharpe Ratio: {sharpe_ratio:.3f}")
        
        print(f"🎯 Optimized Portfolio Metrics:")
        print(f"   Expected Return: {optimization_result['expected_return']*100:.2f}%")
        print(f"   Volatility: {optimization_result['volatility']*100:.2f}%")
        print(f"   Sharpe Ratio: {optimization_result['sharpe_ratio']:.3f}")
        print(f"   Optimal Weights: {[f'{w:.3f}' for w in optimization_result['weights']]}")
        
        return {
            'expected_return': portfolio_return,
            'volatility': portfolio_volatility,
            'sharpe_ratio': sharpe_ratio,
            'risk_free_rate': risk_free_rate,
            'correlation_matrix': correlation_matrix.to_dict(),
            'optimized': {
                'weights': optimization_result['weights'],
                'expected_return': optimization_result['expected_return'],
                'volatility': optimization_result['volatility'],
                'sharpe_ratio': optimization_result['sharpe_ratio'],
                'success': optimization_result['success']
            }
        }
        
    except Exception as e:
        print(f"❌ Error calculating portfolio metrics: {e}")
        return {
            'expected_return': 0.10,
            'volatility': 0.15,
            'sharpe_ratio': 0.40,
            'risk_free_rate': risk_free_rate
        }

def create_default_metrics(tickers):
    """Create default metrics when data is unavailable"""
    default_values = {
        'AAPL': {'beta': 1.2, 'expected_return': 0.12, 'volatility': 0.25},
        'MSFT': {'beta': 1.0, 'expected_return': 0.10, 'volatility': 0.22},
        'NVDA': {'beta': 1.5, 'expected_return': 0.16, 'volatility': 0.35},
        'AMZN': {'beta': 1.3, 'expected_return': 0.14, 'volatility': 0.28},
        'GOOGL': {'beta': 1.1, 'expected_return': 0.11, 'volatility': 0.24},
        'JPM': {'beta': 1.1, 'expected_return': 0.11, 'volatility': 0.20}
    }
    
    metrics = {}
    for ticker in tickers:
        if ticker in default_values:
            metrics[ticker] = default_values[ticker]
            metrics[ticker]['data_quality'] = 'Default'
        else:
            metrics[ticker] = {
                'beta': 1.0,
                'expected_return': 0.10,
                'volatility': 0.20,
                'data_quality': 'Default'
            }
    
    return metrics

if __name__ == "__main__":
    # Test the calculations
    config = load_config()
    tickers = config.get('tickers', ['AAPL', 'MSFT', 'NVDA'])
    
    metrics = calculate_portfolio_metrics(tickers)
    
    print("\n📊 Financial Metrics Summary:")
    print("=" * 60)
    for ticker, data in metrics.items():
        print(f"{ticker:>6}: Beta={data['beta']:>5.2f} | E(R)={data['expected_return']*100:>5.1f}% | Vol={data['volatility']*100:>5.1f}% | Quality={data['data_quality']}")