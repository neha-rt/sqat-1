"""Main application entry point"""
import logging
import sys
from pythonjsonlogger import jsonlogger
from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger

from app.config import config
from app.routes import api_v1
from app.metrics import get_metrics, get_metrics_content_type
from app.models import db


def setup_logging():
    """Setup structured JSON logging"""
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # Clear existing handlers
    logger.handlers = []
    
    # Simple formatter for development
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger


def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Enable CORS
    CORS(app)
    
    # Setup logging
    logger = setup_logging()
    logger.info(f"Starting {config.SERVICE_NAME}")
    
    # Swagger configuration
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": 'apispec',
                "route": '/api/openapi.json',
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs"
    }
    
    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Notification Service API",
            "description": "E-commerce Notification Service - handles order, payment, and shipment notifications",
            "version": "1.0.0",
            "contact": {
                "name": "API Support",
                "email": "support@ecommerce.local"
            }
        },
        "host": f"localhost:{config.PORT}",
        "basePath": "/",
        "schemes": ["http"],
        "tags": [
            {
                "name": "Notifications",
                "description": "Notification management endpoints"
            },
            {
                "name": "Health",
                "description": "Health check endpoints"
            }
        ]
    }
    
    Swagger(app, config=swagger_config, template=swagger_template)
    
    # Register blueprints
    app.register_blueprint(api_v1)
    
    # Health check endpoints
    @app.route('/health', methods=['GET'])
    def health():
        """
        Health check endpoint
        ---
        tags:
          - Health
        summary: Health check
        responses:
          200:
            description: Service is healthy
        """
        return jsonify({
            'status': 'healthy',
            'service': config.SERVICE_NAME,
            'version': '1.0.0'
        }), 200
    
    @app.route('/ready', methods=['GET'])
    def ready():
        """
        Readiness check endpoint
        ---
        tags:
          - Health
        summary: Readiness check
        responses:
          200:
            description: Service is ready
          503:
            description: Service is not ready
        """
        try:
            # Check database connectivity
            stats = db.get_stats()
            
            return jsonify({
                'status': 'ready',
                'service': config.SERVICE_NAME,
                'checks': {
                    'database': 'ok'
                }
            }), 200
        except Exception as e:
            logger.error(f"Readiness check failed: {str(e)}")
            return jsonify({
                'status': 'not_ready',
                'service': config.SERVICE_NAME,
                'error': str(e)
            }), 503
    
    @app.route('/live', methods=['GET'])
    def live():
        """
        Liveness check endpoint
        ---
        tags:
          - Health
        summary: Liveness check
        responses:
          200:
            description: Service is alive
        """
        return jsonify({
            'status': 'alive',
            'service': config.SERVICE_NAME
        }), 200
    
    @app.route('/metrics', methods=['GET'])
    def metrics():
        """
        Prometheus metrics endpoint
        """
        return get_metrics(), 200, {'Content-Type': get_metrics_content_type()}
    
    @app.route('/', methods=['GET'])
    def root():
        """
        Root endpoint
        """
        return jsonify({
            'service': config.SERVICE_NAME,
            'version': '1.0.0',
            'api_version': config.API_VERSION,
            'documentation': '/api/docs',
            'health': '/health',
            'metrics': '/metrics'
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({
            'error': {
                'code': 'NOT_FOUND',
                'message': 'The requested resource was not found'
            }
        }), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        logger.error(f"Internal server error: {str(e)}", exc_info=True)
        return jsonify({
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An internal error occurred'
            }
        }), 500
    
    return app


def main():
    """Main entry point"""
    app = create_app()
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting server on {config.HOST}:{config.PORT}")
    logger.info(f"API Documentation: http://{config.HOST}:{config.PORT}/api/docs")
    logger.info(f"Health Check: http://{config.HOST}:{config.PORT}/health")
    logger.info(f"Metrics: http://{config.HOST}:{config.PORT}/metrics")
    
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )


if __name__ == '__main__':
    main()
