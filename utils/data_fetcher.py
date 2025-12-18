"""
Data Fetcher Module for Stock Price Prediction
Handles fetching historical stock data from Yahoo Finance
"""

import yfinance as yf
import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataFetcher:
    """
    A class to fetch and manage stock data from Yahoo Finance
    """
    
    def __init__(self, symbol: str = "AAPL", period: str = "5y"):
        """
        Initialize the DataFetcher
        
        Args:
            symbol (str): Stock symbol (default: AAPL)
            period (str): Time period for data (default: 5y)
        """
        self.symbol = symbol.upper()
        self.period = period
        self.ticker = yf.Ticker(self.symbol)
        
    def fetch_data(self) -> pd.DataFrame:
        """
        Fetch historical stock data
        
        Returns:
            pd.DataFrame: Historical stock data with OHLCV columns
        """
        try:
            logger.info(f"Fetching data for {self.symbol} for period {self.period}")
            
            # Fetch historical data
            data = self.ticker.history(period=self.period)
            
            if data.empty:
                raise ValueError(f"No data found for symbol {self.symbol}")
            
            # Reset index to make Date a column
            data = data.reset_index()
            
            # Rename columns to lowercase for consistency
            data.columns = [col.lower() for col in data.columns]
            
            # Add symbol column
            data['symbol'] = self.symbol
            
            # Add date-based features
            data = self._add_date_features(data)
            
            logger.info(f"Successfully fetched {len(data)} records for {self.symbol}")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {self.symbol}: {str(e)}")
            raise
    
    def _add_date_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Add date-based features to the dataset
        
        Args:
            data (pd.DataFrame): Input dataframe with date column
            
        Returns:
            pd.DataFrame: Dataframe with additional date features
        """
        try:
            # Ensure date column is datetime
            if 'date' in data.columns:
                data['date'] = pd.to_datetime(data['date'])
            else:
                data['date'] = pd.to_datetime(data.index)
            
            # Add date features
            data['year'] = data['date'].dt.year
            data['month'] = data['date'].dt.month
            data['day'] = data['date'].dt.day
            data['day_of_week'] = data['date'].dt.dayofweek
            data['quarter'] = data['date'].dt.quarter
            data['is_month_end'] = data['date'].dt.is_month_end
            data['is_quarter_end'] = data['date'].dt.is_quarter_end
            
            return data
            
        except Exception as e:
            logger.error(f"Error adding date features: {str(e)}")
            return data
    
    def get_company_info(self) -> dict:
        """
        Get company information
        
        Returns:
            dict: Company information
        """
        try:
            info = self.ticker.info
            return {
                'name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'employees': info.get('fullTimeEmployees', 'N/A'),
                'website': info.get('website', 'N/A'),
                'description': info.get('longBusinessSummary', 'N/A')
            }
        except Exception as e:
            logger.error(f"Error fetching company info: {str(e)}")
            return {}
    
    def get_current_price(self) -> float:
        """
        Get current stock price
        
        Returns:
            float: Current stock price
        """
        try:
            info = self.ticker.info
            return info.get('currentPrice', info.get('regularMarketPrice', 0.0))
        except Exception as e:
            logger.error(f"Error fetching current price: {str(e)}")
            return 0.0
    
    def save_data(self, data: pd.DataFrame, filepath: str = None) -> str:
        """
        Save data to CSV file
        
        Args:
            data (pd.DataFrame): Data to save
            filepath (str): File path to save data
            
        Returns:
            str: Path where data was saved
        """
        try:
            if filepath is None:
                filepath = f"data/{self.symbol}_historical_data.csv"
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # Save data
            data.to_csv(filepath, index=False)
            logger.info(f"Data saved to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
            raise
    
    def load_data(self, filepath: str = None) -> pd.DataFrame:
        """
        Load data from CSV file
        
        Args:
            filepath (str): File path to load data from
            
        Returns:
            pd.DataFrame: Loaded data
        """
        try:
            if filepath is None:
                filepath = f"data/{self.symbol}_historical_data.csv"
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Data file not found: {filepath}")
            
            data = pd.read_csv(filepath)
            data['date'] = pd.to_datetime(data['date'])
            logger.info(f"Data loaded from {filepath}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """
        Validate the fetched data
        
        Args:
            data (pd.DataFrame): Data to validate
            
        Returns:
            bool: True if data is valid, False otherwise
        """
        try:
            # Check if data is empty
            if data.empty:
                logger.error("Data is empty")
                return False
            
            # Check required columns
            required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
            missing_columns = [col for col in required_columns if col not in data.columns]
            
            if missing_columns:
                logger.error(f"Missing required columns: {missing_columns}")
                return False
            
            # Check for null values in critical columns
            critical_columns = ['close', 'volume']
            for col in critical_columns:
                if data[col].isnull().any():
                    logger.warning(f"Null values found in {col}")
            
            # Check for negative prices
            if (data[['open', 'high', 'low', 'close']] < 0).any().any():
                logger.error("Negative prices found in data")
                return False
            
            # Check for zero volume
            zero_volume_count = (data['volume'] == 0).sum()
            if zero_volume_count > len(data) * 0.1:  # More than 10% zero volume
                logger.warning(f"High number of zero volume days: {zero_volume_count}")
            
            logger.info("Data validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating data: {str(e)}")
            return False


def fetch_stock_data(symbol: str = "AAPL", period: str = "5y", save: bool = True) -> pd.DataFrame:
    """
    Convenience function to fetch stock data
    
    Args:
        symbol (str): Stock symbol
        period (str): Time period
        save (bool): Whether to save data to CSV
        
    Returns:
        pd.DataFrame: Stock data
    """
    fetcher = DataFetcher(symbol, period)
    data = fetcher.fetch_data()
    
    if fetcher.validate_data(data):
        if save:
            fetcher.save_data(data)
        return data
    else:
        raise ValueError("Data validation failed")


if __name__ == "__main__":
    # Example usage
    try:
        # Fetch AAPL data
        data = fetch_stock_data("AAPL", "5y")
        print(f"Fetched {len(data)} records")
        print(data.head())
        
        # Get company info
        fetcher = DataFetcher("AAPL")
        info = fetcher.get_company_info()
        print(f"\nCompany: {info.get('name', 'N/A')}")
        print(f"Sector: {info.get('sector', 'N/A')}")
        
    except Exception as e:
        print(f"Error: {e}")

