FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy load testing scripts
COPY locustfile.py .
COPY config.py .

# Create non-root user
RUN useradd --create-home --shell /bin/bash locust \
    && chown -R locust:locust /app
USER locust

# Expose ports
EXPOSE 8089 5557

# Run Locust
CMD ["locust", "-f", "locustfile.py", "--host", "http://api-gateway", "--web-host", "0.0.0.0"]
