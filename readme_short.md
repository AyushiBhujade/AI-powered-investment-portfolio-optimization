# PortFlow - Real-Time Portfolio Optimization System

## 🚀 What We Built

**PortFlow** is a real-time AI-powered portfolio optimization system that automatically rebalances your investment portfolio based on live market data using advanced financial algorithms.

---

## 📊 1. How We Use Kafka

### **Kafka as Real-Time Data Pipeline**
```
Yahoo Finance → Kafka Producer → Kafka Topic → API Consumer → Frontend
```

**Setup:**
- **Docker Containers**: Zookeeper + Kafka + Kafka-UI running in containers
- **Topic**: `market_prices` - streams live stock price updates
- **Producer**: `data_stream/producer.py` fetches prices every 60 seconds
- **Consumer**: `api/server.py` consumes messages and triggers optimization

**Why Kafka?**
- **Real-time streaming**: No delays between price updates and optimization
- **Scalability**: Can handle thousands of stocks and multiple consumers
- **Reliability**: Message persistence and fault tolerance
- **Decoupling**: Producer and consumer operate independently

---

## 💰 2. Financial Data Source

### **Yahoo Finance API (yfinance)**
```python
# Live data for 6 stocks: AAPL, MSFT, NVDA, AMZN, GOOGL, JPM
import yfinance as yf
ticker_data = yf.download(tickers, period="1d", interval="1m")
```

**What We Get:**
- **Real-time prices**: Updated every minute during market hours
- **Historical data**: 1-year history for CAPM calculations
- **Market benchmark**: S&P 500 (^GSPC) for beta calculations
- **Free API**: No API keys or subscription required

**Data Flow:**
1. **Fetch**: Current prices + price changes from previous close
2. **Calculate**: Expected returns using CAPM (Capital Asset Pricing Model)
3. **Stream**: Publish to Kafka for real-time processing

---

## 🏗️ 3. What We Built - Complete System Architecture

### **🔄 Real-Time Portfolio Optimization Engine**

#### **Backend Components:**

**📈 Financial Analytics (`analytics/financial_metrics.py`)**
- **CAPM Calculations**: Beta, expected returns, risk-free rate adjustments
- **Mean-Variance Optimization**: Uses `scipy.optimize.minimize` for maximum Sharpe ratio
- **Momentum Integration**: Adjusts expected returns based on real-time price changes
- **Portfolio Metrics**: Sharpe ratio, volatility, correlation matrix

**🌐 Flask API Server (`api/server.py`)**
- **Kafka Consumer**: Listens to `market_prices` topic
- **Real-time Optimization**: Triggers portfolio recalculation on price updates
- **REST API**: Serves portfolio data to frontend at `/api/portfolio`
- **Throttling**: Prevents excessive calculations (max once per 5 seconds)

#### **Frontend Components:**

**⚛️ React Dashboard (`frontend-react/`)**
- **Real-time Updates**: Fetches API data every 5 seconds
- **Portfolio Overview**: Investment value, current weights, pie chart
- **Optimization Table**: Current vs Target vs Delta weights (color-coded)
- **AI Chat Interface**: Mock portfolio Q&A assistant
- **Responsive Design**: Dark theme with professional styling

#### **🐳 Infrastructure:**

**Docker Compose Setup:**
```yaml
services:
  zookeeper: # Kafka coordination
  kafka: # Message streaming (port 9092)
  kafka-ui: # Web interface (port 8080)
```

### **🎯 Key Features Built:**

1. **📊 Live Portfolio Monitoring**
   - Real-time stock prices with change indicators
   - Portfolio value tracking ($2,000 initial investment)
   - Individual stock performance metrics

2. **🔄 Dynamic Optimization**
   - **Momentum-Responsive**: Optimization adjusts to price movements
   - **Sharpe Ratio Maximization**: Finds optimal risk-adjusted returns
   - **Weight Rebalancing**: Shows exactly how to reallocate funds

3. **📈 Advanced Financial Metrics**
   - **CAPM Integration**: Beta calculations vs S&P 500
   - **Expected Return Modeling**: Risk-free rate + market premium
   - **Volatility Analysis**: Standard deviation of returns
   - **Correlation Matrix**: Inter-stock relationships

4. **🤖 AI-Powered Interface**
   - Mock chatbot with portfolio insights
   - Automated suggestions and recommendations
   - User-friendly Q&A for investment decisions

### **💡 Innovation Highlights:**

- **Real-Time Optimization**: Most systems batch-process daily; ours optimizes every minute
- **Momentum Integration**: Adjusts expected returns based on current price trends
- **Full-Stack Integration**: Seamless data flow from market data to user interface
- **Professional UI**: Color-coded optimization results with intuitive visualizations

---

## 🚀 System Status: **FULLY OPERATIONAL**

✅ **Kafka**: Streaming live market data  
✅ **Producer**: Fetching Yahoo Finance every 60 seconds  
✅ **API**: Processing optimization calculations  
✅ **Frontend**: Displaying real-time results at `localhost:3000`

**Result**: A complete, production-ready portfolio optimization system that responds to market changes in real-time! 📊💰