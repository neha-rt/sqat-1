"""Utility functions for Notification Service"""
import re
import hashlib
from typing import Any, Dict
from datetime import datetime
import uuid


def generate_notification_id() -> str:
    """Generate unique notification ID"""
    return f"NOTIF{uuid.uuid4().hex[:12].upper()}"


def mask_email(email: str) -> str:
    """Mask email for PII protection"""
    if not email or '@' not in email:
        return '***'
    
    local, domain = email.split('@', 1)
    
    if len(local) <= 2:
        masked_local = local[0] + '***'
    else:
        masked_local = local[0] + '***' + local[-1]
    
    return f"{masked_local}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask phone number for PII protection"""
    if not phone:
        return '***'
    
    # Keep last 4 digits
    if len(phone) <= 4:
        return '***'
    
    return '***' + phone[-4:]


def mask_pii(data: Dict[str, Any]) -> Dict[str, Any]:
    """Mask PII fields in dictionary"""
    masked = data.copy()
    
    if 'email' in masked:
        masked['email'] = mask_email(masked['email'])
    
    if 'phone' in masked:
        masked['phone'] = mask_phone(masked['phone'])
    
    if 'recipient' in masked:
        # Determine if it's email or phone
        if '@' in str(masked['recipient']):
            masked['recipient'] = mask_email(masked['recipient'])
        else:
            masked['recipient'] = mask_phone(masked['recipient'])
    
    return masked


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate phone format (E.164 format)"""
    pattern = r'^\+?[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone))


def sanitize_string(text: str, max_length: int = 1000) -> str:
    """Sanitize string input"""
    if not text:
        return ''
    
    # Remove control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
    
    # Limit length
    if len(text) > max_length:
        text = text[:max_length]
    
    return text.strip()


def format_timestamp(dt: datetime) -> str:
    """Format datetime to ISO 8601"""
    return dt.isoformat() + 'Z' if dt else None


def parse_timestamp(timestamp_str: str) -> datetime:
    """Parse ISO 8601 timestamp"""
    try:
        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return None


def create_error_response(code: str, message: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
    """Create standardized error response"""
    error = {
        'error': {
            'code': code,
            'message': message,
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }
    }
    
    if details:
        error['error']['details'] = details
    
    return error


def create_success_response(data: Any, message: str = None) -> Dict[str, Any]:
    """Create standardized success response"""
    response = {
        'success': True,
        'data': data
    }
    
    if message:
        response['message'] = message
    
    return response


def create_pagination_metadata(page: int, page_size: int, total: int) -> Dict[str, Any]:
    """Create pagination metadata"""
    total_pages = (total + page_size - 1) // page_size
    
    return {
        'page': page,
        'page_size': page_size,
        'total': total,
        'total_pages': total_pages,
        'has_next': page < total_pages,
        'has_prev': page > 1
    }
