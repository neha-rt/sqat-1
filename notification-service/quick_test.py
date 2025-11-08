#!/usr/bin/env python3
"""Simple test script to validate the Notification Service"""

import requests
import json

BASE_URL = "http://localhost:5005"

def print_response(name, response):
    """Print formatted response"""
    print(f"\n{'='*60}")
    print(f"Test: {name}")
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    print('='*60)

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    return response.status_code == 200

def test_order_notification():
    """Test order notification"""
    data = {
        "order_id": "ORD001",
        "customer_id": "CUST001",
        "email": "john.doe@example.com",
        "phone": "+1234567890",
        "notification_type": "ORDER_CONFIRMED",
        "order_details": {
            "total": 299.99,
            "items": 5
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/v1/notifications/order",
        json=data
    )
    print_response("Order Notification", response)
    return response.status_code == 201

def test_get_notifications():
    """Test get notifications"""
    response = requests.get(f"{BASE_URL}/v1/notifications?customer_id=CUST001")
    print_response("Get Notifications", response)
    return response.status_code == 200

def main():
    """Run tests"""
    print("\n" + "="*60)
    print("Notification Service - Quick Test")
    print("="*60)
    
    tests = [
        ("Health Check", test_health),
        ("Order Notification", test_order_notification),
        ("Get Notifications", test_get_notifications),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} failed with error: {str(e)}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("Test Results Summary")
    print("="*60)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
