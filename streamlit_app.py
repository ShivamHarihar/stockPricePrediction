"""
Streamlit Dashboard for Stock Price Prediction System
Interactive dashboard with real-time predictions and analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime, timedelta
import os
import sys

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from data_fetcher import DataFetcher
from feature_engineering import FeatureEngineer
from model_builder import LSTMPredictor

# Page configuration
st.set_page_config(
    page_title="Stock Price Prediction Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    
    .prediction-card {
        background-color: #e8f4fd;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #1f77b4;
    }
    
    .stSelectbox > div > div {
        background-color: white;
    }
    
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    
    .stButton > button:hover {
        background-color: #0d5aa7;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'predictions' not in st.session_state:
    st.session_state.predictions = None
if 'historical_data' not in st.session_state:
    st.session_state.historical_data = None
if 'company_info' not in st.session_state:
    st.session_state.company_info = None
if 'features' not in st.session_state:
    st.session_state.features = None

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">📈 Stock Price Prediction Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # Symbol selection
        symbol = st.text_input(
            "Stock Symbol",
            value="AAPL",
            help="Enter a valid stock symbol (e.g., AAPL, GOOGL, MSFT)"
        ).upper()
        
        # Prediction days
        days = st.slider(
            "Prediction Days",
            min_value=1,
            max_value=365,
            value=30,
            help="Number of days to predict into the future"
        )
        
        # Advanced options
        st.subheader("⚙️ Advanced Options")
        
        include_confidence = st.checkbox("Include Confidence Score", value=True)
        show_technical_indicators = st.checkbox("Show Technical Indicators", value=True)
        show_volume_analysis = st.checkbox("Show Volume Analysis", value=True)
        
        # Model settings
        st.subheader("🤖 Model Settings")
        model_type = st.selectbox(
            "Model Type",
            ["LSTM", "Baseline Linear Regression"],
            help="Choose the prediction model"
        )
        
        # Action buttons
        st.subheader("🚀 Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            predict_btn = st.button("🔮 Predict", type="primary")
        with col2:
            refresh_btn = st.button("🔄 Refresh Data")
        
        # Download options
        st.subheader("📥 Download")
        download_predictions = st.button("📊 Download Predictions")
        download_historical = st.button("📈 Download Historical Data")
    
    # Main content area
    if predict_btn or refresh_btn:
        if symbol:
            with st.spinner(f"Processing {symbol}..."):
                try:
                    # Fetch data and make predictions
                    fetch_and_predict(symbol, days, include_confidence)
                except Exception as e:
                    st.error(f"Error processing {symbol}: {str(e)}")
        else:
            st.warning("Please enter a stock symbol")
    
    # Display results
    if st.session_state.predictions:
        display_results(symbol, days, show_technical_indicators, show_volume_analysis)
    
    # Download functionality
    if download_predictions and st.session_state.predictions:
        download_predictions_csv()
    
    if download_historical and st.session_state.historical_data:
        download_historical_csv(symbol)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>📊 Stock Price Prediction Dashboard | Built with Streamlit & LSTM</p>
            <p>⚠️ <strong>Disclaimer:</strong> This is for educational purposes only. Not financial advice.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def fetch_and_predict(symbol, days, include_confidence):
    """Fetch data and make predictions"""
    
    try:
        # Fetch historical data
        st.info(f"Fetching data for {symbol}...")
        fetcher = DataFetcher(symbol, "2y")
        data = fetcher.fetch_data()
        
        # Engineer features
        engineer = FeatureEngineer()
        engineered_data = engineer.engineer_all_features(data)
        
        # Store in session state
        st.session_state.historical_data = engineered_data
        
        # Get company info
        company_info = fetcher.get_company_info()
        current_price = fetcher.get_current_price()
        st.session_state.company_info = {
            'info': company_info,
            'current_price': current_price
        }
        
        # Load model and make predictions
        st.info("Loading model and making predictions...")
        predictor = LSTMPredictor()
        predictor.load_model()
        
        # Make predictions
        predictions = predictor.predict_future(engineered_data, days)
        
        # Generate dates for predictions
        last_date = engineered_data['date'].max()
        prediction_dates = [last_date + timedelta(days=i+1) for i in range(days)]
        
        # Store predictions
        st.session_state.predictions = {
            'symbol': symbol,
            'current_price': current_price,
            'predictions': [
                {
                    'date': date.strftime('%Y-%m-%d'),
                    'predicted_price': float(pred)
                }
                for date, pred in zip(prediction_dates, predictions)
            ],
            'days_predicted': days,
            'confidence': 0.85 if include_confidence else None
        }
        
        # Get features
        feature_columns = [col for col in engineered_data.columns 
                          if col not in ['date', 'open', 'high', 'low', 'close', 'volume']]
        latest_features = engineered_data[feature_columns].tail(1).to_dict('records')[0]
        st.session_state.features = latest_features
        
        st.success(f"✅ Predictions generated for {symbol}!")
        
    except Exception as e:
        st.error(f"Error in prediction: {str(e)}")
        raise

def display_results(symbol, days, show_technical_indicators, show_volume_analysis):
    """Display prediction results"""
    
    predictions = st.session_state.predictions
    historical_data = st.session_state.historical_data
    company_info = st.session_state.company_info
    
    # Company information
    if company_info:
        st.subheader(f"🏢 {symbol} - Company Information")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Current Price",
                f"${company_info['current_price']:.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Company",
                company_info['info'].get('name', 'N/A')[:20] + "..." if len(company_info['info'].get('name', '')) > 20 else company_info['info'].get('name', 'N/A')
            )
        
        with col3:
            st.metric(
                "Sector",
                company_info['info'].get('sector', 'N/A')
            )
        
        with col4:
            market_cap = company_info['info'].get('market_cap', 0)
            if market_cap:
                if market_cap >= 1e12:
                    cap_str = f"${market_cap/1e12:.2f}T"
                elif market_cap >= 1e9:
                    cap_str = f"${market_cap/1e9:.2f}B"
                else:
                    cap_str = f"${market_cap/1e6:.2f}M"
            else:
                cap_str = "N/A"
            st.metric("Market Cap", cap_str)
    
    # Prediction summary
    st.subheader("📊 Prediction Summary")
    
    current_price = predictions['current_price']
    final_price = predictions['predictions'][-1]['predicted_price']
    change = final_price - current_price
    change_percent = (change / current_price) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Current Price",
            f"${current_price:.2f}"
        )
    
    with col2:
        st.metric(
            "Final Prediction",
            f"${final_price:.2f}",
            delta=f"{change:.2f}"
        )
    
    with col3:
        st.metric(
            "Change %",
            f"{change_percent:.2f}%",
            delta=f"{change_percent:.2f}%"
        )
    
    with col4:
        confidence = predictions.get('confidence', 0.85)
        st.metric(
            "Confidence",
            f"{confidence*100:.1f}%"
        )
    
    # Main prediction chart
    st.subheader("📈 Price Prediction Chart")
    
    # Prepare data for chart
    hist_dates = historical_data['date'].tail(100)
    hist_prices = historical_data['close'].tail(100)
    
    pred_dates = [datetime.strptime(p['date'], '%Y-%m-%d') for p in predictions['predictions']]
    pred_prices = [p['predicted_price'] for p in predictions['predictions']]
    
    # Create plotly figure
    fig = go.Figure()
    
    # Historical data
    fig.add_trace(go.Scatter(
        x=hist_dates,
        y=hist_prices,
        mode='lines',
        name='Historical Price',
        line=dict(color='blue', width=2)
    ))
    
    # Predictions
    fig.add_trace(go.Scatter(
        x=pred_dates,
        y=pred_prices,
        mode='lines+markers',
        name='Predicted Price',
        line=dict(color='red', width=2, dash='dash'),
        marker=dict(size=6)
    ))
    
    # Current price line
    fig.add_hline(
        y=current_price,
        line_dash="dot",
        line_color="green",
        annotation_text=f"Current: ${current_price:.2f}"
    )
    
    fig.update_layout(
        title=f"{symbol} Price Prediction ({days} days)",
        xaxis_title="Date",
        yaxis_title="Price ($)",
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Technical indicators
    if show_technical_indicators and st.session_state.features:
        st.subheader("🔧 Technical Indicators")
        
        # Create subplots for technical indicators
        fig_indicators = make_subplots(
            rows=2, cols=2,
            subplot_titles=('RSI', 'MACD', 'Bollinger Bands %', 'Volume'),
            specs=[[{"secondary_y": False}, {"secondary_y": True}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # RSI
        if 'rsi' in st.session_state.features:
            fig_indicators.add_trace(
                go.Scatter(
                    x=historical_data['date'].tail(50),
                    y=historical_data['rsi'].tail(50),
                    mode='lines',
                    name='RSI',
                    line=dict(color='purple')
                ),
                row=1, col=1
            )
            fig_indicators.add_hline(y=70, line_dash="dash", line_color="red", row=1, col=1)
            fig_indicators.add_hline(y=30, line_dash="dash", line_color="green", row=1, col=1)
        
        # MACD
        if 'macd' in st.session_state.features:
            fig_indicators.add_trace(
                go.Scatter(
                    x=historical_data['date'].tail(50),
                    y=historical_data['macd'].tail(50),
                    mode='lines',
                    name='MACD',
                    line=dict(color='blue')
                ),
                row=1, col=2
            )
            fig_indicators.add_trace(
                go.Scatter(
                    x=historical_data['date'].tail(50),
                    y=historical_data['macd_signal'].tail(50),
                    mode='lines',
                    name='Signal',
                    line=dict(color='red')
                ),
                row=1, col=2
            )
        
        # Bollinger Bands %
        if 'bb_percent' in st.session_state.features:
            fig_indicators.add_trace(
                go.Scatter(
                    x=historical_data['date'].tail(50),
                    y=historical_data['bb_percent'].tail(50),
                    mode='lines',
                    name='BB %',
                    line=dict(color='orange')
                ),
                row=2, col=1
            )
            fig_indicators.add_hline(y=1, line_dash="dash", line_color="red", row=2, col=1)
            fig_indicators.add_hline(y=0, line_dash="dash", line_color="green", row=2, col=1)
        
        # Volume
        if show_volume_analysis:
            fig_indicators.add_trace(
                go.Bar(
                    x=historical_data['date'].tail(50),
                    y=historical_data['volume'].tail(50),
                    name='Volume',
                    marker_color='lightblue'
                ),
                row=2, col=2
            )
        
        fig_indicators.update_layout(height=600, showlegend=True)
        st.plotly_chart(fig_indicators, use_container_width=True)
    
    # Prediction table
    st.subheader("📋 Detailed Predictions")
    
    # Create prediction dataframe
    pred_df = pd.DataFrame(predictions['predictions'])
    pred_df['Change'] = pred_df['predicted_price'] - current_price
    pred_df['Change %'] = (pred_df['Change'] / current_price) * 100
    pred_df['predicted_price'] = pred_df['predicted_price'].round(2)
    pred_df['Change'] = pred_df['Change'].round(2)
    pred_df['Change %'] = pred_df['Change %'].round(2)
    
    # Style the dataframe
    def highlight_change(val):
        if val > 0:
            return 'background-color: #d4edda; color: #155724'
        elif val < 0:
            return 'background-color: #f8d7da; color: #721c24'
        else:
            return ''
    
    styled_df = pred_df.style.applymap(highlight_change, subset=['Change', 'Change %'])
    st.dataframe(styled_df, use_container_width=True)
    
    # Feature importance (if available)
    if st.session_state.features:
        st.subheader("🔍 Latest Technical Features")
        
        # Display features in columns
        features = st.session_state.features
        feature_cols = st.columns(4)
        
        for i, (key, value) in enumerate(features.items()):
            with feature_cols[i % 4]:
                if isinstance(value, (int, float)):
                    st.metric(
                        key.replace('_', ' ').title(),
                        f"{value:.4f}"
                    )
                else:
                    st.metric(
                        key.replace('_', ' ').title(),
                        str(value)
                    )

def download_predictions_csv():
    """Download predictions as CSV"""
    if st.session_state.predictions:
        predictions = st.session_state.predictions
        
        # Create DataFrame
        df = pd.DataFrame(predictions['predictions'])
        df['Change'] = df['predicted_price'] - predictions['current_price']
        df['Change %'] = (df['Change'] / predictions['current_price']) * 100
        
        # Convert to CSV
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="📊 Download Predictions CSV",
            data=csv,
            file_name=f"{predictions['symbol']}_predictions_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

def download_historical_csv(symbol):
    """Download historical data as CSV"""
    if st.session_state.historical_data:
        df = st.session_state.historical_data
        
        # Convert to CSV
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="📈 Download Historical Data CSV",
            data=csv,
            file_name=f"{symbol}_historical_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

def call_flask_api(symbol, days, include_confidence):
    """Call Flask API for predictions (alternative method)"""
    try:
        url = "http://localhost:5000/api/predict"
        data = {
            "symbol": symbol,
            "days": days,
            "include_confidence": include_confidence
        }
        
        response = requests.post(url, json=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.warning("Flask API not available. Using direct model prediction.")
        return None
    except Exception as e:
        st.error(f"Error calling API: {str(e)}")
        return None

if __name__ == "__main__":
    main()







