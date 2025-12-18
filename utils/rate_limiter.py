"""
Rate Limiter for Stock Price Prediction API
Implements rate limiting to prevent abuse
"""

import time
import threading
from typing import Dict, Optional
import os
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Simple in-memory rate limiter using sliding window algorithm
    """
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 3600):
        """
        Initialize rate limiter
        
        Args:
            max_requests (int): Maximum requests allowed in window
            window_seconds (int): Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        
        # Store request timestamps for each client
        self.requests: Dict[str, deque] = defaultdict(deque)
        
        # Thread lock for thread safety
        self.lock = threading.Lock()
    
    def is_allowed(self, client_id: str) -> tuple[bool, Dict[str, int]]:
        """
        Check if request is allowed for client
        
        Args:
            client_id (str): Unique client identifier
            
        Returns:
            tuple[bool, Dict]: (is_allowed, rate_limit_info)
        """
        current_time = time.time()
        window_start = current_time - self.window_seconds
        
        with self.lock:
            # Get client's request history
            client_requests = self.requests[client_id]
            
            # Remove old requests outside the window
            while client_requests and client_requests[0] < window_start:
                client_requests.popleft()
            
            # Check if under limit
            if len(client_requests) < self.max_requests:
                # Add current request
                client_requests.append(current_time)
                
                remaining = self.max_requests - len(client_requests)
                reset_time = int(current_time + self.window_seconds)
                
                return True, {
                    'limit': self.max_requests,
                    'remaining': remaining,
                    'reset': reset_time,
                    'retry_after': None
                }
            else:
                # Rate limit exceeded
                oldest_request = client_requests[0]
                retry_after = int(oldest_request + self.window_seconds - current_time)
                
                return False, {
                    'limit': self.max_requests,
                    'remaining': 0,
                    'reset': int(oldest_request + self.window_seconds),
                    'retry_after': max(0, retry_after)
                }
    
    def get_client_stats(self, client_id: str) -> Dict[str, int]:
        """
        Get rate limit stats for a client
        
        Args:
            client_id (str): Client identifier
            
        Returns:
            Dict[str, int]: Rate limit statistics
        """
        current_time = time.time()
        window_start = current_time - self.window_seconds
        
        with self.lock:
            client_requests = self.requests[client_id]
            
            # Remove old requests
            while client_requests and client_requests[0] < window_start:
                client_requests.popleft()
            
            remaining = max(0, self.max_requests - len(client_requests))
            reset_time = int(current_time + self.window_seconds)
            
            return {
                'limit': self.max_requests,
                'remaining': remaining,
                'reset': reset_time,
                'used': len(client_requests)
            }
    
    def cleanup_old_entries(self):
        """
        Clean up old client entries to prevent memory leaks
        """
        current_time = time.time()
        window_start = current_time - self.window_seconds
        
        with self.lock:
            clients_to_remove = []
            
            for client_id, requests in self.requests.items():
                # Remove old requests
                while requests and requests[0] < window_start:
                    requests.popleft()
                
                # Remove client if no recent requests
                if not requests:
                    clients_to_remove.append(client_id)
            
            # Remove empty client entries
            for client_id in clients_to_remove:
                del self.requests[client_id]
            
            if clients_to_remove:
                logger.info(f"Cleaned up {len(clients_to_remove)} inactive clients")


class MultiTierRateLimiter:
    """
    Multi-tier rate limiter with different limits for different endpoints
    """
    
    def __init__(self):
        """
        Initialize multi-tier rate limiter
        """
        # Different rate limits for different endpoints
        self.limiters = {
            'predict': RateLimiter(max_requests=10, window_seconds=3600),  # 10/hour
            'historical': RateLimiter(max_requests=50, window_seconds=3600),  # 50/hour
            'company_info': RateLimiter(max_requests=100, window_seconds=3600),  # 100/hour
            'features': RateLimiter(max_requests=50, window_seconds=3600),  # 50/hour
            'health': RateLimiter(max_requests=1000, window_seconds=3600),  # 1000/hour
            'default': RateLimiter(max_requests=100, window_seconds=3600)  # 100/hour
        }
    
    def is_allowed(self, client_id: str, endpoint: str) -> tuple[bool, Dict[str, int]]:
        """
        Check if request is allowed for client and endpoint
        
        Args:
            client_id (str): Client identifier
            endpoint (str): API endpoint
            
        Returns:
            tuple[bool, Dict]: (is_allowed, rate_limit_info)
        """
        # Get appropriate limiter for endpoint
        limiter = self.limiters.get(endpoint, self.limiters['default'])
        
        return limiter.is_allowed(client_id)
    
    def get_client_stats(self, client_id: str, endpoint: str) -> Dict[str, int]:
        """
        Get rate limit stats for client and endpoint
        
        Args:
            client_id (str): Client identifier
            endpoint (str): API endpoint
            
        Returns:
            Dict[str, int]: Rate limit statistics
        """
        limiter = self.limiters.get(endpoint, self.limiters['default'])
        return limiter.get_client_stats(client_id)
    
    def cleanup_all(self):
        """
        Clean up all rate limiters
        """
        for limiter in self.limiters.values():
            limiter.cleanup_old_entries()


# Global rate limiter instance
rate_limiter = MultiTierRateLimiter()


def get_client_id(request) -> str:
    """
    Extract client identifier from request
    
    Args:
        request: Flask request object
        
    Returns:
        str: Client identifier
    """
    # Try to get client IP
    client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    
    # If behind proxy, get first IP
    if ',' in client_ip:
        client_ip = client_ip.split(',')[0].strip()
    
    return client_ip


def check_rate_limit(request, endpoint: str) -> tuple[bool, Dict[str, int]]:
    """
    Check rate limit for request
    
    Args:
        request: Flask request object
        endpoint (str): API endpoint
        
    Returns:
        tuple[bool, Dict]: (is_allowed, rate_limit_info)
    """
    # Allow disabling rate limiting via environment for local/dev
    if os.environ.get('DISABLE_RATE_LIMIT', 'false').lower() == 'true':
        return True, {
            'limit': 999999,
            'remaining': 999998,
            'reset': int(time.time()) + 3600,
            'retry_after': None
        }
    client_id = get_client_id(request)
    return rate_limiter.is_allowed(client_id, endpoint)


def get_rate_limit_headers(rate_limit_info: Dict[str, int]) -> Dict[str, str]:
    """
    Convert rate limit info to HTTP headers
    
    Args:
        rate_limit_info (Dict[str, int]): Rate limit information
        
    Returns:
        Dict[str, str]: HTTP headers
    """
    headers = {
        'X-RateLimit-Limit': str(rate_limit_info['limit']),
        'X-RateLimit-Remaining': str(rate_limit_info['remaining']),
        'X-RateLimit-Reset': str(rate_limit_info['reset'])
    }
    
    if rate_limit_info.get('retry_after'):
        headers['Retry-After'] = str(rate_limit_info['retry_after'])
    
    return headers


def cleanup_rate_limits():
    """
    Clean up old rate limit entries
    """
    rate_limiter.cleanup_all()


if __name__ == "__main__":
    # Test rate limiter
    limiter = RateLimiter(max_requests=5, window_seconds=60)
    
    # Simulate requests
    client_id = "test_client"
    
    for i in range(7):
        allowed, info = limiter.is_allowed(client_id)
        print(f"Request {i+1}: {'Allowed' if allowed else 'Blocked'}")
        print(f"  Info: {info}")
        
        if not allowed:
            print(f"  Retry after: {info['retry_after']} seconds")
        
        time.sleep(1)
    
    # Test multi-tier limiter
    print("\nTesting multi-tier limiter:")
    multi_limiter = MultiTierRateLimiter()
    
    for endpoint in ['predict', 'historical', 'health']:
        allowed, info = multi_limiter.is_allowed("test_client", endpoint)
        print(f"{endpoint}: {'Allowed' if allowed else 'Blocked'} - {info}")





