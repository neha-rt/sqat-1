# Notification Service - Database Schema

## Overview
The Notification Service uses SQLite for local development (database-per-service pattern).

## Database: notifications.db

### Table: notifications_log

Stores all notification records sent by the system.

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

CREATE INDEX idx_customer_id ON notifications_log(customer_id);
CREATE INDEX idx_reference ON notifications_log(reference_id, reference_type);
CREATE INDEX idx_created_at ON notifications_log(created_at DESC);
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| notification_id | VARCHAR(50) | Unique identifier (Primary Key) |
| customer_id | VARCHAR(50) | Customer ID receiving the notification |
| reference_id | VARCHAR(50) | Reference to order/payment/shipment |
| reference_type | VARCHAR(50) | Type: ORDER, PAYMENT, SHIPMENT |
| notification_type | VARCHAR(50) | Specific event type |
| channel | VARCHAR(20) | Delivery channel: email, sms |
| recipient | VARCHAR(255) | Email address or phone number |
| subject | VARCHAR(255) | Email subject (null for SMS) |
| content | TEXT | Message body |
| status | VARCHAR(20) | PENDING, SENT, FAILED |
| error_message | TEXT | Error details if failed |
| sent_at | TIMESTAMP | When notification was sent |
| created_at | TIMESTAMP | Record creation time |

### Notification Types

#### Order Notifications
- ORDER_CONFIRMED
- ORDER_CANCELLED
- ORDER_UPDATED

#### Payment Notifications
- PAYMENT_SUCCESS
- PAYMENT_FAILED
- PAYMENT_REFUNDED

#### Shipment Notifications
- SHIPMENT_CREATED
- SHIPMENT_IN_TRANSIT
- SHIPMENT_DELIVERED

## ER Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    notifications_log                         │
├─────────────────────────────────────────────────────────────┤
│ PK  notification_id        VARCHAR(50)                       │
│     customer_id            VARCHAR(50)  [Indexed]            │
│     reference_id           VARCHAR(50)  [Indexed]            │
│     reference_type         VARCHAR(50)  [Indexed]            │
│     notification_type      VARCHAR(50)                       │
│     channel               VARCHAR(20)                        │
│     recipient             VARCHAR(255)                       │
│     subject               VARCHAR(255)                       │
│     content               TEXT                               │
│     status                VARCHAR(20)                        │
│     error_message         TEXT                               │
│     sent_at               TIMESTAMP                          │
│     created_at            TIMESTAMP     [Indexed]            │
└─────────────────────────────────────────────────────────────┘
```

## Context Map

### Data Ownership
**Notification Service owns:**
- Notification logs (complete history)
- Delivery status tracking
- Error tracking

### Read Models (Projections)
The service does NOT replicate data from other services. Instead:
- It receives customer contact info (email/phone) in each request
- It receives reference IDs (order_id, payment_id, shipment_id) for correlation
- It stores minimal customer_id for query purposes

### Inter-Service Communication
```
Order Service ─────────► Notification Service
  (POST /v1/notifications/order)
  - order_id
  - customer_id + contact info
  - order_details (for template)

Payment Service ───────► Notification Service
  (POST /v1/notifications/payment)
  - payment_id
  - order_id
  - customer_id + contact info
  - payment_details

Shipping Service ──────► Notification Service
  (POST /v1/notifications/shipment)
  - shipment_id
  - order_id
  - customer_id + contact info
  - shipment_details
```

## Sample Queries

### Get notifications for a customer
```sql
SELECT * FROM notifications_log 
WHERE customer_id = 'CUST001' 
ORDER BY created_at DESC 
LIMIT 20;
```

### Get notifications for an order
```sql
SELECT * FROM notifications_log 
WHERE reference_id = 'ORD001' 
  AND reference_type = 'ORDER';
```

### Get failed notifications
```sql
SELECT * FROM notifications_log 
WHERE status = 'FAILED' 
ORDER BY created_at DESC;
```

### Statistics by type
```sql
SELECT notification_type, COUNT(*) as count
FROM notifications_log
GROUP BY notification_type;
```

### Statistics by status
```sql
SELECT status, COUNT(*) as count
FROM notifications_log
GROUP BY status;
```

## Data Retention

For production:
- Keep notification logs for 90 days
- Archive older records to cold storage
- Implement automatic cleanup job

## PII Handling

**PII fields that require masking in logs:**
- recipient (email/phone)
- customer contact information

**Implemented:**
- PII masking in application logs
- Structured logging with masked fields
- No PII in metrics/monitoring labels
