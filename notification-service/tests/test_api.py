"""Tests for Notification Service API"""
import pytest
import json
from app.main import create_app
from app.models import db


@pytest.fixture
def client():
    """Create test client"""
    app = create_app()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_order_notification():
    """Sample order notification data"""
    return {
        "order_id": "ORD001",
        "customer_id": "CUST001",
        "email": "test@example.com",
        "phone": "+1234567890",
        "notification_type": "ORDER_CONFIRMED",
        "order_details": {
            "total": 299.99,
            "items": 5,
            "order_date": "2025-11-09T10:30:00Z"
        }
    }


@pytest.fixture
def sample_payment_notification():
    """Sample payment notification data"""
    return {
        "payment_id": "PAY001",
        "order_id": "ORD001",
        "customer_id": "CUST001",
        "email": "test@example.com",
        "phone": "+1234567890",
        "notification_type": "PAYMENT_SUCCESS",
        "payment_details": {
            "amount": 299.99,
            "method": "CREDIT_CARD"
        }
    }


@pytest.fixture
def sample_shipment_notification():
    """Sample shipment notification data"""
    return {
        "shipment_id": "SHIP001",
        "order_id": "ORD001",
        "customer_id": "CUST001",
        "email": "test@example.com",
        "phone": "+1234567890",
        "notification_type": "SHIPMENT_CREATED",
        "shipment_details": {
            "tracking_number": "TRK123456",
            "carrier": "FedEx",
            "estimated_delivery": "2025-11-15"
        }
    }


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_health(self, client):
        """Test health endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'notification-service'
    
    def test_ready(self, client):
        """Test readiness endpoint"""
        response = client.get('/ready')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ready'
    
    def test_live(self, client):
        """Test liveness endpoint"""
        response = client.get('/live')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'alive'
    
    def test_metrics(self, client):
        """Test metrics endpoint"""
        response = client.get('/metrics')
        assert response.status_code == 200
        # Metrics are in Prometheus text format
        assert b'notifications_sent_total' in response.data


class TestOrderNotifications:
    """Test order notification endpoints"""
    
    def test_send_order_notification_success(self, client, sample_order_notification):
        """Test sending order notification successfully"""
        response = client.post(
            '/v1/notifications/order',
            data=json.dumps(sample_order_notification),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data
        assert data['data']['customer_id'] == 'CUST001'
        assert data['data']['notification_type'] == 'ORDER_CONFIRMED'
    
    def test_send_order_notification_missing_required_field(self, client):
        """Test sending order notification with missing required field"""
        incomplete_data = {
            "order_id": "ORD001",
            "customer_id": "CUST001"
            # Missing notification_type
        }
        
        response = client.post(
            '/v1/notifications/order',
            data=json.dumps(incomplete_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error']['code'] == 'VALIDATION_ERROR'
    
    def test_send_order_notification_invalid_email(self, client, sample_order_notification):
        """Test sending order notification with invalid email"""
        sample_order_notification['email'] = 'invalid-email'
        
        response = client.post(
            '/v1/notifications/order',
            data=json.dumps(sample_order_notification),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error']['code'] == 'VALIDATION_ERROR'
    
    def test_send_order_notification_no_contact(self, client):
        """Test sending order notification without email or phone"""
        data = {
            "order_id": "ORD001",
            "customer_id": "CUST001",
            "notification_type": "ORDER_CONFIRMED",
            "order_details": {}
        }
        
        response = client.post(
            '/v1/notifications/order',
            data=json.dumps(data),
            content_type='application/json'
        )
        
        assert response.status_code == 400


class TestPaymentNotifications:
    """Test payment notification endpoints"""
    
    def test_send_payment_notification_success(self, client, sample_payment_notification):
        """Test sending payment notification successfully"""
        response = client.post(
            '/v1/notifications/payment',
            data=json.dumps(sample_payment_notification),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['customer_id'] == 'CUST001'
        assert data['data']['notification_type'] == 'PAYMENT_SUCCESS'


class TestShipmentNotifications:
    """Test shipment notification endpoints"""
    
    def test_send_shipment_notification_success(self, client, sample_shipment_notification):
        """Test sending shipment notification successfully"""
        response = client.post(
            '/v1/notifications/shipment',
            data=json.dumps(sample_shipment_notification),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['customer_id'] == 'CUST001'
        assert data['data']['notification_type'] == 'SHIPMENT_CREATED'


class TestNotificationQueries:
    """Test notification query endpoints"""
    
    def test_get_notifications(self, client, sample_order_notification):
        """Test getting notifications list"""
        # First send a notification
        client.post(
            '/v1/notifications/order',
            data=json.dumps(sample_order_notification),
            content_type='application/json'
        )
        
        # Then query
        response = client.get('/v1/notifications?customer_id=CUST001')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'notifications' in data['data']
        assert 'pagination' in data['data']
    
    def test_get_notifications_with_pagination(self, client):
        """Test getting notifications with pagination"""
        response = client.get('/v1/notifications?page=1&page_size=10')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['pagination']['page'] == 1
        assert data['data']['pagination']['page_size'] == 10
    
    def test_get_notification_by_id(self, client, sample_order_notification):
        """Test getting notification by ID"""
        # First send a notification
        response = client.post(
            '/v1/notifications/order',
            data=json.dumps(sample_order_notification),
            content_type='application/json'
        )
        
        notification_id = json.loads(response.data)['data']['notification_id']
        
        # Get by ID
        response = client.get(f'/v1/notifications/{notification_id}')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['notification_id'] == notification_id
    
    def test_get_notification_not_found(self, client):
        """Test getting non-existent notification"""
        response = client.get('/v1/notifications/NOTIF_NONEXISTENT')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['error']['code'] == 'NOT_FOUND'
    
    def test_get_statistics(self, client):
        """Test getting statistics"""
        response = client.get('/v1/notifications/stats')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'total' in data['data']
        assert 'by_status' in data['data']
        assert 'by_type' in data['data']
        assert 'by_channel' in data['data']


class TestErrorHandling:
    """Test error handling"""
    
    def test_404_error(self, client):
        """Test 404 error"""
        response = client.get('/nonexistent')
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['error']['code'] == 'NOT_FOUND'
    
    def test_invalid_json(self, client):
        """Test invalid JSON"""
        response = client.post(
            '/v1/notifications/order',
            data='invalid json',
            content_type='application/json'
        )
        assert response.status_code in [400, 500]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
