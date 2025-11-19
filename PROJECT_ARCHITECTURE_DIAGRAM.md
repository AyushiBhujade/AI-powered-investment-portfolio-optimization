# PortFlow Project Architecture & File Usage Analysis

## 🏗️ ACTIVE SYSTEM ARCHITECTURE

```
📊 PORTFLOW REAL-TIME PORTFOLIO OPTIMIZATION SYSTEM
╭─────────────────────────────────────────────────────────────────╮
│                        DATA FLOW DIAGRAM                       │
╰─────────────────────────────────────────────────────────────────╯

┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   YAHOO FINANCE │───▶│  KAFKA STREAMING │───▶│  FLASK API      │
│   (Real-time)   │    │  (Docker)        │    │  (Port 8000)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ OPTIMIZATION    │    │  REACT FRONTEND │
                       │ ENGINE (scipy)  │    │  (Port 3000)    │
                       └─────────────────┘    └─────────────────┘
```

## 🔗 DETAILED FILE CONNECTIONS

### **ACTIVE FILES - Core System Components**

#### **1. Data Streaming Layer**
```
📁 data_stream/
├── ✅ producer.py              [ACTIVELY USED]
│   ├── Imports: yfinance, kafka, json, datetime, random
│   ├── Function: Fetches real-time stock prices from Yahoo Finance
│   ├── Output: Publishes to Kafka topic "market_prices"
│   ├── Called by: Manual execution (background process)
│   └── Feeds data to: api/server.py (via Kafka)
│
├── ✅ test_consumer.py         [ACTIVELY USED - Testing]
│   ├── Function: Verifies Kafka message consumption
│   ├── Used for: Development/debugging Kafka streams
│   └── Independent testing utility
│
└── ✅ test_yfinance.py         [ACTIVELY USED - Testing]
    ├── Function: Tests Yahoo Finance API connectivity
    └── Independent testing utility
```

#### **2. Analytics Engine**
```
📁 analytics/
└── ✅ financial_metrics.py     [CORE ENGINE - HEAVILY USED]
    ├── Imports: numpy, pandas, yfinance, scipy.optimize, yaml
    ├── Key Functions:
    │   ├── load_config() → reads config/settings.yaml
    │   ├── get_historical_data() → fetches Yahoo Finance data
    │   ├── calculate_beta() → CAPM beta calculations
    │   ├── calculate_expected_return_capm() → expected returns
    │   ├── adjust_expected_return_for_momentum() → [CRITICAL] momentum adjustments
    │   ├── calculate_portfolio_level_metrics() → portfolio optimization
    │   └── scipy.optimize.minimize → Mean-Variance Optimization
    ├── Called by: api/server.py
    ├── Reads from: config/settings.yaml, config/portfolio.json
    └── Provides: Real-time optimized portfolio weights & metrics
```

#### **3. API Layer**
```
📁 api/
└── ✅ server.py                [CORE API - HEAVILY USED]
    ├── Imports: flask, threading, json, kafka, analytics.financial_metrics
    ├── Key Functions:
    │   ├── kafka_consumer_thread() → consumes Kafka "market_prices"
    │   ├── update_metrics_for_price_change() → triggers optimization
    │   ├── get_portfolio() → API endpoint for frontend
    │   └── Flask app on port 8000
    ├── Dependencies:
    │   ├── analytics/financial_metrics.py → optimization calculations
    │   ├── config/portfolio.json → portfolio configuration
    │   └── Kafka consumer → real-time price updates
    ├── Serves: React frontend at localhost:3000
    └── Provides: /api/portfolio endpoint with live metrics
```

#### **4. Frontend Layer**
```
📁 frontend-react/
├── ✅ src/components/Dashboard.tsx    [MAIN UI - HEAVILY USED]
│   ├── Imports: RebalancingTables, ChatBot, AISuggestions, PortfolioValue
│   ├── Function: Main dashboard layout
│   ├── Gets data from: api/server.py via fetch('/api/portfolio')
│   └── Updates: Every 5 seconds with real-time data
│
├── ✅ src/components/RebalancingTables.tsx  [CORE TABLE - HEAVILY USED]
│   ├── Function: Displays Current/Target/Delta weight allocation
│   ├── Features: Color-coded optimization results (green/red)
│   ├── Data source: API metrics (currentWeights, targetWeights, weightDeltas)
│   └── Updates: Real-time with price changes
│
├── ✅ src/components/ChatBot.tsx      [CHAT INTERFACE - ACTIVELY USED]
│   ├── Function: Chat interface with hardcoded responses
│   ├── Features: Mock portfolio Q&A responses
│   ├── Independent: No backend connection (static responses)
│   └── UI: Chat window with bot/user messages
│
├── ✅ src/components/AISuggestions.tsx  [SUGGESTIONS - ACTIVELY USED]
│   ├── Function: Displays hardcoded portfolio suggestions
│   ├── Features: Static AI-style recommendations
│   └── Independent: No backend connection
│
└── ✅ src/components/PortfolioValue.tsx  [PORTFOLIO DISPLAY - ACTIVELY USED]
    ├── Function: Shows portfolio value and pie chart
    ├── Data source: API portfolio data
    └── Features: Investment value, ticker weights visualization
```

#### **5. Configuration Files**
```
📁 config/
├── ✅ settings.yaml            [CORE CONFIG - HEAVILY USED]
│   ├── Contains: risk_free_rate, tickers, Kafka settings
│   ├── Read by: analytics/financial_metrics.py
│   └── Purpose: System parameters for optimization
│
└── ✅ portfolio.json           [CORE CONFIG - HEAVILY USED]
    ├── Contains: investment amount, tickers, current weights
    ├── Read by: api/server.py, analytics/financial_metrics.py
    └── Purpose: Portfolio composition and weights
```

#### **6. Docker Infrastructure**
```
📁 Root level/
├── ✅ docker-compose.yml       [INFRASTRUCTURE - ACTIVELY USED]
│   ├── Function: Kafka + Zookeeper containers
│   ├── Services: zookeeper, kafka (ports 9092, 2181)
│   └── Required for: Real-time data streaming
│
└── ✅ requirements.txt         [DEPENDENCIES - ACTIVELY USED]
    ├── Contains: pandas, numpy, yfinance, kafka-python, scipy, flask
    └── Used by: venv installation
```

---

## ❌ UNUSED FILES & FOLDERS

### **🚫 COMPLETELY UNUSED FILES**

#### **1. bot/ folder - NOT INTEGRATED**
```
📁 bot/
└── ❌ sharpebot.py             [NOT USED - STANDALONE]
    ├── Function: Mock chatbot with hardcoded responses
    ├── Status: Standalone script, not imported anywhere
    ├── Replacement: frontend-react/src/components/ChatBot.tsx
    ├── Issue: No integration with main system
    └── Action: Could be deleted (functionality moved to React)
```

#### **2. utils/ folder - NOT IMPORTED**
```
📁 utils/
├── ❌ finance_utils.py         [NOT USED - REDUNDANT]
│   ├── Functions: calculate_sharpe_ratio, calculate_returns, etc.
│   ├── Status: Not imported by any active file
│   ├── Replacement: analytics/financial_metrics.py has same functions
│   └── Action: Could be deleted (redundant functionality)
│
├── ❌ kafka_utils.py           [NOT USED - REDUNDANT]
│   ├── Functions: create_producer, create_consumer
│   ├── Status: Not imported by any active file
│   ├── Replacement: Direct kafka imports in producer.py and server.py
│   └── Action: Could be deleted (direct imports preferred)
│
└── ❌ optimizer_utils.py       [NOT USED - REDUNDANT]
    ├── Functions: mean_variance_optimization using cvxpy
    ├── Status: Not imported by any active file
    ├── Replacement: analytics/financial_metrics.py uses scipy.optimize
    ├── Issue: Uses cvxpy instead of scipy (different optimization approach)
    └── Action: Could be deleted (scipy approach preferred)
```

#### **3. frontend-streamlit/ folder - NOT USED**
```
📁 frontend-streamlit/
└── ❌ app.py                   [NOT USED - REPLACED]
    ├── Function: Streamlit dashboard
    ├── Status: Replaced by React frontend
    ├── Port: Would run on 8501 (not used)
    └── Action: Keep for reference or delete
```

#### **4. user_files/ folder - DOCUMENTATION ONLY**
```
📁 user_files/
├── ❌ backend.txt              [DOCUMENTATION]
├── ❌ building_project.txt     [DOCUMENTATION]
├── ❌ file_structure.txt       [DOCUMENTATION]
├── ❌ prompts.txt              [DOCUMENTATION]
└── ❌ Project_FDS.ipynb        [DOCUMENTATION]
    └── Status: Planning documents, not runtime files
```

---

## 🔄 ACTIVE DATA FLOW

### **Real-time Processing Chain:**
```
1. Yahoo Finance API
   ↓ (yfinance library)
2. data_stream/producer.py
   ↓ (Kafka publish to "market_prices")
3. api/server.py (Kafka consumer)
   ↓ (triggers optimization)
4. analytics/financial_metrics.py
   ↓ (scipy.optimize.minimize)
5. frontend-react/ (React components)
   ↓ (displays results)
6. User Interface (localhost:3000)
```

### **Configuration Loading Chain:**
```
1. config/settings.yaml → analytics/financial_metrics.py
2. config/portfolio.json → api/server.py
3. API endpoint → React frontend
```

### **Optimization Process Chain:**
```
1. Price Change (Kafka) → api/server.py
2. server.py → analytics/financial_metrics.py
3. financial_metrics.py → scipy.optimize.minimize
4. Optimized weights → API response
5. API response → React RebalancingTables.tsx
6. UI update with color-coded changes
```

---

## 📊 SYSTEM STATUS SUMMARY

### **✅ WORKING COMPONENTS (9 core files)**
- data_stream/producer.py
- analytics/financial_metrics.py  
- api/server.py
- frontend-react/src/components/* (5 components)
- config/settings.yaml
- config/portfolio.json
- docker-compose.yml

### **❌ UNUSED COMPONENTS (9 files)**
- bot/sharpebot.py
- utils/* (3 files)
- frontend-streamlit/app.py
- user_files/* (5 documentation files)

### **🎯 OPTIMIZATION RESULTS**
Your project has successfully eliminated redundancy:
- ✅ Single optimization approach (scipy vs cvxpy)
- ✅ Single frontend (React vs Streamlit) 
- ✅ Direct imports vs utility wrappers
- ✅ Integrated chat (React component vs standalone bot)

### **💡 CLEANUP RECOMMENDATIONS**
1. **Safe to Delete**: utils/, bot/sharpebot.py
2. **Keep for Reference**: frontend-streamlit/app.py
3. **Archive**: user_files/ (documentation)
4. **Core System**: 9 files providing full functionality

Your momentum-responsive optimization system is lean and efficient! 🚀