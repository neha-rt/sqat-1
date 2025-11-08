"""API routes for Notification Service"""
from flask import Blueprint, request, jsonify
from typing import Dict, Any
import logging

from app.services import notification_service
from app.utils import create_error_response, create_success_response, create_pagination_metadata
from app.config import config


logger = logging.getLogger(__name__)

# Create blueprint
api_v1 = Blueprint('api_v1', __name__, url_prefix='/v1')


@api_v1.route('/notifications/order', methods=['POST'])
def send_order_notification():
    """
    Send order notification
    ---
    tags:
      - Notifications
    summary: Send order notification
    description: Send email/SMS notification for order events
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - order_id
              - customer_id
              - notification_type
            properties:
              order_id:
                type: string
                example: "ORD001"
              customer_id:
                type: string
                example: "CUST001"
              email:
                type: string
                format: email
                example: "customer@example.com"
              phone:
                type: string
                example: "+1234567890"
              notification_type:
                type: string
                enum: [ORDER_CONFIRMED, ORDER_CANCELLED, ORDER_UPDATED]
                example: "ORDER_CONFIRMED"
              order_details:
                type: object
                properties:
                  total:
                    type: number
                    example: 299.99
                  items:
                    type: integer
                    example: 5
                  order_date:
                    type: string
                    format: date-time
    responses:
      201:
        description: Notification sent successfully
      400:
        description: Invalid input
      500:
        description: Internal server error
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(create_error_response(
                'VALIDATION_ERROR',
                'Request body is required'
            )), 400
        
        # Send notification
        notification = notification_service.send_order_notification(data)
        
        if notification:
            return jsonify(create_success_response(
                notification.to_dict(),
                'Order notification sent successfully'
            )), 201
        else:
            return jsonify(create_error_response(
                'INTERNAL_ERROR',
                'Failed to send notification'
            )), 500
    
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify(create_error_response(
            'VALIDATION_ERROR',
            str(e)
        )), 400
    
    except Exception as e:
        logger.error(f"Error sending order notification: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500


@api_v1.route('/notifications/payment', methods=['POST'])
def send_payment_notification():
    """
    Send payment notification
    ---
    tags:
      - Notifications
    summary: Send payment notification
    description: Send email/SMS notification for payment events
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - payment_id
              - order_id
              - customer_id
              - notification_type
            properties:
              payment_id:
                type: string
                example: "PAY001"
              order_id:
                type: string
                example: "ORD001"
              customer_id:
                type: string
                example: "CUST001"
              email:
                type: string
                format: email
                example: "customer@example.com"
              phone:
                type: string
                example: "+1234567890"
              notification_type:
                type: string
                enum: [PAYMENT_SUCCESS, PAYMENT_FAILED, PAYMENT_REFUNDED]
                example: "PAYMENT_SUCCESS"
              payment_details:
                type: object
                properties:
                  amount:
                    type: number
                    example: 299.99
                  method:
                    type: string
                    example: "CREDIT_CARD"
    responses:
      201:
        description: Notification sent successfully
      400:
        description: Invalid input
      500:
        description: Internal server error
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(create_error_response(
                'VALIDATION_ERROR',
                'Request body is required'
            )), 400
        
        # Send notification
        notification = notification_service.send_payment_notification(data)
        
        if notification:
            return jsonify(create_success_response(
                notification.to_dict(),
                'Payment notification sent successfully'
            )), 201
        else:
            return jsonify(create_error_response(
                'INTERNAL_ERROR',
                'Failed to send notification'
            )), 500
    
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify(create_error_response(
            'VALIDATION_ERROR',
            str(e)
        )), 400
    
    except Exception as e:
        logger.error(f"Error sending payment notification: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500


@api_v1.route('/notifications/shipment', methods=['POST'])
def send_shipment_notification():
    """
    Send shipment notification
    ---
    tags:
      - Notifications
    summary: Send shipment notification
    description: Send email/SMS notification for shipment events
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - shipment_id
              - order_id
              - customer_id
              - notification_type
            properties:
              shipment_id:
                type: string
                example: "SHIP001"
              order_id:
                type: string
                example: "ORD001"
              customer_id:
                type: string
                example: "CUST001"
              email:
                type: string
                format: email
                example: "customer@example.com"
              phone:
                type: string
                example: "+1234567890"
              notification_type:
                type: string
                enum: [SHIPMENT_CREATED, SHIPMENT_IN_TRANSIT, SHIPMENT_DELIVERED]
                example: "SHIPMENT_CREATED"
              shipment_details:
                type: object
                properties:
                  tracking_number:
                    type: string
                    example: "TRK123456"
                  carrier:
                    type: string
                    example: "FedEx"
                  estimated_delivery:
                    type: string
                    format: date
                    example: "2025-11-15"
    responses:
      201:
        description: Notification sent successfully
      400:
        description: Invalid input
      500:
        description: Internal server error
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify(create_error_response(
                'VALIDATION_ERROR',
                'Request body is required'
            )), 400
        
        # Send notification
        notification = notification_service.send_shipment_notification(data)
        
        if notification:
            return jsonify(create_success_response(
                notification.to_dict(),
                'Shipment notification sent successfully'
            )), 201
        else:
            return jsonify(create_error_response(
                'INTERNAL_ERROR',
                'Failed to send notification'
            )), 500
    
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify(create_error_response(
            'VALIDATION_ERROR',
            str(e)
        )), 400
    
    except Exception as e:
        logger.error(f"Error sending shipment notification: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500


@api_v1.route('/notifications/<notification_id>', methods=['GET'])
def get_notification(notification_id: str):
    """
    Get notification by ID
    ---
    tags:
      - Notifications
    summary: Get notification by ID
    parameters:
      - name: notification_id
        in: path
        required: true
        schema:
          type: string
    responses:
      200:
        description: Notification details
      404:
        description: Notification not found
      500:
        description: Internal server error
    """
    try:
        notification = notification_service.get_notification(notification_id)
        
        if not notification:
            return jsonify(create_error_response(
                'NOT_FOUND',
                f'Notification {notification_id} not found'
            )), 404
        
        return jsonify(create_success_response(notification.to_dict())), 200
    
    except Exception as e:
        logger.error(f"Error getting notification: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500


@api_v1.route('/notifications', methods=['GET'])
def get_notifications():
    """
    Get notifications with filters
    ---
    tags:
      - Notifications
    summary: Get notifications
    description: Get paginated list of notifications with optional filters
    parameters:
      - name: customer_id
        in: query
        schema:
          type: string
        description: Filter by customer ID
      - name: reference_id
        in: query
        schema:
          type: string
        description: Filter by reference ID (order_id, payment_id, shipment_id)
      - name: notification_type
        in: query
        schema:
          type: string
        description: Filter by notification type
      - name: status
        in: query
        schema:
          type: string
          enum: [PENDING, SENT, FAILED]
        description: Filter by status
      - name: page
        in: query
        schema:
          type: integer
          default: 1
        description: Page number
      - name: page_size
        in: query
        schema:
          type: integer
          default: 20
        description: Number of items per page
    responses:
      200:
        description: List of notifications
      400:
        description: Invalid input
      500:
        description: Internal server error
    """
    try:
        customer_id = request.args.get('customer_id')
        reference_id = request.args.get('reference_id')
        notification_type = request.args.get('notification_type')
        status = request.args.get('status')
        
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', config.DEFAULT_PAGE_SIZE))
        
        # Validate pagination
        if page < 1:
            return jsonify(create_error_response(
                'VALIDATION_ERROR',
                'Page must be >= 1'
            )), 400
        
        if page_size < 1 or page_size > config.MAX_PAGE_SIZE:
            return jsonify(create_error_response(
                'VALIDATION_ERROR',
                f'Page size must be between 1 and {config.MAX_PAGE_SIZE}'
            )), 400
        
        # Get notifications
        notifications, total = notification_service.get_notifications(
            customer_id=customer_id,
            reference_id=reference_id,
            notification_type=notification_type,
            status=status,
            page=page,
            page_size=page_size
        )
        
        # Format response
        response_data = {
            'notifications': [n.to_dict() for n in notifications],
            'pagination': create_pagination_metadata(page, page_size, total)
        }
        
        return jsonify(create_success_response(response_data)), 200
    
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify(create_error_response(
            'VALIDATION_ERROR',
            str(e)
        )), 400
    
    except Exception as e:
        logger.error(f"Error getting notifications: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500


@api_v1.route('/notifications/stats', methods=['GET'])
def get_statistics():
    """
    Get notification statistics
    ---
    tags:
      - Notifications
    summary: Get notification statistics
    description: Get aggregated statistics about notifications
    responses:
      200:
        description: Statistics
      500:
        description: Internal server error
    """
    try:
        stats = notification_service.get_statistics()
        return jsonify(create_success_response(stats)), 200
    
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}", exc_info=True)
        return jsonify(create_error_response(
            'INTERNAL_ERROR',
            'An unexpected error occurred'
        )), 500
