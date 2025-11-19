# PortFlow - Optimal Portfolio AI

A real-time portfolio optimization system that streams market data, computes financial metrics, and provides AI-powered investment insights.

## 🎯 Overview

PortFlow is a comprehensive portfolio management solution that combines real-time data streaming, advanced financial analytics, and AI-powered insights to help optimize investment portfolios. The system uses Kafka for data streaming, implements mean-variance optimization, and provides an interactive dashboard for portfolio visualization.

## 🏗️ Architecture

### Core Components

- **Data Stream**: Real-time market data ingestion from Yahoo Finance
- **Analytics Engine**: Financial metrics computation and portfolio analysis
- **Optimizer**: Mean-variance optimization for portfolio rebalancing
- **SharpeBot**: AI-powered conversational interface for portfolio Q&A
- **Frontend Dashboard**: Interactive Streamlit-based visualization

## 📁 Project Structure

```
📦 optimal-portfolio-ai
│
├── config/
│   ├── portfolio.json               # Initial investment config
│   └── settings.yaml                # General params (rf, gamma, tickers)
│
├── data_stream/
│   ├── producer.py                  # Fetch Yahoo data, publish to Kafka
│   └── consumer_test.py             # Verify Kafka stream locally
│
├── analytics/
│   ├── daily_aggregator.py          # Aggregate 1-min → daily close
│   ├── metrics_engine.py            # Compute returns, Sharpe, CAPM
│   └── portfolio_init.py            # Load and verify portfolio config
│
├── optimizer/
│   └── optimizer.py                 # Mean-variance optimization
│
├── bot/
│   └── sharpebot.py                 # Handles user Q&A (mock → AI later)
│
├── frontend/
│   ├── app.py                       # Streamlit dashboard
│   ├── components/                  # Reusable charts / UI pieces
│   └── assets/                      # CSS / images
│
├── utils/
│   ├── kafka_utils.py               # Producer/consumer wrappers
│   ├── finance_utils.py             # Sharpe, CAPM, returns
│   └── optimizer_utils.py           # Risk-return math helpers
│
├── requirements.txt
└── README.md
```

## 🚀 Features

### Phase 1 - Local Prototype (Current)
- **Real-time Data Streaming**: 1-minute interval data fetching from Yahoo Finance
- **Portfolio Configuration**: JSON-based portfolio setup with customizable weights
- **Daily Aggregation**: Converts 1-minute data to daily close prices
- **Financial Metrics**: Computes Sharpe ratio, CAPM metrics, volatility, and returns
- **Portfolio Optimization**: Mean-variance optimization using cvxpy
- **Conversational AI**: Mock responses for portfolio Q&A (SharpeBot)

### Supported Metrics
- Daily and annualized returns
- Portfolio volatility
- Sharpe ratio calculation
- CAPM metrics (α, β, expected return)
- Risk-adjusted performance analysis

## 🛠️ Technology Stack

- **Data Processing**: Python, yfinance, pandas
- **Streaming**: Apache Kafka
- **Optimization**: cvxpy for mean-variance optimization
- **Frontend**: Streamlit
- **AI/ML**: Planned integration with AWS Bedrock/LLM
- **Containerization**: Docker (for Kafka)

## ⚙️ Configuration

### Portfolio Configuration Example
```json
{
  "investment": 50000,
  "tickers": ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "JPM"],
  "weights": [0.2, 0.15, 0.15, 0.2, 0.15, 0.15]
}
```

### Default Settings
- Risk-free rate: 4%
- Data frequency: 1-minute intervals
- Supported tickers: Major US equities
- Optimization method: Mean-variance (Markowitz)

## 🔄 Data Flow

1. **Data Ingestion**: Yahoo Finance → `market_prices` Kafka topic
2. **Aggregation**: 1-minute data → daily close prices → `daily_prices` topic
3. **Analytics**: Daily prices → financial metrics → `portfolio_metrics` topic
4. **Optimization**: Metrics → optimal weights → `rebalance_suggestions` topic
5. **Visualization**: All data streams → Streamlit dashboard

## 🤖 SharpeBot Capabilities

Current mock responses for:
- "What's my current Sharpe ratio?"
- "Which stock has the highest Sharpe?"
- "Suggest a rebalance."

*Future: Integration with LLM for advanced conversational AI*

## 📈 Getting Started

### Prerequisites
- Python 3.8+
- Docker (for Kafka)
- Apache Kafka setup

### Installation
```bash
# Clone the repository
git clone [repository-url]
cd optimal-portfolio-ai

# Install dependencies
pip install -r requirements.txt

# Set up Kafka (Docker)
# [Kafka setup instructions to be added]
```

### Running the System
```bash
# Start the data producer
python data_stream/producer.py

# Run the analytics pipeline
python analytics/daily_aggregator.py
python analytics/metrics_engine.py

# Start the optimizer
python optimizer/optimizer.py

# Launch the dashboard
streamlit run frontend/app.py
```

## 🎯 Development Phases

### ✅ Phase 1 - Local Prototype
- [x] Data streaming setup
- [x] Portfolio configuration
- [x] Daily data aggregation
- [x] Financial metrics computation
- [x] Portfolio optimization
- [x] Basic SharpeBot

### 🔄 Future Phases
- [ ] Cloud deployment (AWS/Azure)
- [ ] Advanced ML models
- [ ] Real-time optimization
- [ ] Enhanced AI integration
- [ ] Mobile application
- [ ] Multi-asset class support

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

[License information to be added]

## 📞 Support

For questions and support, please [contact information to be added].

---

*PortFlow - Optimizing portfolios with AI-powered insights* 🚀