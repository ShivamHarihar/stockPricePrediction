"""
Model Builder Module for Stock Price Prediction
Implements LSTM model with hyperparameter tuning and evaluation
"""

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pickle
import logging
import os
from typing import Tuple, Dict, List, Optional
import joblib
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)


class LSTMPredictor:
    """
    LSTM-based stock price predictor with hyperparameter tuning
    """
    
    def __init__(self, sequence_length: int = 60, 
                 target_column: str = 'close',
                 scaler_type: str = 'minmax'):
        """
        Initialize the LSTM predictor
        
        Args:
            sequence_length (int): Length of input sequences for LSTM
            target_column (str): Target column to predict
            scaler_type (str): Type of scaler ('minmax' or 'standard')
        """
        self.sequence_length = sequence_length
        self.target_column = target_column
        self.scaler_type = scaler_type
        self.model = None
        self.scaler = None
        self.feature_scaler = None
        self.feature_columns = []
        self.training_history = None
        self.baseline_model = None
        
    def create_sequences(self, data: np.ndarray, target: np.ndarray = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM input
        
        Args:
            data (np.ndarray): Input features
            target (np.ndarray): Target values
            
        Returns:
            Tuple[np.ndarray, np.ndarray]: X and y sequences
        """
        try:
            X, y = [], []
            
            for i in range(self.sequence_length, len(data)):
                X.append(data[i-self.sequence_length:i])
                if target is not None:
                    y.append(target[i])
            
            return np.array(X), np.array(y)
            
        except Exception as e:
            logger.error(f"Error creating sequences: {str(e)}")
            raise
    
    def prepare_data(self, data: pd.DataFrame, 
                    feature_columns: List[str] = None) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare data for LSTM training
        
        Args:
            data (pd.DataFrame): Input dataframe
            feature_columns (List[str]): List of feature columns to use
            
        Returns:
            Tuple: X_train, X_test, y_train, y_test
        """
        try:
            logger.info("Preparing data for LSTM training")
            
            # Select features
            if feature_columns is None:
                # Use all numeric columns except date and target
                numeric_columns = data.select_dtypes(include=[np.number]).columns.tolist()
                feature_columns = [col for col in numeric_columns 
                                 if col not in ['date', self.target_column]]
            
            self.feature_columns = feature_columns
            
            # Extract features and target
            X = data[feature_columns].values
            y = data[self.target_column].values
            
            # Split data (80/20)
            split_index = int(len(X) * 0.8)
            X_train, X_test = X[:split_index], X[split_index:]
            y_train, y_test = y[:split_index], y[split_index:]
            
            # Scale features
            if self.scaler_type == 'minmax':
                self.feature_scaler = MinMaxScaler()
            else:
                self.feature_scaler = StandardScaler()
            
            X_train_scaled = self.feature_scaler.fit_transform(X_train)
            X_test_scaled = self.feature_scaler.transform(X_test)
            
            # Scale target
            self.scaler = MinMaxScaler()
            y_train_scaled = self.scaler.fit_transform(y_train.reshape(-1, 1)).flatten()
            y_test_scaled = self.scaler.transform(y_test.reshape(-1, 1)).flatten()
            
            # Create sequences
            X_train_seq, y_train_seq = self.create_sequences(X_train_scaled, y_train_scaled)
            X_test_seq, y_test_seq = self.create_sequences(X_test_scaled, y_test_scaled)
            
            logger.info(f"Data prepared: X_train shape: {X_train_seq.shape}, "
                       f"X_test shape: {X_test_seq.shape}")
            
            return X_train_seq, X_test_seq, y_train_seq, y_test_seq
            
        except Exception as e:
            logger.error(f"Error preparing data: {str(e)}")
            raise
    
    def build_lstm_model(self, input_shape: Tuple[int, int], 
                        lstm_units: int = 100,
                        dropout_rate: float = 0.2,
                        learning_rate: float = 0.001) -> Sequential:
        """
        Build LSTM model architecture
        
        Args:
            input_shape (Tuple[int, int]): Input shape (sequence_length, n_features)
            lstm_units (int): Number of LSTM units
            dropout_rate (float): Dropout rate
            learning_rate (float): Learning rate
            
        Returns:
            Sequential: Compiled LSTM model
        """
        try:
            logger.info(f"Building LSTM model with units={lstm_units}, "
                       f"dropout={dropout_rate}, lr={learning_rate}")
            
            model = Sequential([
                # First LSTM layer
                LSTM(lstm_units, return_sequences=True, input_shape=input_shape),
                BatchNormalization(),
                Dropout(dropout_rate),
                
                # Second LSTM layer
                LSTM(lstm_units // 2, return_sequences=True),
                BatchNormalization(),
                Dropout(dropout_rate),
                
                # Third LSTM layer
                LSTM(lstm_units // 4, return_sequences=False),
                BatchNormalization(),
                Dropout(dropout_rate),
                
                # Dense layers
                Dense(50, activation='relu'),
                Dropout(dropout_rate),
                Dense(25, activation='relu'),
                Dropout(dropout_rate),
                
                # Output layer
                Dense(1, activation='linear')
            ])
            
            # Compile model
            optimizer = Adam(learning_rate=learning_rate)
            model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])
            
            logger.info("LSTM model built successfully")
            return model
            
        except Exception as e:
            logger.error(f"Error building LSTM model: {str(e)}")
            raise
    
    def train_model(self, X_train: np.ndarray, y_train: np.ndarray,
                   X_val: np.ndarray = None, y_val: np.ndarray = None,
                   epochs: int = 100, batch_size: int = 32,
                   verbose: int = 1) -> Dict:
        """
        Train the LSTM model
        
        Args:
            X_train (np.ndarray): Training features
            y_train (np.ndarray): Training targets
            X_val (np.ndarray): Validation features
            y_val (np.ndarray): Validation targets
            epochs (int): Number of training epochs
            batch_size (int): Batch size
            verbose (int): Verbosity level
            
        Returns:
            Dict: Training history
        """
        try:
            logger.info(f"Training LSTM model for {epochs} epochs")
            
            # Build model
            input_shape = (X_train.shape[1], X_train.shape[2])
            self.model = self.build_lstm_model(input_shape)
            
            # Callbacks
            callbacks = [
                EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
                ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-7),
                ModelCheckpoint('models/best_lstm_model.h5', 
                              monitor='val_loss', save_best_only=True, verbose=1)
            ]
            
            # Train model
            if X_val is not None and y_val is not None:
                validation_data = (X_val, y_val)
            else:
                validation_data = None
            
            self.training_history = self.model.fit(
                X_train, y_train,
                validation_data=validation_data,
                epochs=epochs,
                batch_size=batch_size,
                callbacks=callbacks,
                verbose=verbose
            )
            
            logger.info("LSTM model training completed")
            return self.training_history.history
            
        except Exception as e:
            logger.error(f"Error training LSTM model: {str(e)}")
            raise
    
    def hyperparameter_tuning(self, X_train: np.ndarray, y_train: np.ndarray,
                             param_grid: Dict = None) -> Dict:
        """
        Perform hyperparameter tuning using grid search
        
        Args:
            X_train (np.ndarray): Training features
            y_train (np.ndarray): Training targets
            param_grid (Dict): Parameter grid for tuning
            
        Returns:
            Dict: Best parameters and scores
        """
        try:
            logger.info("Starting hyperparameter tuning")
            
            if param_grid is None:
                param_grid = {
                    'lstm_units': [50, 100, 150],
                    'dropout_rate': [0.2, 0.3, 0.4],
                    'learning_rate': [0.001, 0.01, 0.1]
                }
            
            best_score = float('inf')
            best_params = {}
            results = []
            
            # Manual grid search (since Keras models don't work directly with sklearn GridSearchCV)
            for lstm_units in param_grid['lstm_units']:
                for dropout_rate in param_grid['dropout_rate']:
                    for learning_rate in param_grid['learning_rate']:
                        logger.info(f"Testing: units={lstm_units}, "
                                   f"dropout={dropout_rate}, lr={learning_rate}")
                        
                        # Build and train model
                        input_shape = (X_train.shape[1], X_train.shape[2])
                        model = self.build_lstm_model(input_shape, lstm_units, 
                                                    dropout_rate, learning_rate)
                        
                        # Train with early stopping
                        history = model.fit(
                            X_train, y_train,
                            validation_split=0.2,
                            epochs=50,
                            batch_size=32,
                            callbacks=[EarlyStopping(patience=5, restore_best_weights=True)],
                            verbose=0
                        )
                        
                        # Get validation loss
                        val_loss = min(history.history['val_loss'])
                        
                        results.append({
                            'lstm_units': lstm_units,
                            'dropout_rate': dropout_rate,
                            'learning_rate': learning_rate,
                            'val_loss': val_loss
                        })
                        
                        if val_loss < best_score:
                            best_score = val_loss
                            best_params = {
                                'lstm_units': lstm_units,
                                'dropout_rate': dropout_rate,
                                'learning_rate': learning_rate
                            }
                        
                        # Clear memory
                        del model
                        tf.keras.backend.clear_session()
            
            logger.info(f"Hyperparameter tuning completed. Best params: {best_params}")
            return {
                'best_params': best_params,
                'best_score': best_score,
                'all_results': results
            }
            
        except Exception as e:
            logger.error(f"Error in hyperparameter tuning: {str(e)}")
            raise
    
    def train_baseline_model(self, X_train: np.ndarray, y_train: np.ndarray) -> LinearRegression:
        """
        Train a baseline linear regression model
        
        Args:
            X_train (np.ndarray): Training features
            y_train (np.ndarray): Training targets
            
        Returns:
            LinearRegression: Trained baseline model
        """
        try:
            logger.info("Training baseline linear regression model")
            
            # Reshape data for linear regression (flatten sequences)
            X_train_flat = X_train.reshape(X_train.shape[0], -1)
            
            self.baseline_model = LinearRegression()
            self.baseline_model.fit(X_train_flat, y_train)
            
            logger.info("Baseline model training completed")
            return self.baseline_model
            
        except Exception as e:
            logger.error(f"Error training baseline model: {str(e)}")
            raise
    
    def evaluate_model(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Evaluate the trained model
        
        Args:
            X_test (np.ndarray): Test features
            y_test (np.ndarray): Test targets
            
        Returns:
            Dict: Evaluation metrics
        """
        try:
            logger.info("Evaluating model performance")
            
            # LSTM predictions
            y_pred_lstm = self.model.predict(X_test)
            y_pred_lstm = self.scaler.inverse_transform(y_pred_lstm.reshape(-1, 1)).flatten()
            y_test_actual = self.scaler.inverse_transform(y_test.reshape(-1, 1)).flatten()
            
            # Calculate metrics
            mse_lstm = mean_squared_error(y_test_actual, y_pred_lstm)
            rmse_lstm = np.sqrt(mse_lstm)
            mae_lstm = mean_absolute_error(y_test_actual, y_pred_lstm)
            r2_lstm = r2_score(y_test_actual, y_pred_lstm)
            
            metrics = {
                'lstm': {
                    'mse': mse_lstm,
                    'rmse': rmse_lstm,
                    'mae': mae_lstm,
                    'r2': r2_lstm
                }
            }
            
            # Baseline model evaluation
            if self.baseline_model is not None:
                X_test_flat = X_test.reshape(X_test.shape[0], -1)
                y_pred_baseline = self.baseline_model.predict(X_test_flat)
                y_pred_baseline = self.scaler.inverse_transform(y_pred_baseline.reshape(-1, 1)).flatten()
                
                mse_baseline = mean_squared_error(y_test_actual, y_pred_baseline)
                rmse_baseline = np.sqrt(mse_baseline)
                mae_baseline = mean_absolute_error(y_test_actual, y_pred_baseline)
                r2_baseline = r2_score(y_test_actual, y_pred_baseline)
                
                metrics['baseline'] = {
                    'mse': mse_baseline,
                    'rmse': rmse_baseline,
                    'mae': mae_baseline,
                    'r2': r2_baseline
                }
            
            logger.info(f"Model evaluation completed. LSTM RMSE: {rmse_lstm:.4f}")
            return metrics
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            raise
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions using the trained model
        
        Args:
            X (np.ndarray): Input features
            
        Returns:
            np.ndarray: Predictions
        """
        try:
            if self.model is None:
                raise ValueError("Model not trained yet")
            
            predictions = self.model.predict(X)
            predictions = self.scaler.inverse_transform(predictions.reshape(-1, 1)).flatten()
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error making predictions: {str(e)}")
            raise
    
    def predict_future(self, data: pd.DataFrame, days: int = 30) -> np.ndarray:
        """
        Predict future stock prices
        
        Args:
            data (pd.DataFrame): Recent historical data
            days (int): Number of days to predict
            
        Returns:
            np.ndarray: Future predictions
        """
        try:
            logger.info(f"Predicting {days} days into the future")
            
            if self.model is None or self.feature_scaler is None:
                raise ValueError("Model not trained yet")
            
            # Prepare recent data
            recent_data = data[self.feature_columns].values
            recent_data_scaled = self.feature_scaler.transform(recent_data)
            
            # Get the last sequence
            last_sequence = recent_data_scaled[-self.sequence_length:].reshape(1, self.sequence_length, -1)
            
            predictions = []
            current_sequence = last_sequence.copy()
            
            for _ in range(days):
                # Predict next value
                next_pred = self.model.predict(current_sequence, verbose=0)
                predictions.append(next_pred[0, 0])
                
                # Update sequence (shift and add prediction)
                # For simplicity, we'll use the prediction as the next close price
                # In a more sophisticated approach, you'd predict all features
                new_row = current_sequence[0, -1, :].copy()
                new_row[0] = next_pred[0, 0]  # Assuming close price is first feature
                
                current_sequence = np.roll(current_sequence, -1, axis=1)
                current_sequence[0, -1, :] = new_row
            
            # Inverse transform predictions
            predictions = np.array(predictions).reshape(-1, 1)
            predictions = self.scaler.inverse_transform(predictions).flatten()
            
            logger.info("Future predictions completed")
            return predictions
            
        except Exception as e:
            logger.error(f"Error predicting future: {str(e)}")
            raise
    
    def save_model(self, model_path: str = "models/lstm_model.h5",
                  scaler_path: str = "models/scaler.pkl",
                  feature_scaler_path: str = "models/feature_scaler.pkl"):
        """
        Save the trained model and scalers
        
        Args:
            model_path (str): Path to save the model
            scaler_path (str): Path to save the target scaler
            feature_scaler_path (str): Path to save the feature scaler
        """
        try:
            logger.info("Saving model and scalers")
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            
            # Save model
            if self.model is not None:
                self.model.save(model_path)
                logger.info(f"Model saved to {model_path}")
            
            # Save scalers
            if self.scaler is not None:
                with open(scaler_path, 'wb') as f:
                    pickle.dump(self.scaler, f)
                logger.info(f"Target scaler saved to {scaler_path}")
            
            if self.feature_scaler is not None:
                with open(feature_scaler_path, 'wb') as f:
                    pickle.dump(self.feature_scaler, f)
                logger.info(f"Feature scaler saved to {feature_scaler_path}")
            
            # Save model metadata
            metadata = {
                'sequence_length': self.sequence_length,
                'target_column': self.target_column,
                'feature_columns': self.feature_columns,
                'scaler_type': self.scaler_type,
                'timestamp': datetime.now().isoformat()
            }
            
            with open('models/model_metadata.pkl', 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info("Model and scalers saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise
    
    def load_model(self, model_path: str = "models/lstm_model.h5",
                  scaler_path: str = "models/scaler.pkl",
                  feature_scaler_path: str = "models/feature_scaler.pkl"):
        """
        Load the trained model and scalers
        
        Args:
            model_path (str): Path to load the model from
            scaler_path (str): Path to load the target scaler from
            feature_scaler_path (str): Path to load the feature scaler from
        """
        try:
            logger.info("Loading model and scalers")
            
            # Load model; prefer compile=False to avoid missing custom objects
            if os.path.exists(model_path):
                try:
                    self.model = tf.keras.models.load_model(model_path, compile=False)
                    logger.info(f"Model loaded from {model_path} (compile=False)")
                except Exception as e:
                    logger.warning(f"Model load without compile failed: {e}; retrying with custom_objects")
                    custom_objects = {
                        'mse': tf.keras.metrics.MeanSquaredError(),
                        'mae': tf.keras.metrics.MeanAbsoluteError(),
                        'mean_squared_error': tf.keras.metrics.MeanSquaredError(),
                        'mean_absolute_error': tf.keras.metrics.MeanAbsoluteError()
                    }
                    self.model = tf.keras.models.load_model(model_path, custom_objects=custom_objects)
                    logger.info(f"Model loaded from {model_path}")
            
            # Load scalers
            if os.path.exists(scaler_path):
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info(f"Target scaler loaded from {scaler_path}")
            
            if os.path.exists(feature_scaler_path):
                with open(feature_scaler_path, 'rb') as f:
                    self.feature_scaler = pickle.load(f)
                logger.info(f"Feature scaler loaded from {feature_scaler_path}")
            
            # Load metadata
            if os.path.exists('models/model_metadata.pkl'):
                with open('models/model_metadata.pkl', 'rb') as f:
                    metadata = pickle.load(f)
                self.sequence_length = metadata['sequence_length']
                self.target_column = metadata['target_column']
                self.feature_columns = metadata['feature_columns']
                self.scaler_type = metadata['scaler_type']
                logger.info("Model metadata loaded")
            
            # Verify everything was loaded
            if self.model is None:
                raise ValueError(f"Model file not found at {model_path}")
            
            if self.scaler is None:
                # Try to look for scaler in the same directory as model if not found
                alt_scaler_path = os.path.join(os.path.dirname(model_path), "scaler.pkl")
                if os.path.exists(alt_scaler_path):
                     with open(alt_scaler_path, 'rb') as f:
                        self.scaler = pickle.load(f)
                     logger.info(f"Target scaler loaded from {alt_scaler_path}")
                else:
                    logger.warning(f"Target scaler not found at {scaler_path}")
            
            if self.feature_scaler is None:
                 # Try to look for feature scaler in the same directory
                alt_fs_path = os.path.join(os.path.dirname(model_path), "feature_scaler.pkl")
                if os.path.exists(alt_fs_path):
                     with open(alt_fs_path, 'rb') as f:
                        self.feature_scaler = pickle.load(f)
                     logger.info(f"Feature scaler loaded from {alt_fs_path}")
                else:
                    logger.warning(f"Feature scaler not found at {feature_scaler_path}")

            if self.model is None or self.scaler is None:
                 raise ValueError("Model or scaler failed to load")

            logger.info("Model and scalers loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            # Reset state on failure
            self.model = None
            self.scaler = None
            self.feature_scaler = None
            raise


def train_stock_predictor(data: pd.DataFrame, 
                         feature_columns: List[str] = None,
                         sequence_length: int = 60,
                         tune_hyperparameters: bool = True) -> LSTMPredictor:
    """
    Convenience function to train a complete stock predictor
    
    Args:
        data (pd.DataFrame): Input dataframe with features
        feature_columns (List[str]): List of feature columns
        sequence_length (int): Sequence length for LSTM
        tune_hyperparameters (bool): Whether to perform hyperparameter tuning
        
    Returns:
        LSTMPredictor: Trained predictor
    """
    try:
        logger.info("Starting complete stock predictor training")
        
        # Initialize predictor
        predictor = LSTMPredictor(sequence_length=sequence_length)
        
        # Prepare data
        X_train, X_test, y_train, y_test = predictor.prepare_data(data, feature_columns)
        
        # Train baseline model
        predictor.train_baseline_model(X_train, y_train)
        
        # Hyperparameter tuning
        if tune_hyperparameters:
            tuning_results = predictor.hyperparameter_tuning(X_train, y_train)
            best_params = tuning_results['best_params']
            logger.info(f"Best parameters: {best_params}")
        else:
            best_params = {'lstm_units': 100, 'dropout_rate': 0.2, 'learning_rate': 0.001}
        
        # Train final model with best parameters
        input_shape = (X_train.shape[1], X_train.shape[2])
        predictor.model = predictor.build_lstm_model(
            input_shape, 
            best_params['lstm_units'],
            best_params['dropout_rate'],
            best_params['learning_rate']
        )
        
        # Train model
        predictor.train_model(X_train, y_train, epochs=100)
        
        # Evaluate model
        metrics = predictor.evaluate_model(X_test, y_test)
        logger.info(f"Final model metrics: {metrics}")
        
        # Save model
        predictor.save_model()
        
        logger.info("Stock predictor training completed successfully")
        return predictor
        
    except Exception as e:
        logger.error(f"Error in complete training: {str(e)}")
        raise


if __name__ == "__main__":
    # Example usage
    from data_fetcher import fetch_stock_data
    from feature_engineering import engineer_features
    
    try:
        # Fetch and engineer data
        data = fetch_stock_data("AAPL", "2y", save=False)
        engineered_data, features = engineer_features(data)
        
        # Train predictor
        predictor = train_stock_predictor(engineered_data, features, tune_hyperparameters=False)
        
        # Make future predictions
        future_predictions = predictor.predict_future(engineered_data.tail(100), days=30)
        print(f"Future predictions: {future_predictions[:5]}")
        
    except Exception as e:
        print(f"Error: {e}")
