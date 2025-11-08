#!/bin/bash

# Test Script for Notification Service
# This script sends sample requests to the Notification Service

BASE_URL="http://localhost:5005"

echo "==================================="
echo "Notification Service - Test Suite"
echo "==================================="
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to test endpoint
test_endpoint() {
    local name=$1
    local method=$2
    local endpoint=$3
    local data=$4
    
    echo -e "${BLUE}Testing: ${name}${NC}"
    
    if [ "$method" == "POST" ]; then
        response=$(curl -s -w "\n%{http_code}" -X POST "${BASE_URL}${endpoint}" \
            -H "Content-Type: application/json" \
            -d "${data}")
    else
        response=$(curl -s -w "\n%{http_code}" "${BASE_URL}${endpoint}")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [[ $http_code -ge 200 && $http_code -lt 300 ]]; then
        echo -e "${GREEN}✓ Success (HTTP $http_code)${NC}"
        echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    else
        echo -e "${RED}✗ Failed (HTTP $http_code)${NC}"
        echo "$body"
    fi
    
    echo ""
    echo "-----------------------------------"
    echo ""
}

# Wait for service to be ready
echo "Checking if service is running..."
for i in {1..10}; do
    if curl -s "${BASE_URL}/health" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Service is ready${NC}"
        echo ""
        break
    fi
    
    if [ $i -eq 10 ]; then
        echo -e "${RED}✗ Service is not responding. Please start the service first.${NC}"
        echo "Run: python -m app.main"
        exit 1
    fi
    
    echo "Waiting for service... ($i/10)"
    sleep 1
done

# Test health endpoints
echo "==================================="
echo "Health Checks"
echo "==================================="
echo ""

test_endpoint "Health Check" "GET" "/health"
test_endpoint "Readiness Check" "GET" "/ready"
test_endpoint "Liveness Check" "GET" "/live"

# Test order notification
echo "==================================="
echo "Order Notifications"
echo "==================================="
echo ""

ORDER_DATA='{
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

test_endpoint "Send Order Notification (Email + SMS)" "POST" "/v1/notifications/order" "$ORDER_DATA"

# Test payment notification
echo "==================================="
echo "Payment Notifications"
echo "==================================="
echo ""

PAYMENT_DATA='{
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

test_endpoint "Send Payment Notification" "POST" "/v1/notifications/payment" "$PAYMENT_DATA"

# Test shipment notification
echo "==================================="
echo "Shipment Notifications"
echo "==================================="
echo ""

SHIPMENT_DATA='{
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

test_endpoint "Send Shipment Notification" "POST" "/v1/notifications/shipment" "$SHIPMENT_DATA"

# Test query endpoints
echo "==================================="
echo "Query Notifications"
echo "==================================="
echo ""

test_endpoint "Get All Notifications" "GET" "/v1/notifications?page=1&page_size=10"
test_endpoint "Get Notifications by Customer" "GET" "/v1/notifications?customer_id=CUST001"
test_endpoint "Get Notifications by Order" "GET" "/v1/notifications?reference_id=ORD001"

# Test statistics
echo "==================================="
echo "Statistics"
echo "==================================="
echo ""

test_endpoint "Get Notification Statistics" "GET" "/v1/notifications/stats"

# Test metrics
echo "==================================="
echo "Metrics (Prometheus format)"
echo "==================================="
echo ""

echo -e "${BLUE}Fetching Prometheus metrics...${NC}"
curl -s "${BASE_URL}/metrics" | grep "notifications_" | head -20
echo ""
echo "... (showing first 20 lines)"
echo ""

echo "==================================="
echo "Test Suite Complete!"
echo "==================================="
echo ""
echo "View API Documentation: ${BASE_URL}/api/docs"
echo ""
