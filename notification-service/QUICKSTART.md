# Quick Start Guide - Notification Service

## 🚀 Local Development (Easiest Way)

### Option 1: Using the Start Script (Recommended)

```bash
cd notification-service
./start.sh
```

This script will:
- Create a virtual environment
- Install all dependencies
- Start the service on http://localhost:5005

### Option 2: Manual Setup

```bash
# Navigate to the service directory
cd notification-service

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run the service
python -m app.main
```

### Access the Service

Once running, access:
- **API Documentation**: http://localhost:5005/api/docs
- **Health Check**: http://localhost:5005/health
- **Prometheus Metrics**: http://localhost:5005/metrics

---

## 🧪 Testing the API

### Option 1: Using the Test Script (Automated)

```bash
# In a new terminal, while service is running
cd notification-service
./test_api.sh
```

This will run a comprehensive test suite covering all endpoints.

### Option 2: Manual Testing with curl

#### 1. Send Order Notification

```bash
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
```

#### 2. Send Payment Notification

```bash
curl -X POST http://localhost:5005/v1/notifications/payment \
  -H "Content-Type: application/json" \
  -d '{
    "payment_id": "PAY001",
    "order_id": "ORD001",
    "customer_id": "CUST001",
    "email": "john.doe@example.com",
    "notification_type": "PAYMENT_SUCCESS",
    "payment_details": {
      "amount": 299.99,
      "method": "CREDIT_CARD"
    }
  }'
```

#### 3. Send Shipment Notification

```bash
curl -X POST http://localhost:5005/v1/notifications/shipment \
  -H "Content-Type: application/json" \
  -d '{
    "shipment_id": "SHIP001",
    "order_id": "ORD001",
    "customer_id": "CUST001",
    "email": "john.doe@example.com",
    "phone": "+1234567890",
    "notification_type": "SHIPMENT_CREATED",
    "shipment_details": {
      "tracking_number": "TRK123456789",
      "carrier": "FedEx",
      "estimated_delivery": "2025-11-15"
    }
  }'
```

#### 4. Get Notification History

```bash
# Get all notifications for a customer
curl http://localhost:5005/v1/notifications?customer_id=CUST001

# Get notifications for an order
curl http://localhost:5005/v1/notifications?reference_id=ORD001

# Get statistics
curl http://localhost:5005/v1/notifications/stats
```

### Option 3: Using Python Requests

```python
import requests

# Send order notification
response = requests.post(
    'http://localhost:5005/v1/notifications/order',
    json={
        'order_id': 'ORD001',
        'customer_id': 'CUST001',
        'email': 'test@example.com',
        'notification_type': 'ORDER_CONFIRMED',
        'order_details': {
            'total': 299.99,
            'items': 5
        }
    }
)

print(response.json())
```

---

## 🐳 Docker Deployment

### Build and Run

```bash
# Build the image
docker build -t notification-service:latest .

# Run the container
docker run -p 5005:5005 notification-service:latest
```

### Using Docker Compose

```bash
# Start service
docker-compose up --build

# Stop service
docker-compose down
```

### Verify Docker Deployment

```bash
# Check running containers
docker ps

# View logs
docker logs notification-service

# Test the API
curl http://localhost:5005/health
```

---

## ☸️ Kubernetes Deployment on Minikube

### Prerequisites

- Minikube installed
- kubectl installed

### Deploy to Minikube

```bash
# Start Minikube
minikube start

# Build image in Minikube's Docker environment
eval $(minikube docker-env)
docker build -t notification-service:latest .

# Apply Kubernetes manifests
kubectl apply -f kubernetes/

# Check deployment status
kubectl get pods
kubectl get services

# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app=notification-service --timeout=60s
```

### Access the Service

```bash
# Get the service URL
minikube service notification-service --url

# Or use port forwarding
kubectl port-forward service/notification-service 5005:5005

# Test the API
curl http://localhost:5005/health
```

### View Logs and Debug

```bash
# View logs
kubectl logs -l app=notification-service -f

# Describe pod
kubectl describe pod -l app=notification-service

# Get pod details
kubectl get pod -l app=notification-service -o wide

# Execute command in pod
kubectl exec -it <pod-name> -- /bin/sh
```

### Cleanup

```bash
# Delete all resources
kubectl delete -f kubernetes/

# Stop Minikube
minikube stop
```

---

## 📊 Monitoring & Metrics

### Prometheus Metrics

Access metrics at: http://localhost:5005/metrics

Key metrics:
- `notifications_sent_total` - Counter of notifications sent
- `notifications_failed_total` - Counter of failed notifications
- `notification_send_duration_seconds` - Histogram of send duration
- `active_notifications` - Gauge of active notifications

### View Metrics

```bash
# Get all metrics
curl http://localhost:5005/metrics

# Filter specific metrics
curl http://localhost:5005/metrics | grep notifications_sent_total
```

### Logs

Logs are in structured JSON format:

```bash
# View logs (when running locally)
tail -f <terminal-output>

# View logs (Docker)
docker logs -f notification-service

# View logs (Kubernetes)
kubectl logs -l app=notification-service -f
```

---

## 🧪 Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

---

## 📝 API Documentation

### Interactive Documentation

Open in browser: http://localhost:5005/api/docs

### OpenAPI Specification

Download: http://localhost:5005/api/openapi.json

Or view the file: `openapi.yaml`

---

## 🔍 Troubleshooting

### Service won't start

```bash
# Check if port 5005 is in use
lsof -i :5005

# Kill process using the port
kill -9 <PID>
```

### Database issues

```bash
# Delete database and restart (data will be lost)
rm notifications.db
python -m app.main
```

### Module not found errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker build fails

```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t notification-service:latest .
```

### Kubernetes pod not starting

```bash
# Check pod status
kubectl describe pod <pod-name>

# Check events
kubectl get events --sort-by=.metadata.creationTimestamp

# Check logs
kubectl logs <pod-name>
```

---

## 📂 Project Structure

```
notification-service/
├── app/
│   ├── __init__.py
│   ├── main.py          # Application entry point
│   ├── config.py        # Configuration
│   ├── models.py        # Database models
│   ├── routes.py        # API endpoints
│   ├── services.py      # Business logic
│   ├── providers.py     # Email/SMS mock providers
│   ├── metrics.py       # Prometheus metrics
│   └── utils.py         # Utilities
├── tests/
│   ├── __init__.py
│   └── test_api.py      # API tests
├── kubernetes/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   └── secret.yaml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── openapi.yaml
├── start.sh             # Quick start script
├── test_api.sh          # API test script
├── DATABASE_SCHEMA.md   # Database documentation
└── README.md            # Full documentation
```

---

## 🎯 Assignment Requirements Checklist

### ✅ Microservice Requirements
- [x] RESTful API with /v1 versioning
- [x] OpenAPI 3.0 specification
- [x] Standard error schema
- [x] Pagination & filters
- [x] Database-per-service (SQLite)
- [x] Business logic implementation

### ✅ Containerization
- [x] Dockerfile
- [x] docker-compose.yml
- [x] Health endpoints
- [x] Can be run with `docker-compose up`

### ✅ Kubernetes Deployment
- [x] Deployment manifest with probes
- [x] Service manifest (NodePort)
- [x] ConfigMap for configuration
- [x] Secret for credentials
- [x] Resource requests/limits
- [x] Readiness/Liveness probes

### ✅ Monitoring
- [x] Prometheus metrics
- [x] Structured JSON logs
- [x] PII masking in logs
- [x] Statistics endpoint

### ✅ Documentation
- [x] Comprehensive README
- [x] API documentation (OpenAPI)
- [x] Database schema documentation
- [x] Quick start guide
- [x] Testing instructions

---

## 🎓 For Assignment Submission

### Screenshots to Include

1. **Local Development**
   - Service running (`python -m app.main`)
   - API Documentation page (http://localhost:5005/api/docs)
   - Health check response
   - Sample API calls with curl

2. **Docker**
   - `docker ps` output
   - `docker logs` output
   - API call to containerized service

3. **Kubernetes**
   - `kubectl get pods` output
   - `kubectl get services` output
   - `kubectl describe pod` output
   - API call to service via NodePort
   - Pod logs

4. **Monitoring**
   - Metrics endpoint output
   - Statistics endpoint response
   - Sample log entries (JSON format)

---

## 💡 Key Features

- **No External Dependencies**: Uses SQLite and mock providers
- **Production-Ready Code**: Proper error handling, logging, metrics
- **Complete Testing**: Unit tests and API tests included
- **Well Documented**: Comprehensive documentation and examples
- **Assignment Aligned**: Meets all specified requirements
- **Easy to Run**: Single command to start locally
- **PII Protection**: Email/phone masking in logs
- **Scalable**: Can run multiple replicas in Kubernetes

---

## 📧 Support

For questions or issues:
1. Check the main README.md
2. Review the OpenAPI documentation
3. Check DATABASE_SCHEMA.md for schema details
4. Review test files for usage examples

---

**Happy Coding! 🚀**
