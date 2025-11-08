"""Prometheus metrics for Notification Service"""
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from functools import wraps
import time


# Counters
notifications_sent_total = Counter(
    'notifications_sent_total',
    'Total number of notifications sent',
    ['notification_type', 'channel', 'status']
)

notifications_failed_total = Counter(
    'notifications_failed_total',
    'Total number of failed notifications',
    ['notification_type', 'channel', 'error_type']
)

# Histograms
notification_send_duration = Histogram(
    'notification_send_duration_seconds',
    'Time taken to send a notification',
    ['notification_type', 'channel']
)

# Gauges
active_notifications = Gauge(
    'active_notifications',
    'Number of notifications currently being processed'
)


def track_notification_sent(notification_type: str, channel: str, status: str):
    """Track notification sent"""
    notifications_sent_total.labels(
        notification_type=notification_type,
        channel=channel,
        status=status
    ).inc()


def track_notification_failed(notification_type: str, channel: str, error_type: str):
    """Track notification failed"""
    notifications_failed_total.labels(
        notification_type=notification_type,
        channel=channel,
        error_type=error_type
    ).inc()


class track_send_duration:
    """Context manager to track notification send duration"""
    def __init__(self, notification_type: str, channel: str):
        self.notification_type = notification_type
        self.channel = channel
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        notification_send_duration.labels(
            notification_type=self.notification_type,
            channel=self.channel
        ).observe(duration)


def get_metrics():
    """Get Prometheus metrics in text format"""
    return generate_latest()


def get_metrics_content_type():
    """Get Prometheus metrics content type"""
    return CONTENT_TYPE_LATEST
