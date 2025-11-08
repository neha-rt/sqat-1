FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create directory for database
RUN mkdir -p /data

# Set environment variables
ENV FLASK_ENV=production
ENV PORT=5005
ENV DATABASE_PATH=/data/notifications.db
ENV ENABLE_MOCK_PROVIDERS=true

# Expose port
EXPOSE 5005

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5005/health')" || exit 1

# Run the application
CMD ["python", "-m", "app.main"]
