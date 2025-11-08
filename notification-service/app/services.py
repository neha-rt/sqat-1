"""Business logic for Notification Service"""
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

from app.models import db, NotificationLog
from app.providers import email_provider, sms_provider, templates
from app.utils import (
    generate_notification_id,
    validate_email,
    validate_phone,
    sanitize_string,
    mask_pii
)
from app.metrics import (
    track_notification_sent,
    track_notification_failed,
    track_send_duration,
    active_notifications
)


logger = logging.getLogger(__name__)


class NotificationService:
    """Service for handling notification operations"""
    
    def __init__(self):
        self.db = db
        self.email_provider = email_provider
        self.sms_provider = sms_provider
        self.templates = templates
    
    def send_order_notification(self, data: Dict[str, Any]) -> NotificationLog:
        """
        Send order-related notification
        
        Args:
            data: {
                'order_id': str,
                'customer_id': str,
                'email': str (optional),
                'phone': str (optional),
                'notification_type': str (ORDER_CONFIRMED, ORDER_CANCELLED, etc.),
                'order_details': dict
            }
        
        Returns:
            NotificationLog object
        """
        # Validate inputs
        self._validate_order_notification_input(data)
        
        order_id = data['order_id']
        customer_id = data['customer_id']
        notification_type = data['notification_type']
        order_details = data.get('order_details', {})
        order_details['order_id'] = order_id
        
        email = data.get('email')
        phone = data.get('phone')
        
        # Send email notification
        if email:
            self._send_order_email(
                order_id,
                customer_id,
                email,
                notification_type,
                order_details
            )
        
        # Send SMS notification
        if phone:
            self._send_order_sms(
                order_id,
                customer_id,
                phone,
                notification_type,
                order_details
            )
        
        # If neither email nor phone, raise error
        if not email and not phone:
            raise ValueError("At least one of email or phone must be provided")
        
        # Return the most recent notification
        notifications, _ = self.db.get_notifications(
            reference_id=order_id,
            page=1,
            page_size=1
        )
        
        return notifications[0] if notifications else None
    
    def send_payment_notification(self, data: Dict[str, Any]) -> NotificationLog:
        """
        Send payment-related notification
        
        Args:
            data: {
                'payment_id': str,
                'order_id': str,
                'customer_id': str,
                'email': str (optional),
                'phone': str (optional),
                'notification_type': str (PAYMENT_SUCCESS, PAYMENT_FAILED, etc.),
                'payment_details': dict
            }
        
        Returns:
            NotificationLog object
        """
        # Validate inputs
        self._validate_payment_notification_input(data)
        
        payment_id = data['payment_id']
        order_id = data['order_id']
        customer_id = data['customer_id']
        notification_type = data['notification_type']
        payment_details = data.get('payment_details', {})
        payment_details['payment_id'] = payment_id
        payment_details['order_id'] = order_id
        
        email = data.get('email')
        phone = data.get('phone')
        
        # Send email notification
        if email:
            self._send_payment_email(
                payment_id,
                customer_id,
                email,
                notification_type,
                payment_details
            )
        
        # Send SMS notification
        if phone:
            self._send_payment_sms(
                payment_id,
                customer_id,
                phone,
                notification_type,
                payment_details
            )
        
        # If neither email nor phone, raise error
        if not email and not phone:
            raise ValueError("At least one of email or phone must be provided")
        
        # Return the most recent notification
        notifications, _ = self.db.get_notifications(
            reference_id=payment_id,
            page=1,
            page_size=1
        )
        
        return notifications[0] if notifications else None
    
    def send_shipment_notification(self, data: Dict[str, Any]) -> NotificationLog:
        """
        Send shipment-related notification
        
        Args:
            data: {
                'shipment_id': str,
                'order_id': str,
                'customer_id': str,
                'email': str (optional),
                'phone': str (optional),
                'notification_type': str (SHIPMENT_CREATED, SHIPMENT_DELIVERED, etc.),
                'shipment_details': dict
            }
        
        Returns:
            NotificationLog object
        """
        # Validate inputs
        self._validate_shipment_notification_input(data)
        
        shipment_id = data['shipment_id']
        order_id = data['order_id']
        customer_id = data['customer_id']
        notification_type = data['notification_type']
        shipment_details = data.get('shipment_details', {})
        shipment_details['shipment_id'] = shipment_id
        shipment_details['order_id'] = order_id
        
        email = data.get('email')
        phone = data.get('phone')
        
        # Send email notification
        if email:
            self._send_shipment_email(
                shipment_id,
                customer_id,
                email,
                notification_type,
                shipment_details
            )
        
        # Send SMS notification
        if phone:
            self._send_shipment_sms(
                shipment_id,
                customer_id,
                phone,
                notification_type,
                shipment_details
            )
        
        # If neither email nor phone, raise error
        if not email and not phone:
            raise ValueError("At least one of email or phone must be provided")
        
        # Return the most recent notification
        notifications, _ = self.db.get_notifications(
            reference_id=shipment_id,
            page=1,
            page_size=1
        )
        
        return notifications[0] if notifications else None
    
    def _send_order_email(
        self,
        order_id: str,
        customer_id: str,
        email: str,
        notification_type: str,
        order_details: Dict[str, Any]
    ):
        """Send order email notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get email template
            if notification_type == 'ORDER_CONFIRMED':
                subject, body, html_body = self.templates.get_order_confirmed_email(order_details)
            else:
                subject = f"Order Update - {notification_type}"
                body = f"Order {order_id} status: {notification_type}"
                html_body = None
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=order_id,
                reference_type='ORDER',
                notification_type=notification_type,
                channel='email',
                recipient=email,
                subject=subject,
                content=body,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send email
            with track_send_duration(notification_type, 'email'):
                result = self.email_provider.send_email(email, subject, body, html_body)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'email', 'success')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.info(f"Order email sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'email', 'provider_error')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.error(f"Failed to send order email: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def _send_order_sms(
        self,
        order_id: str,
        customer_id: str,
        phone: str,
        notification_type: str,
        order_details: Dict[str, Any]
    ):
        """Send order SMS notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get SMS template
            if notification_type == 'ORDER_CONFIRMED':
                message = self.templates.get_order_confirmed_sms(order_details)
            else:
                message = f"Order {order_id} status: {notification_type}"
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=order_id,
                reference_type='ORDER',
                notification_type=notification_type,
                channel='sms',
                recipient=phone,
                content=message,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send SMS
            with track_send_duration(notification_type, 'sms'):
                result = self.sms_provider.send_sms(phone, message)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'sms', 'success')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.info(f"Order SMS sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'sms', 'provider_error')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.error(f"Failed to send order SMS: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def _send_payment_email(
        self,
        payment_id: str,
        customer_id: str,
        email: str,
        notification_type: str,
        payment_details: Dict[str, Any]
    ):
        """Send payment email notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get email template
            if notification_type == 'PAYMENT_SUCCESS':
                subject, body, html_body = self.templates.get_payment_success_email(payment_details)
            else:
                subject = f"Payment Update - {notification_type}"
                body = f"Payment {payment_id} status: {notification_type}"
                html_body = None
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=payment_id,
                reference_type='PAYMENT',
                notification_type=notification_type,
                channel='email',
                recipient=email,
                subject=subject,
                content=body,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send email
            with track_send_duration(notification_type, 'email'):
                result = self.email_provider.send_email(email, subject, body, html_body)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'email', 'success')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.info(f"Payment email sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'email', 'provider_error')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.error(f"Failed to send payment email: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def _send_payment_sms(
        self,
        payment_id: str,
        customer_id: str,
        phone: str,
        notification_type: str,
        payment_details: Dict[str, Any]
    ):
        """Send payment SMS notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get SMS template
            if notification_type == 'PAYMENT_SUCCESS':
                message = self.templates.get_payment_success_sms(payment_details)
            else:
                message = f"Payment {payment_id} status: {notification_type}"
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=payment_id,
                reference_type='PAYMENT',
                notification_type=notification_type,
                channel='sms',
                recipient=phone,
                content=message,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send SMS
            with track_send_duration(notification_type, 'sms'):
                result = self.sms_provider.send_sms(phone, message)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'sms', 'success')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.info(f"Payment SMS sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'sms', 'provider_error')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.error(f"Failed to send payment SMS: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def _send_shipment_email(
        self,
        shipment_id: str,
        customer_id: str,
        email: str,
        notification_type: str,
        shipment_details: Dict[str, Any]
    ):
        """Send shipment email notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get email template
            if notification_type == 'SHIPMENT_CREATED':
                subject, body, html_body = self.templates.get_shipment_created_email(shipment_details)
            else:
                subject = f"Shipment Update - {notification_type}"
                body = f"Shipment {shipment_id} status: {notification_type}"
                html_body = None
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=shipment_id,
                reference_type='SHIPMENT',
                notification_type=notification_type,
                channel='email',
                recipient=email,
                subject=subject,
                content=body,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send email
            with track_send_duration(notification_type, 'email'):
                result = self.email_provider.send_email(email, subject, body, html_body)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'email', 'success')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.info(f"Shipment email sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'email', 'provider_error')
                
                masked_data = mask_pii({'email': email, 'customer_id': customer_id})
                logger.error(f"Failed to send shipment email: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def _send_shipment_sms(
        self,
        shipment_id: str,
        customer_id: str,
        phone: str,
        notification_type: str,
        shipment_details: Dict[str, Any]
    ):
        """Send shipment SMS notification"""
        active_notifications.inc()
        
        try:
            notification_id = generate_notification_id()
            
            # Get SMS template
            if notification_type == 'SHIPMENT_CREATED':
                message = self.templates.get_shipment_created_sms(shipment_details)
            else:
                message = f"Shipment {shipment_id} status: {notification_type}"
            
            # Create notification log
            notification = NotificationLog(
                notification_id=notification_id,
                customer_id=customer_id,
                reference_id=shipment_id,
                reference_type='SHIPMENT',
                notification_type=notification_type,
                channel='sms',
                recipient=phone,
                content=message,
                status='PENDING'
            )
            
            self.db.save_notification(notification)
            
            # Send SMS
            with track_send_duration(notification_type, 'sms'):
                result = self.sms_provider.send_sms(phone, message)
            
            if result['success']:
                self.db.update_notification_status(
                    notification_id,
                    'SENT',
                    sent_at=datetime.utcnow()
                )
                track_notification_sent(notification_type, 'sms', 'success')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.info(f"Shipment SMS sent successfully: {masked_data}")
            else:
                self.db.update_notification_status(
                    notification_id,
                    'FAILED',
                    error_message=result.get('error')
                )
                track_notification_failed(notification_type, 'sms', 'provider_error')
                
                masked_data = mask_pii({'phone': phone, 'customer_id': customer_id})
                logger.error(f"Failed to send shipment SMS: {masked_data}, error: {result.get('error')}")
        
        finally:
            active_notifications.dec()
    
    def get_notification(self, notification_id: str) -> Optional[NotificationLog]:
        """Get notification by ID"""
        return self.db.get_notification(notification_id)
    
    def get_notifications(
        self,
        customer_id: Optional[str] = None,
        reference_id: Optional[str] = None,
        notification_type: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[NotificationLog], int]:
        """Get notifications with filters"""
        return self.db.get_notifications(
            customer_id=customer_id,
            reference_id=reference_id,
            notification_type=notification_type,
            status=status,
            page=page,
            page_size=page_size
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get notification statistics"""
        return self.db.get_stats()
    
    def _validate_order_notification_input(self, data: Dict[str, Any]):
        """Validate order notification input"""
        required_fields = ['order_id', 'customer_id', 'notification_type']
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        email = data.get('email')
        phone = data.get('phone')
        
        if email and not validate_email(email):
            raise ValueError(f"Invalid email format: {email}")
        
        if phone and not validate_phone(phone):
            raise ValueError(f"Invalid phone format: {phone}")
    
    def _validate_payment_notification_input(self, data: Dict[str, Any]):
        """Validate payment notification input"""
        required_fields = ['payment_id', 'order_id', 'customer_id', 'notification_type']
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        email = data.get('email')
        phone = data.get('phone')
        
        if email and not validate_email(email):
            raise ValueError(f"Invalid email format: {email}")
        
        if phone and not validate_phone(phone):
            raise ValueError(f"Invalid phone format: {phone}")
    
    def _validate_shipment_notification_input(self, data: Dict[str, Any]):
        """Validate shipment notification input"""
        required_fields = ['shipment_id', 'order_id', 'customer_id', 'notification_type']
        
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        email = data.get('email')
        phone = data.get('phone')
        
        if email and not validate_email(email):
            raise ValueError(f"Invalid email format: {email}")
        
        if phone and not validate_phone(phone):
            raise ValueError(f"Invalid phone format: {phone}")


# Global service instance
notification_service = NotificationService()
