"""
Main Training Script for Stock Price Prediction Model
This script orchestrates the complete training pipeline
"""

import os
import sys
import logging
import pandas as pd
import numpy as np
from datetime import datetime
import argparse

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from data_fetcher import DataFetcher
from feature_engineering import FeatureEngineer
from model_builder import LSTMPredictor, train_stock_predictor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train Stock Price Prediction Model')
    parser.add_argument('--symbol', type=str, default='AAPL', help='Stock symbol to train on')
    parser.add_argument('--period', type=str, default='5y', help='Time period for data')
    parser.add_argument('--sequence_length', type=int, default=60, help='LSTM sequence length')
    parser.add_argument('--tune_hyperparams', action='store_true', help='Perform hyperparameter tuning')
    parser.add_argument('--skip_data_fetch', action='store_true', help='Skip data fetching if data exists')
    
    args = parser.parse_args()
    
    try:
        logger.info("="*60)
        logger.info("STOCK PRICE PREDICTION MODEL TRAINING")
        logger.info("="*60)
        logger.info(f"Symbol: {args.symbol}")
        logger.info(f"Period: {args.period}")
        logger.info(f"Sequence Length: {args.sequence_length}")
        logger.info(f"Hyperparameter Tuning: {args.tune_hyperparams}")
        logger.info("="*60)
        
        # Step 1: Fetch Data
        logger.info("Step 1: Fetching stock data...")
        data_file = f"data/{args.symbol}_historical_data.csv"
        
        if args.skip_data_fetch and os.path.exists(data_file):
            logger.info(f"Loading existing data from {data_file}")
            fetcher = DataFetcher(args.symbol, args.period)
            data = fetcher.load_data(data_file)
        else:
            logger.info(f"Fetching new data for {args.symbol}")
            fetcher = DataFetcher(args.symbol, args.period)
            data = fetcher.fetch_data()
            
            # Validate data
            if not fetcher.validate_data(data):
                raise ValueError("Data validation failed")
            
            # Save data
            fetcher.save_data(data, data_file)
        
        logger.info(f"Data fetched successfully: {len(data)} records")
        logger.info(f"Date range: {data['date'].min()} to {data['date'].max()}")
        
        # Step 2: Feature Engineering
        logger.info("Step 2: Engineering features...")
        engineer = FeatureEngineer()
        engineered_data = engineer.engineer_all_features(data)
        feature_columns = engineer.get_feature_columns()
        
        logger.info(f"Features engineered: {len(feature_columns)} features")
        logger.info(f"Final dataset shape: {engineered_data.shape}")
        
        # Step 3: Train Model
        logger.info("Step 3: Training LSTM model...")
        predictor = train_stock_predictor(
            engineered_data,
            feature_columns,
            args.sequence_length,
            args.tune_hyperparams
        )
        
        # Step 4: Generate Training Report
        logger.info("Step 4: Generating training report...")
        generate_training_report(predictor, args.symbol, engineered_data)
        
        logger.info("="*60)
        logger.info("TRAINING COMPLETED SUCCESSFULLY!")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise


def generate_training_report(predictor: LSTMPredictor, symbol: str, data: pd.DataFrame):
    """
    Generate a comprehensive training report
    
    Args:
        predictor (LSTMPredictor): Trained predictor
        symbol (str): Stock symbol
        data (pd.DataFrame): Training data
    """
    try:
        logger.info("Generating training report...")
        
        # Create reports directory
        os.makedirs('reports', exist_ok=True)
        
        # Generate report content
        report_content = f"""
# Stock Price Prediction Model Training Report

## Model Information
- **Symbol**: {symbol}
- **Training Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **Sequence Length**: {predictor.sequence_length}
- **Target Column**: {predictor.target_column}
- **Scaler Type**: {predictor.scaler_type}

## Dataset Information
- **Total Records**: {len(data)}
- **Date Range**: {data['date'].min()} to {data['date'].max()}
- **Features Used**: {len(predictor.feature_columns)}
- **Feature List**: {', '.join(predictor.feature_columns[:10])}{'...' if len(predictor.feature_columns) > 10 else ''}

## Model Architecture
- **Model Type**: LSTM (Long Short-Term Memory)
- **Layers**: 3 LSTM layers + Dense layers
- **Activation**: ReLU (hidden), Linear (output)
- **Optimizer**: Adam
- **Loss Function**: Mean Squared Error

## Training Configuration
- **Train/Test Split**: 80/20
- **Validation Split**: 20% of training data
- **Early Stopping**: Patience = 10 epochs
- **Learning Rate Reduction**: Factor = 0.5, Patience = 5
- **Batch Size**: 32
- **Max Epochs**: 100

## Model Performance
"""
        
        # Add performance metrics if available
        if hasattr(predictor, 'training_history') and predictor.training_history:
            final_loss = predictor.training_history.history['loss'][-1]
            final_val_loss = predictor.training_history.history['val_loss'][-1]
            
            report_content += f"""
- **Final Training Loss**: {final_loss:.6f}
- **Final Validation Loss**: {final_val_loss:.6f}
- **Training Epochs**: {len(predictor.training_history.history['loss'])}
"""
        
        report_content += f"""

## Files Generated
- **Model**: models/lstm_model.h5
- **Target Scaler**: models/scaler.pkl
- **Feature Scaler**: models/feature_scaler.pkl
- **Model Metadata**: models/model_metadata.pkl
- **Training Data**: data/{symbol}_historical_data.csv

## Next Steps
1. Test the model using the Flask API
2. Deploy the model using the Streamlit dashboard
3. Monitor model performance and retrain as needed
4. Consider adding more features or adjusting hyperparameters

## Usage Examples

### Python API
```python
from utils.model_builder import LSTMPredictor

# Load trained model
predictor = LSTMPredictor()
predictor.load_model()

# Make predictions
predictions = predictor.predict_future(data, days=30)
```

### Flask API
```bash
# Start Flask server
python app.py

# Make prediction request
curl -X POST http://localhost:5000/predict \\
  -H "Content-Type: application/json" \\
  -d '{{"symbol": "{symbol}", "days": 30}}'
```

### Streamlit Dashboard
```bash
# Start Streamlit dashboard
streamlit run streamlit_app.py
```

---
*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        # Save report
        report_file = f'reports/training_report_{symbol}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        with open(report_file, 'w') as f:
            f.write(report_content)
        
        logger.info(f"Training report saved to {report_file}")
        
        # Also save a summary to logs
        logger.info("TRAINING SUMMARY:")
        logger.info(f"  - Symbol: {symbol}")
        logger.info(f"  - Records: {len(data)}")
        logger.info(f"  - Features: {len(predictor.feature_columns)}")
        logger.info(f"  - Model saved to: models/lstm_model.h5")
        logger.info(f"  - Report saved to: {report_file}")
        
    except Exception as e:
        logger.error(f"Error generating training report: {str(e)}")


def validate_environment():
    """Validate that the environment is set up correctly"""
    try:
        logger.info("Validating environment...")
        
        # Check required directories
        required_dirs = ['data', 'models', 'logs', 'utils']
        for dir_name in required_dirs:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)
                logger.info(f"Created directory: {dir_name}")
        
        # Check required files
        required_files = [
            'utils/data_fetcher.py',
            'utils/feature_engineering.py',
            'utils/model_builder.py'
        ]
        
        for file_path in required_files:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Required file not found: {file_path}")
        
        logger.info("Environment validation passed")
        
    except Exception as e:
        logger.error(f"Environment validation failed: {str(e)}")
        raise


if __name__ == "__main__":
    # Validate environment first
    validate_environment()
    
    # Run main training
    main()







