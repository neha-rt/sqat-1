# Notification Service

## Overview
Notification Service for E-commerce platform that handles order, payment, and shipment notifications via email and SMS.

## Features
- ✅ Send order confirmation notifications
- ✅ Send payment status notifications
- ✅ Send shipment tracking notifications
- ✅ Notification history and logging
- ✅ Mock email/SMS providers for local testing
- ✅ RESTful API with OpenAPI 3.0 documentation
- ✅ PII masking in logs
- ✅ Prometheus metrics
- ✅ Health checks (readiness/liveness)
- ✅ SQLite database (no external dependencies)

## Tech Stack
- **Framework**: Flask (Python 3.9+)
- **Database**: SQLite (for local development)
- **API Documentation**: Swagger UI (OpenAPI 3.0)
- **Monitoring**: Prometheus metrics
- **Logging**: Structured JSON logs

## Architecture
```
notification-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration
│   ├── models.py            # Database models
│   ├── routes.py            # API endpoints
│   ├── services.py          # Business logic
│   ├── providers.py         # Email/SMS mock providers
│   ├── metrics.py           # Prometheus metrics
│   └── utils.py             # Utilities (PII masking, etc.)
├── tests/
│   ├── __init__.py
│   └── test_api.py          # API tests
├── Dockerfile
├── docker-compose.yml
├── kubernetes/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   └── secret.yaml
├── requirements.txt
├── openapi.yaml             # OpenAPI 3.0 specification
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.9+
- Docker (optional)
- kubectl & Minikube (for Kubernetes deployment)

### Local Development

1. **Clone and navigate to the service**
   ```bash
   cd notification-service
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the service**
   ```bash
   python -m app.main
   ```

   The service will start on `http://localhost:5005`

5. **Access API Documentation**
   - Swagger UI: http://localhost:5005/api/docs
   - OpenAPI Spec: http://localhost:5005/api/openapi.json
   - Health Check: http://localhost:5005/health
   - Metrics: http://localhost:5005/metrics

### Using Docker

1. **Build the image**
   ```bash
   docker build -t notification-service:latest .
   ```

2. **Run the container**
   ```bash
   docker run -p 5005:5005 notification-service:latest
   ```

### Using Docker Compose

```bash
docker-compose up --build
```

## API Endpoints

### Notifications

#### Send Order Notification
```bash
POST /v1/notifications/order
Content-Type: application/json

{
  "order_id": "ORD123",
  "customer_id": "CUST001",
  "email": "customer@example.com",
  "phone": "+1234567890",
  "notification_type": "ORDER_CONFIRMED",
  "order_details": {
    "total": 150.00,
    "items": 3
  }
}
```

#### Send Payment Notification
```bash
POST /v1/notifications/payment
Content-Type: application/json

{
  "payment_id": "PAY123",
  "order_id": "ORD123",
  "customer_id": "CUST001",
  "email": "customer@example.com",
  "phone": "+1234567890",
  "notification_type": "PAYMENT_SUCCESS",
  "payment_details": {
    "amount": 150.00,
    "method": "CREDIT_CARD"
  }
}
```

#### Send Shipment Notification
```bash
POST /v1/notifications/shipment
Content-Type: application/json

{
  "shipment_id": "SHIP123",
  "order_id": "ORD123",
  "customer_id": "CUST001",
  "email": "customer@example.com",
  "phone": "+1234567890",
  "notification_type": "SHIPMENT_CREATED",
  "shipment_details": {
    "tracking_number": "TRK123456",
    "carrier": "FedEx",
    "estimated_delivery": "2025-11-15"
  }
}
```

#### Get Notification History
```bash
GET /v1/notifications?customer_id=CUST001&page=1&page_size=20
```

#### Get Notification by ID
```bash
GET /v1/notifications/{notification_id}
```

### Health & Monitoring

#### Health Check
```bash
GET /health
```

#### Readiness Check
```bash
GET /ready
```

#### Liveness Check
```bash
GET /live
```

#### Metrics
```bash
GET /metrics
```

## Testing

### Run Tests
```bash
pytest tests/ -v
```

### Manual Testing with curl

```bash
# Order notification
curl -X POST http://localhost:5005/v1/notifications/order \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "ORD001",
    "customer_id": "CUST001",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "notification_type": "ORDER_CONFIRMED",
    "order_details": {
      "total": 299.99,
      "items": 5,
      "order_date": "2025-11-09T10:30:00Z"
    }
  }'

# Get notification history
curl http://localhost:5005/v1/notifications?customer_id=CUST001

# Health check
curl http://localhost:5005/health
```

## Kubernetes Deployment

### Deploy to Minikube

1. **Start Minikube**
   ```bash
   minikube start
   ```

2. **Build image in Minikube**
   ```bash
   eval $(minikube docker-env)
   docker build -t notification-service:latest .
   ```

3. **Apply Kubernetes manifests**
   ```bash
   kubectl apply -f kubernetes/
   ```

4. **Check deployment**
   ```bash
   kubectl get pods
   kubectl get services
   ```

5. **Access the service**
   ```bash
   minikube service notification-service --url
   ```

6. **Test the API**
   ```bash
   export SERVICE_URL=$(minikube service notification-service --url)
   curl $SERVICE_URL/health
   ```

## Monitoring

### Prometheus Metrics

The service exposes the following metrics:

- `notifications_sent_total` - Counter of notifications sent (by type and channel)
- `notifications_failed_total` - Counter of failed notifications
- `notification_send_duration_seconds` - Histogram of notification send duration
- `active_notifications` - Gauge of currently processing notifications

### Logs

Logs are structured in JSON format with PII masking:

```json
{
  "timestamp": "2025-11-09T10:30:00Z",
  "level": "INFO",
  "service": "notification-service",
  "event": "notification_sent",
  "notification_id": "NOTIF123",
  "customer_id": "CUST001",
  "email": "j***@example.com",
  "type": "ORDER_CONFIRMED",
  "channel": "email",
  "status": "SUCCESS"
}
```

## Database Schema

### notifications_log Table
```sql
CREATE TABLE notifications_log (
    notification_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    reference_id VARCHAR(50) NOT NULL,
    reference_type VARCHAR(50) NOT NULL,
    notification_type VARCHAR(50) NOT NULL,
    channel VARCHAR(20) NOT NULL,
    recipient VARCHAR(255) NOT NULL,
    subject VARCHAR(255),
    content TEXT,
    status VARCHAR(20) NOT NULL,
    error_message TEXT,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

Environment variables (see `kubernetes/configmap.yaml` and `kubernetes/secret.yaml`):

- `FLASK_ENV` - Environment (development/production)
- `LOG_LEVEL` - Logging level (DEBUG/INFO/WARN/ERROR)
- `PORT` - Service port (default: 5005)
- `DATABASE_PATH` - SQLite database path
- `ENABLE_MOCK_PROVIDERS` - Enable mock email/SMS (default: true)

## Mock Providers

For local testing, the service uses mock email and SMS providers that simulate sending notifications:

- **MockEmailProvider**: Simulates email delivery with 95% success rate
- **MockSMSProvider**: Simulates SMS delivery with 95% success rate

Notifications are logged but not actually sent to external services.

## Error Handling

Standard error response format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "details": {
      "field": "email",
      "value": "invalid-email"
    }
  }
}
```

Error codes:
- `VALIDATION_ERROR` - Invalid input
- `NOT_FOUND` - Resource not found
- `INTERNAL_ERROR` - Server error
- `SERVICE_UNAVAILABLE` - Service temporarily unavailable

## License
MIT
