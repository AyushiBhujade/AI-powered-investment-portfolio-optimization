"""
Financial utility functions for portfolio analysis
"""

import numpy as np
import pandas as pd

def calculate_returns(prices):
    """Calculate daily returns from price data"""
    if isinstance(prices, pd.Series):
        return prices.pct_change().dropna()
    elif isinstance(prices, pd.DataFrame):
        return prices.pct_change().dropna()
    else:
        # Convert to pandas if numpy array
        prices_series = pd.Series(prices)
        return prices_series.pct_change().dropna()

def calculate_sharpe_ratio(returns, risk_free_rate=0.04):
    """
    Calculate Sharpe ratio
    
    Args:
        returns: Series or array of returns
        risk_free_rate: Annual risk-free rate (default 4%)
    
    Returns:
        Sharpe ratio
    """
    if len(returns) == 0:
        return 0
    
    # Convert to annual terms
    excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
    
    if excess_returns.std() == 0:
        return 0
    
    sharpe = excess_returns.mean() / excess_returns.std() * np.sqrt(252)
    return sharpe

def calculate_volatility(returns, annualized=True):
    """Calculate volatility (standard deviation of returns)"""
    vol = returns.std()
    if annualized:
        vol *= np.sqrt(252)  # Annualize assuming 252 trading days
    return vol

def calculate_capm_beta(asset_returns, market_returns):
    """Calculate CAPM beta"""
    covariance = np.cov(asset_returns, market_returns)[0][1]
    market_variance = np.var(market_returns)
    
    if market_variance == 0:
        return 0
    
    beta = covariance / market_variance
    return beta

def calculate_capm_alpha(asset_returns, market_returns, risk_free_rate=0.04, beta=None):
    """Calculate CAPM alpha"""
    if beta is None:
        beta = calculate_capm_beta(asset_returns, market_returns)
    
    asset_mean = asset_returns.mean() * 252  # Annualized
    market_mean = market_returns.mean() * 252  # Annualized
    
    expected_return = risk_free_rate + beta * (market_mean - risk_free_rate)
    alpha = asset_mean - expected_return
    
    return alpha

def calculate_portfolio_return(returns, weights):
    """Calculate portfolio return given individual returns and weights"""
    if isinstance(returns, pd.DataFrame):
        return (returns * weights).sum(axis=1)
    else:
        return np.dot(returns, weights)

def calculate_portfolio_volatility(cov_matrix, weights):
    """Calculate portfolio volatility given covariance matrix and weights"""
    portfolio_variance = np.dot(weights.T, np.dot(cov_matrix, weights))
    return np.sqrt(portfolio_variance)