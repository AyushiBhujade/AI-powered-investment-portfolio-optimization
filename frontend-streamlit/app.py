"""
Optimal Portfolio Dashboard - Streamlit Frontend
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json
import os
import sys
from datetime import datetime
import time

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_portfolio_config():
    """Load portfolio configuration"""
    try:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'portfolio.json')
        with open(config_path, 'r') as f:
            return json.load(f)
    except:
        return {"investment": 5000, "tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "JPM"], "weights": [0.2, 0.15, 0.15, 0.2, 0.15, 0.15]}

def get_mock_stock_prices():
    """Generate mock current stock prices"""
    return {
        "AAPL": 248.86,
        "MSFT": 513.03,
        "NVDA": 188.35,
        "AMZN": 220.32,
        "GOOGL": 242.68,
        "JPM": 307.73
    }

def get_mock_metrics():
    """Generate mock financial metrics"""
    return {
        "expected_returns": [0.12, 0.08, 0.15, 0.10, 0.09, 0.07],
        "volatilities": [0.25, 0.22, 0.35, 0.28, 0.24, 0.20],
        "suggested_weights": [0.18, 0.16, 0.18, 0.19, 0.14, 0.15],
        "current_sharpe": 1.24,
        "optimal_sharpe": 1.42
    }

def create_pie_chart(tickers, weights):
    """Create portfolio allocation pie chart"""
    fig = go.Figure(data=[go.Pie(
        labels=tickers,
        values=weights,
        hole=0.4,
        textinfo='label+percent',
        textposition='auto',
        marker=dict(colors=px.colors.qualitative.Set3)
    )])
    fig.update_layout(
        title="Portfolio Allocation",
        height=400,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.01)
    )
    return fig

def create_rebalancing_table(tickers, prices, metrics):
    """Create rebalancing suggestions table"""
    df = pd.DataFrame({
        'Stock': tickers,
        'Price ($)': [prices.get(ticker, 0) for ticker in tickers],
        'Expected Return (%)': [f"{ret*100:.1f}%" for ret in metrics['expected_returns']],
        'Volatility (%)': [f"{vol*100:.1f}%" for vol in metrics['volatilities']],
        'Current Weight (%)': [f"{w*100:.1f}%" for w in load_portfolio_config()['weights']],
        'Suggested Weight (%)': [f"{w*100:.1f}%" for w in metrics['suggested_weights']]
    })
    return df

def main():
    # Page configuration
    st.set_page_config(
        page_title="Optimal Portfolio",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Load data
    portfolio = load_portfolio_config()
    prices = get_mock_stock_prices()
    metrics = get_mock_metrics()
    
    # Header
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🎯 Optimal Portfolio")
    with col2:
        st.markdown("### Hello Rahayu! 👋")
        st.image("https://via.placeholder.com/60x60/4CAF50/white?text=R", width=60)
    
    st.divider()
    
    # Main layout - 3 columns
    left_col, middle_col, right_col = st.columns([1, 1, 1])
    
    # LEFT PANE - Investment Overview & Pie Chart
    with left_col:
        st.markdown("### 💰 Investment Overview")
        st.metric("Total Investment", f"${portfolio['investment']:,}")
        
        # Portfolio pie chart
        fig_pie = create_pie_chart(portfolio['tickers'], portfolio['weights'])
        st.plotly_chart(fig_pie, use_container_width=True, key="pie_chart")
    
    # MIDDLE PANE - Bot Suggestions & Chat
    with middle_col:
        st.markdown("### 🤖 AI Suggestions")
        
        suggestions = [
            "💡 Consider increasing NVDA allocation for higher returns",
            "⚠️ JPM shows lower volatility - good for risk management", 
            "📈 AAPL momentum suggests potential rebalancing opportunity",
            "🎯 Current portfolio Sharpe ratio can be improved by 14%"
        ]
        
        for suggestion in suggestions:
            st.info(suggestion)
        
        st.markdown("### 💬 Chat with SharpeBot")
        
        # Chat interface
        if "messages" not in st.session_state:
            st.session_state.messages = [
                {"role": "assistant", "content": "Hi! I'm SharpeBot. Ask me about your portfolio performance!"}
            ]
        
        # Display chat messages
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask about your portfolio..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Mock bot responses
            bot_responses = {
                "sharpe": f"Your current Sharpe ratio is {metrics['current_sharpe']:.2f}",
                "return": "NVDA has the highest expected return at 15.0%",
                "risk": "JPM has the lowest volatility at 20.0%",
                "rebalance": "I suggest increasing NVDA to 18% and reducing JPM to 15%"
            }
            
            response = "I can help with Sharpe ratios, returns, risk analysis, and rebalancing suggestions!"
            for key, value in bot_responses.items():
                if key in prompt.lower():
                    response = value
                    break
            
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    
    # RIGHT PANE - Rebalancing Table & Sharpe Ratios
    with right_col:
        st.markdown("### 📊 Rebalancing Suggestions")
        
        # Create and display rebalancing table
        df_rebalance = create_rebalancing_table(portfolio['tickers'], prices, metrics)
        st.dataframe(df_rebalance, use_container_width=True, hide_index=True)
        
        st.markdown("### 📈 Performance Metrics")
        
        # Sharpe ratios
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Current Sharpe Ratio", f"{metrics['current_sharpe']:.2f}")
        with col2:
            st.metric("Optimal Sharpe Ratio", f"{metrics['optimal_sharpe']:.2f}", 
                     delta=f"+{metrics['optimal_sharpe'] - metrics['current_sharpe']:.2f}")
    
    # Auto-refresh every minute
    placeholder = st.empty()
    with placeholder:
        st.markdown(f"🔄 Last updated: {datetime.now().strftime('%H:%M:%S')}")
    
    # Auto-refresh mechanism
    time.sleep(1)

if __name__ == "__main__":
    main()