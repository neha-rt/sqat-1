"""Notification providers (mock implementations for local testing)"""
import time
import random
from typing import Dict, Any
from datetime import datetime
from app.config import config
import logging


logger = logging.getLogger(__name__)


class MockEmailProvider:
    """Mock email provider for local testing"""
    
    def __init__(self):
        self.from_address = config.EMAIL_FROM
        self.sent_emails = []  # Store for testing
    
    def send_email(
        self,
        to_address: str,
        subject: str,
        body: str,
        html_body: str = None
    ) -> Dict[str, Any]:
        """
        Simulate sending an email
        Returns: {'success': bool, 'message_id': str, 'error': str}
        """
        # Simulate network delay
        time.sleep(random.uniform(0.05, 0.15))
        
        # Simulate 95% success rate
        success = random.random() < 0.95
        
        if success:
            message_id = f"MSG{random.randint(100000, 999999)}"
            
            # Store for testing
            self.sent_emails.append({
                'to': to_address,
                'subject': subject,
                'body': body,
                'html_body': html_body,
                'message_id': message_id,
                'sent_at': datetime.utcnow()
            })
            
            logger.info(f"[MOCK] Email sent to {to_address}: {subject} (Message ID: {message_id})")
            
            return {
                'success': True,
                'message_id': message_id,
                'provider': 'MockEmailProvider'
            }
        else:
            error = "Simulated delivery failure"
            logger.error(f"[MOCK] Failed to send email to {to_address}: {error}")
            
            return {
                'success': False,
                'error': error,
                'provider': 'MockEmailProvider'
            }
    
    def get_sent_emails(self):
        """Get list of sent emails (for testing)"""
        return self.sent_emails


class MockSMSProvider:
    """Mock SMS provider for local testing"""
    
    def __init__(self):
        self.from_number = config.SMS_FROM
        self.sent_sms = []  # Store for testing
    
    def send_sms(
        self,
        to_number: str,
        message: str
    ) -> Dict[str, Any]:
        """
        Simulate sending an SMS
        Returns: {'success': bool, 'message_id': str, 'error': str}
        """
        # Simulate network delay
        time.sleep(random.uniform(0.05, 0.15))
        
        # Simulate 95% success rate
        success = random.random() < 0.95
        
        if success:
            message_id = f"SMS{random.randint(100000, 999999)}"
            
            # Store for testing
            self.sent_sms.append({
                'to': to_number,
                'message': message,
                'message_id': message_id,
                'sent_at': datetime.utcnow()
            })
            
            logger.info(f"[MOCK] SMS sent to {to_number} (Message ID: {message_id})")
            
            return {
                'success': True,
                'message_id': message_id,
                'provider': 'MockSMSProvider'
            }
        else:
            error = "Simulated delivery failure"
            logger.error(f"[MOCK] Failed to send SMS to {to_number}: {error}")
            
            return {
                'success': False,
                'error': error,
                'provider': 'MockSMSProvider'
            }
    
    def get_sent_sms(self):
        """Get list of sent SMS (for testing)"""
        return self.sent_sms


class NotificationTemplates:
    """Email and SMS templates"""
    
    @staticmethod
    def get_order_confirmed_email(order_details: Dict[str, Any]) -> tuple:
        """Get order confirmed email template"""
        subject = f"Order Confirmed - Order #{order_details.get('order_id', 'N/A')}"
        
        body = f"""
Dear Customer,

Your order has been confirmed!

Order ID: {order_details.get('order_id', 'N/A')}
Total: ${order_details.get('total', 0):.2f}
Items: {order_details.get('items', 0)}
Date: {order_details.get('order_date', 'N/A')}

Thank you for your purchase!

Best regards,
E-commerce Team
        """
        
        html_body = f"""
<html>
<body style="font-family: Arial, sans-serif;">
    <h2>Order Confirmed!</h2>
    <p>Dear Customer,</p>
    <p>Your order has been confirmed.</p>
    <table style="border-collapse: collapse; margin: 20px 0;">
        <tr><td><strong>Order ID:</strong></td><td>{order_details.get('order_id', 'N/A')}</td></tr>
        <tr><td><strong>Total:</strong></td><td>${order_details.get('total', 0):.2f}</td></tr>
        <tr><td><strong>Items:</strong></td><td>{order_details.get('items', 0)}</td></tr>
        <tr><td><strong>Date:</strong></td><td>{order_details.get('order_date', 'N/A')}</td></tr>
    </table>
    <p>Thank you for your purchase!</p>
    <p>Best regards,<br>E-commerce Team</p>
</body>
</html>
        """
        
        return subject, body, html_body
    
    @staticmethod
    def get_order_confirmed_sms(order_details: Dict[str, Any]) -> str:
        """Get order confirmed SMS template"""
        return f"Order #{order_details.get('order_id', 'N/A')} confirmed. Total: ${order_details.get('total', 0):.2f}. Thank you!"
    
    @staticmethod
    def get_payment_success_email(payment_details: Dict[str, Any]) -> tuple:
        """Get payment success email template"""
        subject = f"Payment Received - Order #{payment_details.get('order_id', 'N/A')}"
        
        body = f"""
Dear Customer,

We have received your payment.

Payment ID: {payment_details.get('payment_id', 'N/A')}
Order ID: {payment_details.get('order_id', 'N/A')}
Amount: ${payment_details.get('amount', 0):.2f}
Method: {payment_details.get('method', 'N/A')}

Your order is being processed.

Best regards,
E-commerce Team
        """
        
        html_body = f"""
<html>
<body style="font-family: Arial, sans-serif;">
    <h2>Payment Received!</h2>
    <p>Dear Customer,</p>
    <p>We have received your payment.</p>
    <table style="border-collapse: collapse; margin: 20px 0;">
        <tr><td><strong>Payment ID:</strong></td><td>{payment_details.get('payment_id', 'N/A')}</td></tr>
        <tr><td><strong>Order ID:</strong></td><td>{payment_details.get('order_id', 'N/A')}</td></tr>
        <tr><td><strong>Amount:</strong></td><td>${payment_details.get('amount', 0):.2f}</td></tr>
        <tr><td><strong>Method:</strong></td><td>{payment_details.get('method', 'N/A')}</td></tr>
    </table>
    <p>Your order is being processed.</p>
    <p>Best regards,<br>E-commerce Team</p>
</body>
</html>
        """
        
        return subject, body, html_body
    
    @staticmethod
    def get_payment_success_sms(payment_details: Dict[str, Any]) -> str:
        """Get payment success SMS template"""
        return f"Payment received for Order #{payment_details.get('order_id', 'N/A')}. Amount: ${payment_details.get('amount', 0):.2f}"
    
    @staticmethod
    def get_shipment_created_email(shipment_details: Dict[str, Any]) -> tuple:
        """Get shipment created email template"""
        subject = f"Your Order Has Shipped - Tracking #{shipment_details.get('tracking_number', 'N/A')}"
        
        body = f"""
Dear Customer,

Your order has been shipped!

Shipment ID: {shipment_details.get('shipment_id', 'N/A')}
Order ID: {shipment_details.get('order_id', 'N/A')}
Carrier: {shipment_details.get('carrier', 'N/A')}
Tracking Number: {shipment_details.get('tracking_number', 'N/A')}
Estimated Delivery: {shipment_details.get('estimated_delivery', 'N/A')}

You can track your package using the tracking number above.

Best regards,
E-commerce Team
        """
        
        html_body = f"""
<html>
<body style="font-family: Arial, sans-serif;">
    <h2>Your Order Has Shipped!</h2>
    <p>Dear Customer,</p>
    <p>Your order has been shipped.</p>
    <table style="border-collapse: collapse; margin: 20px 0;">
        <tr><td><strong>Shipment ID:</strong></td><td>{shipment_details.get('shipment_id', 'N/A')}</td></tr>
        <tr><td><strong>Order ID:</strong></td><td>{shipment_details.get('order_id', 'N/A')}</td></tr>
        <tr><td><strong>Carrier:</strong></td><td>{shipment_details.get('carrier', 'N/A')}</td></tr>
        <tr><td><strong>Tracking Number:</strong></td><td>{shipment_details.get('tracking_number', 'N/A')}</td></tr>
        <tr><td><strong>Estimated Delivery:</strong></td><td>{shipment_details.get('estimated_delivery', 'N/A')}</td></tr>
    </table>
    <p>You can track your package using the tracking number above.</p>
    <p>Best regards,<br>E-commerce Team</p>
</body>
</html>
        """
        
        return subject, body, html_body
    
    @staticmethod
    def get_shipment_created_sms(shipment_details: Dict[str, Any]) -> str:
        """Get shipment created SMS template"""
        return f"Order #{shipment_details.get('order_id', 'N/A')} shipped via {shipment_details.get('carrier', 'N/A')}. Track: {shipment_details.get('tracking_number', 'N/A')}"


# Global provider instances
email_provider = MockEmailProvider() if config.ENABLE_MOCK_PROVIDERS else None
sms_provider = MockSMSProvider() if config.ENABLE_MOCK_PROVIDERS else None
templates = NotificationTemplates()
