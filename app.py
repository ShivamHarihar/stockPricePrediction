"""
Flask Web Application for Stock Price Prediction
Provides REST API endpoints for predictions and web interface
"""

import os
import sys
import logging
import json
import traceback
import time
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
from werkzeug.exceptions import BadRequest

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from data_fetcher import DataFetcher
from feature_engineering import FeatureEngineer
from model_builder import LSTMPredictor
from cache_manager import cached, cache
from rate_limiter import check_rate_limit, get_rate_limit_headers
from monitoring import init_monitoring, record_request_metrics, add_alert, get_health_status
import requests
from xml.etree import ElementTree as ET

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app)

# Global variables for model and data
predictor = None
current_data = None
current_symbol = None

APP_INITIALIZED = False

def _safe_initialize():
    global APP_INITIALIZED
    if not APP_INITIALIZED:
        try:
            initialize_app()
        except Exception as e:
            logger.error(f"Initialization failed at import time: {e}")
        finally:
            APP_INITIALIZED = True

# Initialize immediately to support WSGI servers that don't run __main__
# _safe_initialize() - Moved to bottom of file



def load_model():
    """Load the trained LSTM model"""
    global predictor
    try:
        logger.info("Loading trained model...")
        predictor = LSTMPredictor()
        # First try default path
        try:
            predictor.load_model()
            logger.info("Model loaded successfully from models/lstm_model.h5")
            return True
        except Exception as e1:
            logger.warning(f"Failed to load default model: {e1}. Trying best_lstm_model.h5...")
            # Fallback to best model path
            predictor = LSTMPredictor()
            predictor.load_model(
                model_path="models/best_lstm_model.h5",
                scaler_path="models/scaler.pkl",
                feature_scaler_path="models/feature_scaler.pkl"
            )
            logger.info("Model loaded successfully from models/best_lstm_model.h5")
            return True
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        predictor = None
        return False


def get_stock_data(symbol: str, period: str = "1y") -> pd.DataFrame:
    """
    Get stock data for a given symbol
    
    Args:
        symbol (str): Stock symbol
        period (str): Time period for data
        
    Returns:
        pd.DataFrame: Stock data
    """
    try:
        logger.info(f"Fetching data for {symbol}")
        fetcher = DataFetcher(symbol, period)
        data = fetcher.fetch_data()
        
        # Engineer features
        engineer = FeatureEngineer()
        engineered_data = engineer.engineer_all_features(data)
        
        return engineered_data
        
    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {str(e)}")
        # Fallback: try local CSV if available (e.g., sample AAPL data)
        try:
            fallback_path = os.path.join('data', f'{symbol}_historical_data.csv')
            if not os.path.exists(fallback_path):
                fallback_path = os.path.join('data', 'AAPL_historical_data.csv')
            if os.path.exists(fallback_path):
                logger.warning(f"Using fallback CSV data: {fallback_path}")
                df = pd.read_csv(fallback_path)
                # Ensure date column is datetime
                if 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date'])
                else:
                    df.rename(columns={'Date': 'date'}, inplace=True)
                    df['date'] = pd.to_datetime(df['date'])
                # Normalize column names
                lower_cols = {c: c.lower() for c in df.columns}
                df.rename(columns=lower_cols, inplace=True)
                engineer = FeatureEngineer()
                return engineer.engineer_all_features(df)
        except Exception as e2:
            logger.error(f"Fallback data load failed: {e2}")
        raise


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    try:
        # Get system health status
        health_status = get_health_status()
        
        # Get cache stats
        cache_stats = cache.get_stats()
        
        response = {
            'status': health_status['status'],
            'timestamp': datetime.now().isoformat(),
            'model_loaded': predictor is not None,
            'health': health_status,
            'cache': cache_stats,
            'version': '1.0.0'
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            'status': 'error',
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500


@app.route('/api/symbols', methods=['GET'])
def get_symbols():
    """Get list of supported symbols"""
    # In a real application, this could be fetched from a database
    popular_symbols = [
        'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
        'AMD', 'INTC', 'CRM', 'ADBE', 'PYPL', 'UBER', 'LYFT', 'SPOT',
        'TWTR', 'SNAP', 'SQ', 'ROKU', 'ZM', 'DOCU', 'OKTA', 'CRWD'
    ]
    
    return jsonify({
        'symbols': popular_symbols,
        'count': len(popular_symbols)
    })


@app.route('/api/company-info/<symbol>')
def get_company_info(symbol):
    """Get company information for a symbol"""
    try:
        symbol = symbol.upper()
        fetcher = DataFetcher(symbol)
        info = fetcher.get_company_info()
        current_price = fetcher.get_current_price()
        
        return jsonify({
            'symbol': symbol,
            'company_info': info,
            'current_price': current_price,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting company info for {symbol}: {str(e)}")
        return jsonify({
            'error': f'Failed to get company info for {symbol}',
            'details': str(e)
        }), 400


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint
    
    Expected JSON payload:
    {
        "symbol": "AAPL",
        "days": 30,
        "include_confidence": true
    }
    """
    start_time = time.time()
    
    try:
        # Check rate limit
        allowed, rate_limit_info = check_rate_limit(request, 'predict')
        if not allowed:
            headers = get_rate_limit_headers(rate_limit_info)
            return jsonify({
                'error': 'Rate limit exceeded',
                'retry_after': rate_limit_info.get('retry_after')
            }), 429, headers
        
        # Validate request
        if not request.is_json:
            record_request_metrics('predict', time.time() - start_time, 400)
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        
        # Validate required fields
        if 'symbol' not in data:
            record_request_metrics('predict', time.time() - start_time, 400)
            return jsonify({'error': 'Symbol is required'}), 400
        
        symbol = data['symbol'].upper()
        days = data.get('days', 30)
        include_confidence = data.get('include_confidence', False)
        
        # Validate inputs
        if not isinstance(symbol, str) or len(symbol) < 1:
            record_request_metrics('predict', time.time() - start_time, 400)
            return jsonify({'error': 'Invalid symbol'}), 400
        
        if not isinstance(days, int) or days < 1 or days > 365:
            record_request_metrics('predict', time.time() - start_time, 400)
            return jsonify({'error': 'Days must be between 1 and 365'}), 400
        
        # Check if model is loaded; try lazy-load once
        baseline_fallback = False
        # Check if model is loaded; try lazy-load once
        baseline_fallback = False
        if predictor is None or predictor.model is None:
            logger.warning("Predictor not fully initialized. Attempting lazy model load...")
            if not load_model():
                logger.warning("Model load failed. Will use baseline fallback predictions.")
                baseline_fallback = True
        
        logger.info(f"Making prediction for {symbol}, {days} days")
        
        # Check cache first
        cache_key = f"prediction:{symbol}:{days}:{include_confidence}"
        cached_result = cache.get(cache_key)
        if cached_result:
            logger.info(f"Cache hit for {symbol}")
            record_request_metrics('predict', time.time() - start_time, 200)
            return jsonify(cached_result)
        
        # Get stock data
        stock_data = get_stock_data(symbol, "2y")  # Get 2 years for better predictions

        # Align features with the trained model's expected inputs
        try:
            if predictor and getattr(predictor, 'feature_columns', None):
                missing_features = [
                    col for col in predictor.feature_columns if col not in stock_data.columns
                ]
                if missing_features:
                    logger.warning(
                        f"Missing features in incoming data for {symbol}: {missing_features}. "
                        "Filling with 0.0 to allow prediction."
                    )
                    for col in missing_features:
                        stock_data[col] = 0.0
        except Exception as e:
            logger.error(f"Error aligning features for prediction: {e}")
            raise
        
        # Make predictions
        if not baseline_fallback:
            predictions = predictor.predict_future(stock_data, days)
        else:
            # Baseline fallback using recent average daily return
            recent = stock_data['close'].tail(60).astype(float)
            last_close = float(recent.iloc[-1])
            if len(recent) > 1:
                daily_returns = recent.pct_change().dropna()
                avg_ret = float(daily_returns.mean())
            else:
                avg_ret = 0.0
            preds = []
            price = last_close
            for _ in range(days):
                price = price * (1.0 + avg_ret)
                preds.append(price)
            predictions = np.array(preds)
        
        # Get current price (fallback to last close)
        fetcher = DataFetcher(symbol)
        current_price = fetcher.get_current_price()
        if not current_price or current_price <= 0:
            try:
                current_price = float(stock_data['close'].iloc[-1])
            except Exception:
                current_price = 0.0
        
        # Calculate confidence (simplified - based on recent volatility)
        confidence = None
        if include_confidence:
            try:
                recent_volatility = stock_data['close'].tail(20).std()
                if current_price and current_price > 0:
                    confidence = max(0.5, min(0.95, 1 - (recent_volatility / current_price)))
                else:
                    confidence = 0.5
            except Exception:
                confidence = 0.5
        
        # Generate dates for predictions
        last_date = stock_data['date'].max()
        prediction_dates = [last_date + timedelta(days=i+1) for i in range(days)]
        
        # Format response
        response = {
            'symbol': symbol,
            'current_price': float(current_price),
            'predictions': [
                {
                    'date': date.strftime('%Y-%m-%d'),
                    'predicted_price': float(pred)
                }
                for date, pred in zip(prediction_dates, predictions)
            ],
            'days_predicted': days,
            'model_info': (
                {
                    'type': 'LSTM',
                    'sequence_length': predictor.sequence_length,
                    'features_used': len(predictor.feature_columns)
                } if not baseline_fallback else {
                    'type': 'baseline-naive',
                    'description': 'Geometric growth using recent average daily return',
                    'features_used': 1
                }
            ),
            'timestamp': datetime.now().isoformat()
        }
        
        if confidence is not None:
            response['confidence'] = float(confidence)
        
        # Cache the result for 5 minutes
        cache.set(cache_key, response, ttl=300)
        
        # Record metrics
        processing_time = time.time() - start_time
        record_request_metrics('predict', processing_time, 200)
        
        logger.info(f"Prediction completed for {symbol} in {processing_time:.2f}s")
        return jsonify(response)
        
    except Exception as e:
        processing_time = time.time() - start_time
        record_request_metrics('predict', processing_time, 500)
        add_alert('error', f'Prediction failed for {symbol}: {str(e)}')
        
        logger.error(f"Error in prediction: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Prediction failed',
            'details': str(e)
        }), 500


@app.route('/api/historical/<symbol>')
def get_historical_data(symbol):
    """Get historical data for a symbol"""
    try:
        symbol = symbol.upper()
        period = request.args.get('period', '1y')
        
        # Validate period
        valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max']
        if period not in valid_periods:
            return jsonify({'error': f'Invalid period. Must be one of: {valid_periods}'}), 400
        
        logger.info(f"Fetching historical data for {symbol}, period: {period}")
        
        # Get data
        fetcher = DataFetcher(symbol, period)
        data = fetcher.fetch_data()
        
        # Format response
        response = {
            'symbol': symbol,
            'period': period,
            'data': [
                {
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'open': float(row['open']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'close': float(row['close']),
                    'volume': int(row['volume'])
                }
                for _, row in data.iterrows()
            ],
            'count': len(data),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error getting historical data for {symbol}: {str(e)}")
        return jsonify({
            'error': f'Failed to get historical data for {symbol}',
            'details': str(e)
        }), 400


@app.route('/api/features/<symbol>')
def get_features(symbol):
    """Get engineered features for a symbol"""
    try:
        symbol = symbol.upper()
        logger.info(f"Getting features for {symbol}")
        
        # Get data with features
        data = get_stock_data(symbol, "1y")
        
        # Get feature columns (exclude basic OHLCV and date)
        basic_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
        feature_columns = [col for col in data.columns if col not in basic_columns]
        
        # Get latest features
        latest_features = data[feature_columns].tail(1).to_dict('records')[0]
        
        # Convert numpy types to Python types
        for key, value in latest_features.items():
            if isinstance(value, (np.integer, np.floating)):
                latest_features[key] = float(value)
        
        response = {
            'symbol': symbol,
            'features': latest_features,
            'feature_count': len(feature_columns),
            'feature_names': feature_columns,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error getting features for {symbol}: {str(e)}")
        return jsonify({
            'error': f'Failed to get features for {symbol}',
            'details': str(e)
        }), 400


@app.route('/dashboard/')
def streamlit_dashboard_proxy():
    """Serve a lightweight embedded dashboard page.
    This endpoint simply returns a minimal HTML that embeds the Streamlit app
    if it is running behind a path prefix '/dashboard/'. For a fully managed
    proxy you'd typically configure a reverse proxy (nginx) or run streamlit
    with baseUrlPath and proxy requests here. For local use, this serves the
    integrated dashboard via website/dashboard.html.
    """
    try:
        return send_from_directory('website', 'dashboard.html')
    except Exception as e:
        logger.error(f"Dashboard serve error: {e}")
        return jsonify({'error': 'Dashboard not available'}), 404


@app.route('/api/model-info')
def get_model_info():
    """Get information about the loaded model"""
    try:
        if predictor is None:
            return jsonify({'error': 'Model not loaded'}), 503
        
        info = {
            'model_type': 'LSTM',
            'sequence_length': predictor.sequence_length,
            'target_column': predictor.target_column,
            'scaler_type': predictor.scaler_type,
            'feature_count': len(predictor.feature_columns),
            'feature_columns': predictor.feature_columns,
            'model_loaded': True,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(info)
        
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        return jsonify({
            'error': 'Failed to get model info',
            'details': str(e)
        }), 500


@app.route('/api/download/<symbol>')
def download_data(symbol):
    """Download historical data as CSV"""
    try:
        symbol = symbol.upper()
        period = request.args.get('period', '1y')
        
        logger.info(f"Downloading data for {symbol}")
        
        # Get data
        fetcher = DataFetcher(symbol, period)
        data = fetcher.fetch_data()
        
        # Create filename
        filename = f"{symbol}_historical_data_{period}.csv"
        
        # Save to temporary file
        temp_path = f"data/{filename}"
        data.to_csv(temp_path, index=False)
        
        return send_from_directory('data', filename, as_attachment=True)
        
    except Exception as e:
        logger.error(f"Error downloading data for {symbol}: {str(e)}")
        return jsonify({
            'error': f'Failed to download data for {symbol}',
            'details': str(e)
        }), 400


@app.route('/api/news', methods=['GET'])
def latest_news():
    """Return latest market news (cached) via Google News RSS. Optional q param."""
    try:
        query = request.args.get('q', 'stock market')
        cache_key = f"news:{query}"
        cached_resp = cache.get(cache_key)
        if cached_resp:
            return jsonify(cached_resp)

        rss_url = f"https://news.google.com/rss/search?q={requests.utils.quote(query)}&hl=en-US&gl=US&ceid=US:en"
        r = requests.get(rss_url, timeout=10)
        r.raise_for_status()

        root = ET.fromstring(r.content)
        items = []
        for item in root.findall('.//item'):
            title = item.findtext('title') or ''
            link = item.findtext('link') or ''
            pub_date = item.findtext('pubDate') or ''
            desc = item.findtext('description') or ''
            items.append({'title': title, 'link': link, 'published': pub_date, 'description': desc})

        response = {'query': query, 'count': len(items[:30]), 'items': items[:30]}
        cache.set(cache_key, response, ttl=60*60*12)
        return jsonify(response)
    except Exception as e:
        logger.error(f"News fetch error: {e}")
        return jsonify({'error': 'Failed to fetch news', 'details': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


@app.errorhandler(BadRequest)
def bad_request(error):
    """Handle bad request errors"""
    return jsonify({'error': 'Bad request', 'details': str(error)}), 400


def initialize_app():
    """Initialize the Flask application"""
    try:
        logger.info("Initializing Flask application...")
        
        # Create required directories
        os.makedirs('logs', exist_ok=True)
        os.makedirs('data', exist_ok=True)
        os.makedirs('models', exist_ok=True)
        os.makedirs('cache', exist_ok=True)
        
        # Initialize monitoring
        monitoring_config = {
            'alerts': {
                'notifications': {
                    'enabled': os.environ.get('ALERTS_ENABLED', 'false').lower() == 'true',
                    'email': {
                        'enabled': os.environ.get('EMAIL_ALERTS', 'false').lower() == 'true',
                        'smtp_host': os.environ.get('SMTP_HOST', 'smtp.gmail.com'),
                        'smtp_port': int(os.environ.get('SMTP_PORT', 587)),
                        'username': os.environ.get('EMAIL_USERNAME', ''),
                        'password': os.environ.get('EMAIL_PASSWORD', ''),
                        'from': os.environ.get('EMAIL_FROM', ''),
                        'to': os.environ.get('EMAIL_TO', '')
                    }
                }
            }
        }
        init_monitoring(monitoring_config)
        
        # Load model
        if not load_model():
            logger.warning("Model could not be loaded. Some endpoints will not work.")
            add_alert('warning', 'Model could not be loaded')
        else:
            add_alert('info', 'Model loaded successfully')
        
        logger.info("Flask application initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing application: {str(e)}")
        add_alert('error', f'Application initialization failed: {str(e)}')
        raise



# Initialize immediately to support WSGI servers that don't run __main__
_safe_initialize()

if __name__ == '__main__':
    # Initialize the application
    # _safe_initialize() call is now above to support WSGI deployment too
    
    # Get configuration from environment
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    
    logger.info(f"Starting Flask application on {host}:{port}")
    logger.info(f"Debug mode: {debug}")
    
    # Run the application
    app.run(host=host, port=port, debug=debug)
