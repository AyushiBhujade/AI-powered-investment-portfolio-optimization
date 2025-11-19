"""
Optimization utility functions for portfolio optimization
"""

import numpy as np
import pandas as pd
import cvxpy as cp

def mean_variance_optimization(expected_returns, cov_matrix, risk_free_rate=0.04):
    """
    Perform mean-variance optimization to maximize Sharpe ratio
    
    Args:
        expected_returns: Array of expected returns for each asset
        cov_matrix: Covariance matrix of asset returns
        risk_free_rate: Risk-free rate
    
    Returns:
        Optimal weights array
    """
    n_assets = len(expected_returns)
    
    # Define optimization variables
    weights = cp.Variable(n_assets)
    
    # Portfolio return and risk
    portfolio_return = expected_returns.T @ weights
    portfolio_risk = cp.quad_form(weights, cov_matrix)
    
    # Objective: Maximize Sharpe ratio (equivalent to maximizing excess return / risk)
    objective = cp.Maximize((portfolio_return - risk_free_rate) / cp.sqrt(portfolio_risk))
    
    # Constraints
    constraints = [
        cp.sum(weights) == 1,  # Weights sum to 1
        weights >= 0           # Long-only portfolio
    ]
    
    # Solve optimization problem
    problem = cp.Problem(objective, constraints)
    problem.solve()
    
    if problem.status == cp.OPTIMAL:
        return weights.value
    else:
        print(f"Optimization failed with status: {problem.status}")
        return None

def efficient_frontier_point(expected_returns, cov_matrix, target_return):
    """
    Find the minimum variance portfolio for a given target return
    
    Args:
        expected_returns: Array of expected returns
        cov_matrix: Covariance matrix
        target_return: Target portfolio return
    
    Returns:
        Optimal weights for minimum variance at target return
    """
    n_assets = len(expected_returns)
    
    weights = cp.Variable(n_assets)
    portfolio_return = expected_returns.T @ weights
    portfolio_risk = cp.quad_form(weights, cov_matrix)
    
    objective = cp.Minimize(portfolio_risk)
    constraints = [
        cp.sum(weights) == 1,
        portfolio_return == target_return,
        weights >= 0
    ]
    
    problem = cp.Problem(objective, constraints)
    problem.solve()
    
    if problem.status == cp.OPTIMAL:
        return weights.value
    else:
        return None

def calculate_portfolio_metrics(weights, expected_returns, cov_matrix, risk_free_rate=0.04):
    """
    Calculate key portfolio metrics given weights
    
    Args:
        weights: Portfolio weights
        expected_returns: Expected returns array
        cov_matrix: Covariance matrix
        risk_free_rate: Risk-free rate
    
    Returns:
        Dictionary with portfolio metrics
    """
    portfolio_return = np.dot(weights, expected_returns)
    portfolio_variance = np.dot(weights.T, np.dot(cov_matrix, weights))
    portfolio_volatility = np.sqrt(portfolio_variance)
    
    sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
    
    return {
        'expected_return': portfolio_return,
        'volatility': portfolio_volatility,
        'sharpe_ratio': sharpe_ratio,
        'weights': weights
    }

def risk_parity_optimization(cov_matrix):
    """
    Risk parity optimization - equal risk contribution from each asset
    
    Args:
        cov_matrix: Covariance matrix
    
    Returns:
        Risk parity weights
    """
    n_assets = cov_matrix.shape[0]
    
    # Initialize with equal weights
    weights = np.ones(n_assets) / n_assets
    
    # Iterative approach to find risk parity weights
    for _ in range(100):  # Maximum iterations
        portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        marginal_contrib = np.dot(cov_matrix, weights) / portfolio_vol
        contrib = weights * marginal_contrib
        
        # Update weights to equalize risk contributions
        weights = weights * (contrib.mean() / contrib)
        weights = weights / weights.sum()  # Normalize
        
        # Check convergence
        if np.max(np.abs(contrib - contrib.mean())) < 1e-6:
            break
    
    return weights