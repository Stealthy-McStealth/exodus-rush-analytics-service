# Exodus Rush Analytics Service - Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY events.py .

# Create non-root user for security
RUN useradd -m -u 1000 analytics && chown -R analytics:analytics /app
USER analytics

# Expose port
EXPOSE 8084

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8084/health')"

# Run with gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:8084", "--workers", "4", "--threads", "2", "--timeout", "60", "app:app"]
