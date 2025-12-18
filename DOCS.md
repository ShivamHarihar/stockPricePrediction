# 📚 Stock Price Prediction System - Technical Documentation

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Data Flow](#data-flow)
3. [Model Architecture](#model-architecture)
4. [API Documentation](#api-documentation)
5. [Feature Engineering](#feature-engineering)
6. [Deployment Guide](#deployment-guide)
7. [Performance Optimization](#performance-optimization)
8. [Troubleshooting](#troubleshooting)
9. [Future Improvements](#future-improvements)

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Stock Price Prediction System                │
├─────────────────────────────────────────────────────────────────┤
│  Presentation Layer                                             │
│  ├── Flask Web App (Bootstrap UI)                              │
│  ├── Streamlit Dashboard                                       │
│  └── REST API Endpoints                                        │
├─────────────────────────────────────────────────────────────────┤
│  Business Logic Layer                                           │
│  ├── Prediction Engine                                         │
│  ├── Feature Engineering                                       │
│  ├── Model Management                                          │
│  └── Data Validation                                           │
├─────────────────────────────────────────────────────────────────┤
│  Data Layer                                                     │
│  ├── Yahoo Finance API                                         │
│  ├── Historical Data Storage                                   │
│  ├── Model Persistence                                         │
│  └── Cache Management                                          │
├─────────────────────────────────────────────────────────────────┤
│  ML Model Layer                                                 │
│  ├── LSTM Neural Network                                       │
│  ├── Hyperparameter Tuning                                     │
│  ├── Model Training Pipeline                                   │
│  └── Model Evaluation                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Component Interaction Diagram

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Client    │    │   Flask     │    │  Streamlit  │
│  (Browser)  │    │    App      │    │  Dashboard  │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       │ HTTP/WebSocket   │                  │
       └──────────────────┼──────────────────┘
                          │
                    ┌─────▼─────┐
                    │   API     │
                    │  Gateway  │
                    └─────┬─────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
   │  Data   │      │ Feature │      │  Model  │
   │ Fetcher │      │Engineer │      │ Builder │
   └────┬────┘      └────┬────┘      └────┬────┘
        │                │                │
        │                │                │
   ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
   │ Yahoo   │      │Technical│      │  LSTM   │
   │Finance  │      │Indicators│     │  Model  │
   └─────────┘      └─────────┘      └─────────┘
```

## Data Flow

### 1. Data Acquisition Flow

```
User Request → Data Fetcher → Yahoo Finance API → Data Validation → Storage
     │              │              │                    │            │
     │              │              │                    │            │
     ▼              ▼              ▼                    ▼            ▼
Symbol Input → yfinance.Ticker → Raw OHLCV Data → Validation → CSV/DB
```

### 2. Feature Engineering Flow

```
Raw Data → Technical Indicators → Feature Selection → Normalization → Sequences
    │              │                      │               │            │
    │              │                      │               │            │
    ▼              ▼                      ▼               ▼            ▼
OHLCV Data → SMA,RSI,MACD,BB → Feature Matrix → Scaled Data → LSTM Input
```

### 3. Prediction Flow

```
User Input → Data Fetch → Feature Engineering → Model Loading → Prediction → Response
     │           │              │                   │             │          │
     │           │              │                   │             │          │
     ▼           ▼              ▼                   ▼             ▼          ▼
Symbol/Days → Historical → Technical Features → LSTM Model → Future Prices → JSON
```

## Model Architecture

### LSTM Model Structure

```
Input Layer (60, n_features)
    │
    ▼
┌─────────────────────────────────────┐
│ LSTM Layer 1 (100 units)           │
│ ├── return_sequences=True           │
│ ├── BatchNormalization             │
│ └── Dropout(0.2)                   │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│ LSTM Layer 2 (50 units)            │
│ ├── return_sequences=True           │
│ ├── BatchNormalization             │
│ └── Dropout(0.2)                   │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│ LSTM Layer 3 (25 units)            │
│ ├── return_sequences=False          │
│ ├── BatchNormalization             │
│ └── Dropout(0.2)                   │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│ Dense Layer 1 (50 units)           │
│ ├── activation='relu'               │
│ └── Dropout(0.2)                   │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│ Dense Layer 2 (25 units)           │
│ ├── activation='relu'               │
│ └── Dropout(0.2)                   │
└─────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────┐
│ Output Layer (1 unit)              │
│ └── activation='linear'             │
└─────────────────────────────────────┘
```

### Hyperparameter Configuration

```python
HYPERPARAMETERS = {
    'sequence_length': 60,
    'lstm_units': [50, 100, 150],
    'dropout_rate': [0.2, 0.3, 0.4],
    'learning_rate': [0.001, 0.01, 0.1],
    'batch_size': 32,
    'epochs': 100,
    'validation_split': 0.2,
    'early_stopping_patience': 10,
    'reduce_lr_patience': 5
}
```

### Model Training Pipeline

```
1. Data Preparation
   ├── Fetch historical data (5 years)
   ├── Engineer technical features
   ├── Create sequences (60-day windows)
   └── Split train/test (80/20)

2. Model Training
   ├── Build LSTM architecture
   ├── Compile with Adam optimizer
   ├── Train with callbacks
   └── Validate performance

3. Hyperparameter Tuning
   ├── Grid search over parameter space
   ├── Cross-validation
   ├── Select best parameters
   └── Retrain with optimal settings

4. Model Evaluation
   ├── Calculate metrics (RMSE, MAE, R²)
   ├── Generate predictions
   ├── Compare with baseline
   └── Save model artifacts
```

## API Documentation

### Base URL
```
http://localhost:5000/api
```

### Authentication
Currently, no authentication is required. In production, implement API keys or JWT tokens.

### Endpoints

#### 1. Health Check
```http
GET /api/health
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T12:00:00Z",
    "model_loaded": true
}
```

#### 2. Prediction
```http
POST /api/predict
Content-Type: application/json
```

**Request Body:**
```json
{
    "symbol": "AAPL",
    "days": 30,
    "include_confidence": true
}
```

**Response:**
```json
{
    "symbol": "AAPL",
    "current_price": 150.25,
    "predictions": [
        {
            "date": "2024-01-02",
            "predicted_price": 151.30
        }
    ],
    "days_predicted": 30,
    "confidence": 0.85,
    "model_info": {
        "type": "LSTM",
        "sequence_length": 60,
        "features_used": 45
    },
    "timestamp": "2024-01-01T12:00:00Z"
}
```

#### 3. Historical Data
```http
GET /api/historical/{symbol}?period=1y
```

**Parameters:**
- `symbol`: Stock symbol (required)
- `period`: Time period (optional, default: 1y)

**Response:**
```json
{
    "symbol": "AAPL",
    "period": "1y",
    "data": [
        {
            "date": "2023-01-01",
            "open": 130.28,
            "high": 130.90,
            "low": 124.17,
            "close": 125.07,
            "volume": 112117500
        }
    ],
    "count": 252,
    "timestamp": "2024-01-01T12:00:00Z"
}
```

#### 4. Company Information
```http
GET /api/company-info/{symbol}
```

**Response:**
```json
{
    "symbol": "AAPL",
    "company_info": {
        "name": "Apple Inc.",
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "market_cap": 3000000000000,
        "employees": 164000,
        "website": "https://www.apple.com"
    },
    "current_price": 150.25,
    "timestamp": "2024-01-01T12:00:00Z"
}
```

#### 5. Technical Features
```http
GET /api/features/{symbol}
```

**Response:**
```json
{
    "symbol": "AAPL",
    "features": {
        "sma_20": 148.50,
        "rsi": 65.30,
        "macd": 1.25,
        "bb_percent": 0.75
    },
    "feature_count": 45,
    "feature_names": ["sma_20", "rsi", "macd", ...],
    "timestamp": "2024-01-01T12:00:00Z"
}
```

#### 6. Model Information
```http
GET /api/model-info
```

**Response:**
```json
{
    "model_type": "LSTM",
    "sequence_length": 60,
    "target_column": "close",
    "scaler_type": "minmax",
    "feature_count": 45,
    "feature_columns": ["sma_20", "rsi", "macd", ...],
    "model_loaded": true,
    "timestamp": "2024-01-01T12:00:00Z"
}
```

### Error Responses

#### 400 Bad Request
```json
{
    "error": "Invalid symbol",
    "details": "Symbol must be 1-5 uppercase letters"
}
```

#### 500 Internal Server Error
```json
{
    "error": "Prediction failed",
    "details": "Model not loaded or data processing error"
}
```

## Feature Engineering

### Technical Indicators

#### 1. Simple Moving Averages (SMA)
```python
def calculate_sma(data, window):
    return data['close'].rolling(window=window).mean()
```

**Windows:** 5, 10, 20, 50, 100 days

#### 2. Exponential Moving Averages (EMA)
```python
def calculate_ema(data, window):
    return data['close'].ewm(span=window).mean()
```

**Windows:** 12, 26, 50 days

#### 3. Relative Strength Index (RSI)
```python
def calculate_rsi(data, window=14):
    delta = data['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))
```

#### 4. MACD (Moving Average Convergence Divergence)
```python
def calculate_macd(data, fast=12, slow=26, signal=9):
    ema_fast = data['close'].ewm(span=fast).mean()
    ema_slow = data['close'].ewm(span=slow).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram
```

#### 5. Bollinger Bands
```python
def calculate_bollinger_bands(data, window=20, std_dev=2):
    sma = data['close'].rolling(window=window).mean()
    std = data['close'].rolling(window=window).std()
    upper_band = sma + (std * std_dev)
    lower_band = sma - (std * std_dev)
    return upper_band, sma, lower_band
```

### Volume Indicators

#### 1. On-Balance Volume (OBV)
```python
def calculate_obv(data):
    obv = np.where(data['close'] > data['close'].shift(1), data['volume'],
                   np.where(data['close'] < data['close'].shift(1), -data['volume'], 0))
    return obv.cumsum()
```

#### 2. Volume Price Trend (VPT)
```python
def calculate_vpt(data):
    vpt = (data['volume'] * (data['close'] - data['close'].shift(1)) / data['close'].shift(1)).cumsum()
    return vpt
```

### Price Features

#### 1. Price Changes
```python
def calculate_price_features(data):
    data['price_change'] = data['close'].pct_change()
    data['price_change_abs'] = data['close'].diff()
    data['volatility_20'] = data['price_change'].rolling(window=20).std()
    return data
```

#### 2. Gap Analysis
```python
def calculate_gap_features(data):
    data['gap'] = (data['open'] - data['close'].shift(1)) / data['close'].shift(1)
    data['gap_filled'] = ((data['gap'] > 0) & (data['low'] <= data['close'].shift(1))).astype(int)
    return data
```

## Deployment Guide

### Local Development

#### 1. Environment Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export FLASK_ENV=development
export FLASK_DEBUG=True
```

#### 2. Model Training
```bash
# Train model
python train_model.py --symbol AAPL --period 5y

# Verify model files
ls models/
# Should see: lstm_model.h5, scaler.pkl, feature_scaler.pkl
```

#### 3. Start Services
```bash
# Terminal 1: Flask API
python app.py

# Terminal 2: Streamlit Dashboard
streamlit run streamlit_app.py
```

### Production Deployment

#### 1. Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

**Build and Run:**
```bash
docker build -t stock-predictor .
docker run -p 5000:5000 stock-predictor
```

#### 2. Heroku Deployment

**Procfile:**
```
web: gunicorn app:app
worker: python train_model.py
```

**Deploy:**
```bash
heroku create your-stock-predictor
git push heroku main
```

#### 3. AWS Deployment

**Using Elastic Beanstalk:**
```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init

# Create environment
eb create production

# Deploy
eb deploy
```

### Environment Variables

#### Development
```bash
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key
LOG_LEVEL=DEBUG
```

#### Production
```bash
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
LOG_LEVEL=INFO
MODEL_PATH=models/lstm_model.h5
SCALER_PATH=models/scaler.pkl
```

## Performance Optimization

### Model Optimization

#### 1. GPU Acceleration
```python
# Enable GPU if available
import tensorflow as tf
physical_devices = tf.config.list_physical_devices('GPU')
if physical_devices:
    tf.config.experimental.set_memory_growth(physical_devices[0], True)
```

#### 2. Model Quantization
```python
# Quantize model for faster inference
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()
```

#### 3. Batch Processing
```python
# Process multiple predictions in batches
def batch_predict(symbols, days):
    results = []
    for symbol in symbols:
        prediction = predict_single(symbol, days)
        results.append(prediction)
    return results
```

### API Optimization

#### 1. Caching
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@cache.memoize(timeout=300)  # Cache for 5 minutes
def get_historical_data(symbol, period):
    # Expensive data fetching operation
    pass
```

#### 2. Async Processing
```python
import asyncio
import aiohttp

async def fetch_multiple_symbols(symbols):
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_symbol_data(session, symbol) for symbol in symbols]
        return await asyncio.gather(*tasks)
```

#### 3. Database Optimization
```python
# Use connection pooling
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

## Troubleshooting

### Common Issues

#### 1. Model Loading Errors

**Error:** `FileNotFoundError: models/lstm_model.h5`

**Solution:**
```bash
# Ensure model is trained
python train_model.py --symbol AAPL

# Check file permissions
ls -la models/
chmod 644 models/*.h5 models/*.pkl
```

#### 2. Memory Issues

**Error:** `ResourceExhaustedError: OOM when allocating tensor`

**Solutions:**
```python
# Reduce batch size
BATCH_SIZE = 16  # Instead of 32

# Reduce sequence length
SEQUENCE_LENGTH = 30  # Instead of 60

# Use mixed precision
tf.keras.mixed_precision.set_global_policy('mixed_float16')
```

#### 3. Data Fetching Issues

**Error:** `yfinance.exceptions.YFinanceException`

**Solutions:**
```python
# Add retry logic
import time
from functools import wraps

def retry(max_attempts=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise e
                    time.sleep(delay * (2 ** attempt))
            return wrapper
        return decorator

@retry(max_attempts=3)
def fetch_data(symbol):
    return yf.download(symbol)
```

#### 4. API Performance Issues

**Error:** Slow response times

**Solutions:**
```python
# Implement request timeouts
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)
```

### Debugging Tools

#### 1. Logging Configuration
```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/debug.log'),
        logging.StreamHandler()
    ]
)
```

#### 2. Performance Profiling
```python
import cProfile
import pstats

def profile_function(func):
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        result = func(*args, **kwargs)
        profiler.disable()
        
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)
        
        return result
    return wrapper
```

#### 3. Memory Profiling
```python
from memory_profiler import profile

@profile
def memory_intensive_function():
    # Function to profile
    pass
```

## Future Improvements

### Short-term Enhancements (1-3 months)

#### 1. Multi-Stock Support
```python
class MultiStockPredictor:
    def __init__(self):
        self.models = {}
        self.symbols = []
    
    def add_symbol(self, symbol):
        # Train model for new symbol
        pass
    
    def predict_portfolio(self, symbols, days):
        # Predict multiple stocks simultaneously
        pass
```

#### 2. Real-time Data Integration
```python
import websocket
import json

class RealTimeDataFeed:
    def __init__(self, symbols):
        self.symbols = symbols
        self.ws = None
    
    def connect(self):
        # Connect to real-time data feed
        pass
    
    def on_message(self, message):
        # Process real-time price updates
        pass
```

#### 3. Advanced Risk Metrics
```python
def calculate_risk_metrics(predictions, historical_data):
    # Value at Risk (VaR)
    var_95 = np.percentile(predictions, 5)
    
    # Expected Shortfall
    es = np.mean(predictions[predictions <= var_95])
    
    # Sharpe Ratio
    returns = np.diff(predictions) / predictions[:-1]
    sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252)
    
    return {
        'var_95': var_95,
        'expected_shortfall': es,
        'sharpe_ratio': sharpe
    }
```

### Medium-term Enhancements (3-6 months)

#### 1. Ensemble Methods
```python
class EnsemblePredictor:
    def __init__(self):
        self.models = {
            'lstm': LSTMPredictor(),
            'transformer': TransformerPredictor(),
            'xgboost': XGBoostPredictor()
        }
    
    def predict(self, data):
        predictions = []
        weights = []
        
        for name, model in self.models.items():
            pred = model.predict(data)
            predictions.append(pred)
            weights.append(self.get_model_weight(name))
        
        # Weighted ensemble prediction
        return np.average(predictions, weights=weights)
```

#### 2. News Sentiment Integration
```python
import requests
from textblob import TextBlob

class NewsSentimentAnalyzer:
    def __init__(self, api_key):
        self.api_key = api_key
    
    def get_news_sentiment(self, symbol):
        # Fetch news articles
        articles = self.fetch_news(symbol)
        
        # Analyze sentiment
        sentiments = []
        for article in articles:
            sentiment = TextBlob(article['content']).sentiment.polarity
            sentiments.append(sentiment)
        
        return np.mean(sentiments)
```

#### 3. Options Pricing Integration
```python
from scipy.stats import norm

class OptionsPricing:
    def __init__(self):
        pass
    
    def black_scholes(self, S, K, T, r, sigma, option_type='call'):
        # Black-Scholes options pricing
        d1 = (np.log(S/K) + (r + 0.5*sigma**2)*T) / (sigma*np.sqrt(T))
        d2 = d1 - sigma*np.sqrt(T)
        
        if option_type == 'call':
            price = S*norm.cdf(d1) - K*np.exp(-r*T)*norm.cdf(d2)
        else:
            price = K*np.exp(-r*T)*norm.cdf(-d2) - S*norm.cdf(-d1)
        
        return price
```

### Long-term Enhancements (6+ months)

#### 1. Reinforcement Learning
```python
import gym
from stable_baselines3 import PPO

class TradingEnvironment(gym.Env):
    def __init__(self, data):
        self.data = data
        self.current_step = 0
        
    def step(self, action):
        # Execute trading action
        # Calculate reward
        # Return next state
        pass
    
    def reset(self):
        # Reset environment
        pass

# Train RL agent
env = TradingEnvironment(historical_data)
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=100000)
```

#### 2. Cryptocurrency Support
```python
class CryptoDataFetcher:
    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3"
    
    def fetch_crypto_data(self, symbol, days):
        # Fetch cryptocurrency data
        pass
    
    def get_crypto_features(self, data):
        # Calculate crypto-specific features
        pass
```

#### 3. Mobile Application
```python
# React Native or Flutter app
# Features:
# - Real-time price alerts
# - Portfolio tracking
# - Push notifications
# - Offline mode
```

### Research Areas

#### 1. Alternative Data Sources
- Satellite imagery for retail traffic
- Social media sentiment analysis
- Economic indicators integration
- Weather data for commodity stocks

#### 2. Advanced ML Techniques
- Graph Neural Networks for market relationships
- Attention mechanisms for time series
- Meta-learning for quick adaptation
- Federated learning for privacy

#### 3. Quantum Computing
- Quantum machine learning algorithms
- Portfolio optimization
- Risk assessment
- High-frequency trading strategies

---

This documentation provides a comprehensive technical overview of the Stock Price Prediction System. For additional support or questions, please refer to the main README.md or contact the development team.







