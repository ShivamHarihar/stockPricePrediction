"""
Cache Manager for Stock Price Prediction System
Handles caching of API responses and model predictions
"""

import os
import json
import pickle
import hashlib
import time
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Simple file-based cache manager for the stock prediction system
    """
    
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 300):
        """
        Initialize cache manager
        
        Args:
            cache_dir (str): Directory to store cache files
            default_ttl (int): Default time-to-live in seconds
        """
        self.cache_dir = cache_dir
        self.default_ttl = default_ttl
        
        # Create cache directory if it doesn't exist
        os.makedirs(cache_dir, exist_ok=True)
        
        # Cache statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }
    
    def _get_cache_path(self, key: str) -> str:
        """
        Get cache file path for a key
        
        Args:
            key (str): Cache key
            
        Returns:
            str: Cache file path
        """
        # Create hash of key for filename
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{key_hash}.cache")
    
    def _is_expired(self, cache_path: str, ttl: int) -> bool:
        """
        Check if cache entry is expired
        
        Args:
            cache_path (str): Path to cache file
            ttl (int): Time-to-live in seconds
            
        Returns:
            bool: True if expired
        """
        if not os.path.exists(cache_path):
            return True
        
        file_time = os.path.getmtime(cache_path)
        current_time = time.time()
        
        return (current_time - file_time) > ttl
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key (str): Cache key
            
        Returns:
            Any: Cached value or None if not found/expired
        """
        cache_path = self._get_cache_path(key)
        
        if not os.path.exists(cache_path):
            self.stats['misses'] += 1
            return None
        
        try:
            with open(cache_path, 'rb') as f:
                cache_data = pickle.load(f)
            
            # Check if expired
            if self._is_expired(cache_path, cache_data.get('ttl', self.default_ttl)):
                self.delete(key)
                self.stats['misses'] += 1
                return None
            
            self.stats['hits'] += 1
            logger.debug(f"Cache hit for key: {key}")
            return cache_data['value']
            
        except Exception as e:
            logger.error(f"Error reading cache for key {key}: {e}")
            self.stats['misses'] += 1
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache
        
        Args:
            key (str): Cache key
            value (Any): Value to cache
            ttl (int, optional): Time-to-live in seconds
            
        Returns:
            bool: True if successful
        """
        cache_path = self._get_cache_path(key)
        ttl = ttl or self.default_ttl
        
        try:
            cache_data = {
                'value': value,
                'ttl': ttl,
                'timestamp': time.time(),
                'key': key
            }
            
            with open(cache_path, 'wb') as f:
                pickle.dump(cache_data, f)
            
            self.stats['sets'] += 1
            logger.debug(f"Cached value for key: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Error setting cache for key {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete value from cache
        
        Args:
            key (str): Cache key
            
        Returns:
            bool: True if successful
        """
        cache_path = self._get_cache_path(key)
        
        try:
            if os.path.exists(cache_path):
                os.remove(cache_path)
                self.stats['deletes'] += 1
                logger.debug(f"Deleted cache for key: {key}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting cache for key {key}: {e}")
            return False
    
    def clear(self) -> bool:
        """
        Clear all cache entries
        
        Returns:
            bool: True if successful
        """
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.cache'):
                    file_path = os.path.join(self.cache_dir, filename)
                    os.remove(file_path)
            
            logger.info("Cache cleared")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False
    
    def cleanup_expired(self) -> int:
        """
        Remove expired cache entries
        
        Returns:
            int: Number of entries removed
        """
        removed_count = 0
        
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.cache'):
                    file_path = os.path.join(self.cache_dir, filename)
                    
                    if self._is_expired(file_path, 0):  # Check if expired
                        os.remove(file_path)
                        removed_count += 1
            
            if removed_count > 0:
                logger.info(f"Cleaned up {removed_count} expired cache entries")
            
        except Exception as e:
            logger.error(f"Error cleaning up cache: {e}")
        
        return removed_count
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dict[str, Any]: Cache statistics
        """
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'sets': self.stats['sets'],
            'deletes': self.stats['deletes'],
            'hit_rate': round(hit_rate, 2),
            'cache_dir': self.cache_dir,
            'cache_size': self._get_cache_size()
        }
    
    def _get_cache_size(self) -> int:
        """
        Get total cache size in bytes
        
        Returns:
            int: Cache size in bytes
        """
        total_size = 0
        
        try:
            for filename in os.listdir(self.cache_dir):
                if filename.endswith('.cache'):
                    file_path = os.path.join(self.cache_dir, filename)
                    total_size += os.path.getsize(file_path)
        except Exception as e:
            logger.error(f"Error calculating cache size: {e}")
        
        return total_size


# Global cache instance
cache = CacheManager()


def cached(ttl: int = 300, key_prefix: str = ""):
    """
    Decorator for caching function results
    
    Args:
        ttl (int): Time-to-live in seconds
        key_prefix (str): Prefix for cache key
        
    Returns:
        Decorator function
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Create cache key from function name and arguments
            key_parts = [key_prefix, func.__name__]
            
            # Add string representations of arguments
            for arg in args:
                key_parts.append(str(arg))
            
            for k, v in sorted(kwargs.items()):
                key_parts.append(f"{k}={v}")
            
            cache_key = ":".join(key_parts)
            
            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator


def clear_cache():
    """Clear all cache entries"""
    return cache.clear()


def get_cache_stats():
    """Get cache statistics"""
    return cache.get_stats()


def cleanup_cache():
    """Clean up expired cache entries"""
    return cache.cleanup_expired()


if __name__ == "__main__":
    # Test cache functionality
    cache_manager = CacheManager()
    
    # Test basic operations
    cache_manager.set("test_key", {"data": "test_value"}, ttl=60)
    result = cache_manager.get("test_key")
    print(f"Cache test: {result}")
    
    # Test decorator
    @cached(ttl=60)
    def expensive_function(x):
        time.sleep(1)  # Simulate expensive operation
        return x * 2
    
    # First call (cache miss)
    start_time = time.time()
    result1 = expensive_function(5)
    time1 = time.time() - start_time
    
    # Second call (cache hit)
    start_time = time.time()
    result2 = expensive_function(5)
    time2 = time.time() - start_time
    
    print(f"First call: {result1} (took {time1:.2f}s)")
    print(f"Second call: {result2} (took {time2:.2f}s)")
    print(f"Cache stats: {cache_manager.get_stats()}")







