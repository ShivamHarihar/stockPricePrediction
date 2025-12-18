"""
Monitoring and Alerting System for Stock Price Prediction
Tracks system performance, errors, and sends alerts
"""

import time
import logging
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import threading
import smtplib
try:
    from email.mime.text import MimeText
    from email.mime.multipart import MimeMultipart
except ImportError:
    # Fallback for Python 3.13+
    from email.mime.text import MIMEText as MimeText
    from email.mime.multipart import MIMEMultipart as MimeMultipart

logger = logging.getLogger(__name__)


class MetricsCollector:
    """
    Collects and stores system metrics
    """
    
    def __init__(self, max_metrics: int = 1000):
        """
        Initialize metrics collector
        
        Args:
            max_metrics (int): Maximum number of metrics to store
        """
        self.max_metrics = max_metrics
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_metrics))
        self.lock = threading.Lock()
    
    def record_metric(self, name: str, value: float, timestamp: Optional[float] = None):
        """
        Record a metric value
        
        Args:
            name (str): Metric name
            value (float): Metric value
            timestamp (float, optional): Timestamp (defaults to current time)
        """
        if timestamp is None:
            timestamp = time.time()
        
        with self.lock:
            self.metrics[name].append({
                'value': value,
                'timestamp': timestamp
            })
    
    def get_metric_stats(self, name: str, window_seconds: int = 3600) -> Dict[str, float]:
        """
        Get statistics for a metric over a time window
        
        Args:
            name (str): Metric name
            window_seconds (int): Time window in seconds
            
        Returns:
            Dict[str, float]: Metric statistics
        """
        current_time = time.time()
        window_start = current_time - window_seconds
        
        with self.lock:
            if name not in self.metrics:
                return {}
            
            # Filter metrics within window
            recent_metrics = [
                m for m in self.metrics[name]
                if m['timestamp'] >= window_start
            ]
            
            if not recent_metrics:
                return {}
            
            values = [m['value'] for m in recent_metrics]
            
            return {
                'count': len(values),
                'min': min(values),
                'max': max(values),
                'avg': sum(values) / len(values),
                'latest': values[-1] if values else 0
            }
    
    def get_all_metrics(self) -> Dict[str, List[Dict]]:
        """
        Get all metrics
        
        Returns:
            Dict[str, List[Dict]]: All metrics
        """
        with self.lock:
            return {
                name: list(metrics) for name, metrics in self.metrics.items()
            }


class AlertManager:
    """
    Manages alerts and notifications
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize alert manager
        
        Args:
            config (Dict, optional): Alert configuration
        """
        self.config = config or {}
        self.alerts: List[Dict] = []
        self.alert_history: deque = deque(maxlen=1000)
        self.lock = threading.Lock()
    
    def add_alert(self, level: str, message: str, details: Optional[Dict] = None):
        """
        Add an alert
        
        Args:
            level (str): Alert level (info, warning, error, critical)
            message (str): Alert message
            details (Dict, optional): Additional details
        """
        alert = {
            'level': level,
            'message': message,
            'details': details or {},
            'timestamp': time.time(),
            'id': f"{level}_{int(time.time())}"
        }
        
        with self.lock:
            self.alerts.append(alert)
            self.alert_history.append(alert)
        
        # Log alert
        log_level = getattr(logging, level.upper(), logging.INFO)
        logger.log(log_level, f"ALERT [{level.upper()}]: {message}")
        
        # Send notification if configured
        if self.config.get('notifications', {}).get('enabled', False):
            self._send_notification(alert)
    
    def get_recent_alerts(self, hours: int = 24) -> List[Dict]:
        """
        Get recent alerts
        
        Args:
            hours (int): Hours to look back
            
        Returns:
            List[Dict]: Recent alerts
        """
        cutoff_time = time.time() - (hours * 3600)
        
        with self.lock:
            return [
                alert for alert in self.alert_history
                if alert['timestamp'] >= cutoff_time
            ]
    
    def _send_notification(self, alert: Dict):
        """
        Send notification for alert
        
        Args:
            alert (Dict): Alert details
        """
        try:
            notification_config = self.config.get('notifications', {})
            
            if notification_config.get('email', {}).get('enabled', False):
                self._send_email_alert(alert, notification_config['email'])
            
            if notification_config.get('webhook', {}).get('enabled', False):
                self._send_webhook_alert(alert, notification_config['webhook'])
                
        except Exception as e:
            logger.error(f"Failed to send notification: {e}")
    
    def _send_email_alert(self, alert: Dict, email_config: Dict):
        """
        Send email alert
        
        Args:
            alert (Dict): Alert details
            email_config (Dict): Email configuration
        """
        try:
            msg = MimeMultipart()
            msg['From'] = email_config['from']
            msg['To'] = email_config['to']
            msg['Subject'] = f"Stock Predictor Alert: {alert['level'].upper()}"
            
            body = f"""
            Alert Level: {alert['level'].upper()}
            Message: {alert['message']}
            Time: {datetime.fromtimestamp(alert['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}
            
            Details: {json.dumps(alert['details'], indent=2)}
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            server = smtplib.SMTP(email_config['smtp_host'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email alert sent for: {alert['message']}")
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
    
    def _send_webhook_alert(self, alert: Dict, webhook_config: Dict):
        """
        Send webhook alert
        
        Args:
            alert (Dict): Alert details
            webhook_config (Dict): Webhook configuration
        """
        try:
            import requests
            
            payload = {
                'alert': alert,
                'service': 'stock-predictor',
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                webhook_config['url'],
                json=payload,
                headers=webhook_config.get('headers', {}),
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Webhook alert sent for: {alert['message']}")
            else:
                logger.error(f"Webhook alert failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {e}")


class PerformanceMonitor:
    """
    Monitors system performance and health
    """
    
    def __init__(self, metrics_collector: MetricsCollector, alert_manager: AlertManager):
        """
        Initialize performance monitor
        
        Args:
            metrics_collector (MetricsCollector): Metrics collector instance
            alert_manager (AlertManager): Alert manager instance
        """
        self.metrics = metrics_collector
        self.alerts = alert_manager
        
        # Performance thresholds
        self.thresholds = {
            'response_time': 5.0,  # seconds
            'error_rate': 0.05,    # 5%
            'memory_usage': 0.8,   # 80%
            'cpu_usage': 0.8,      # 80%
            'prediction_accuracy': 0.7  # 70%
        }
    
    def record_request(self, endpoint: str, response_time: float, status_code: int):
        """
        Record API request metrics
        
        Args:
            endpoint (str): API endpoint
            response_time (float): Response time in seconds
            status_code (int): HTTP status code
        """
        # Record response time
        self.metrics.record_metric(f'response_time_{endpoint}', response_time)
        self.metrics.record_metric('response_time_total', response_time)
        
        # Record status code
        self.metrics.record_metric(f'status_code_{status_code}', 1)
        
        # Check thresholds
        if response_time > self.thresholds['response_time']:
            self.alerts.add_alert(
                'warning',
                f'Slow response time for {endpoint}',
                {'response_time': response_time, 'threshold': self.thresholds['response_time']}
            )
        
        if status_code >= 500:
            self.alerts.add_alert(
                'error',
                f'Server error for {endpoint}',
                {'status_code': status_code, 'response_time': response_time}
            )
    
    def record_prediction(self, symbol: str, accuracy: float, processing_time: float):
        """
        Record prediction metrics
        
        Args:
            symbol (str): Stock symbol
            accuracy (float): Prediction accuracy
            processing_time (float): Processing time in seconds
        """
        self.metrics.record_metric(f'prediction_accuracy_{symbol}', accuracy)
        self.metrics.record_metric('prediction_accuracy_total', accuracy)
        self.metrics.record_metric(f'prediction_time_{symbol}', processing_time)
        self.metrics.record_metric('prediction_time_total', processing_time)
        
        # Check accuracy threshold
        if accuracy < self.thresholds['prediction_accuracy']:
            self.alerts.add_alert(
                'warning',
                f'Low prediction accuracy for {symbol}',
                {'accuracy': accuracy, 'threshold': self.thresholds['prediction_accuracy']}
            )
    
    def record_system_metrics(self):
        """
        Record system-level metrics
        """
        try:
            import psutil
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            self.metrics.record_metric('cpu_usage', cpu_percent)
            
            if cpu_percent > self.thresholds['cpu_usage'] * 100:
                self.alerts.add_alert(
                    'warning',
                    'High CPU usage',
                    {'cpu_percent': cpu_percent, 'threshold': self.thresholds['cpu_usage'] * 100}
                )
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent / 100
            self.metrics.record_metric('memory_usage', memory_percent)
            
            if memory_percent > self.thresholds['memory_usage']:
                self.alerts.add_alert(
                    'warning',
                    'High memory usage',
                    {'memory_percent': memory_percent * 100, 'threshold': self.thresholds['memory_usage'] * 100}
                )
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent / 100
            self.metrics.record_metric('disk_usage', disk_percent)
            
            if disk_percent > 0.9:  # 90% disk usage
                self.alerts.add_alert(
                    'critical',
                    'High disk usage',
                    {'disk_percent': disk_percent * 100}
                )
                
        except ImportError:
            logger.warning("psutil not available for system metrics")
        except Exception as e:
            logger.error(f"Error recording system metrics: {e}")
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get overall system health status
        
        Returns:
            Dict[str, Any]: Health status
        """
        # Get recent metrics
        response_time_stats = self.metrics.get_metric_stats('response_time_total', 300)  # 5 minutes
        error_count = self.metrics.get_metric_stats('status_code_500', 300)
        total_requests = self.metrics.get_metric_stats('status_code_200', 300)
        
        # Calculate error rate
        error_rate = 0
        if total_requests.get('count', 0) > 0:
            error_rate = error_count.get('count', 0) / total_requests['count']
        
        # Determine health status
        health_status = 'healthy'
        issues = []
        
        if response_time_stats.get('avg', 0) > self.thresholds['response_time']:
            health_status = 'degraded'
            issues.append('High response time')
        
        if error_rate > self.thresholds['error_rate']:
            health_status = 'unhealthy'
            issues.append('High error rate')
        
        # Get recent alerts
        recent_alerts = self.alerts.get_recent_alerts(1)  # Last hour
        critical_alerts = [a for a in recent_alerts if a['level'] == 'critical']
        
        if critical_alerts:
            health_status = 'critical'
            issues.append('Critical alerts present')
        
        return {
            'status': health_status,
            'issues': issues,
            'metrics': {
                'response_time_avg': response_time_stats.get('avg', 0),
                'error_rate': error_rate,
                'total_requests': total_requests.get('count', 0)
            },
            'recent_alerts': len(recent_alerts),
            'critical_alerts': len(critical_alerts),
            'timestamp': time.time()
        }


# Global monitoring instances
metrics_collector = MetricsCollector()
alert_manager = AlertManager()
performance_monitor = PerformanceMonitor(metrics_collector, alert_manager)


def init_monitoring(config: Optional[Dict] = None):
    """
    Initialize monitoring system
    
    Args:
        config (Dict, optional): Monitoring configuration
    """
    global alert_manager, performance_monitor
    
    if config:
        alert_manager = AlertManager(config.get('alerts', {}))
        performance_monitor = PerformanceMonitor(metrics_collector, alert_manager)
    
    # Start system metrics collection
    def collect_system_metrics():
        while True:
            try:
                performance_monitor.record_system_metrics()
                time.sleep(60)  # Collect every minute
            except Exception as e:
                logger.error(f"Error in system metrics collection: {e}")
                time.sleep(60)
    
    # Start background thread for system metrics
    metrics_thread = threading.Thread(target=collect_system_metrics, daemon=True)
    metrics_thread.start()
    
    logger.info("Monitoring system initialized")


def get_health_status() -> Dict[str, Any]:
    """
    Get system health status
    
    Returns:
        Dict[str, Any]: Health status
    """
    return performance_monitor.get_health_status()


def record_request_metrics(endpoint: str, response_time: float, status_code: int):
    """
    Record request metrics
    
    Args:
        endpoint (str): API endpoint
        response_time (float): Response time
        status_code (int): HTTP status code
    """
    performance_monitor.record_request(endpoint, response_time, status_code)


def record_prediction_metrics(symbol: str, accuracy: float, processing_time: float):
    """
    Record prediction metrics
    
    Args:
        symbol (str): Stock symbol
        accuracy (float): Prediction accuracy
        processing_time (float): Processing time
    """
    performance_monitor.record_prediction(symbol, accuracy, processing_time)


def add_alert(level: str, message: str, details: Optional[Dict] = None):
    """
    Add an alert
    
    Args:
        level (str): Alert level
        message (str): Alert message
        details (Dict, optional): Additional details
    """
    alert_manager.add_alert(level, message, details)


if __name__ == "__main__":
    # Test monitoring system
    init_monitoring()
    
    # Simulate some metrics
    record_request_metrics('/api/predict', 2.5, 200)
    record_request_metrics('/api/predict', 6.0, 200)  # Slow request
    record_request_metrics('/api/predict', 1.0, 500)  # Error
    
    record_prediction_metrics('AAPL', 0.85, 1.5)
    record_prediction_metrics('GOOGL', 0.65, 2.0)  # Low accuracy
    
    # Get health status
    health = get_health_status()
    print(f"Health Status: {health}")
    
    # Get recent alerts
    alerts = alert_manager.get_recent_alerts(1)
    print(f"Recent Alerts: {len(alerts)}")
    for alert in alerts:
        print(f"  {alert['level']}: {alert['message']}")
