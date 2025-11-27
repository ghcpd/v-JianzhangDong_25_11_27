FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tar \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY inputs.py .
COPY input_backup.py .

# Set environment variables (these should be overridden at runtime)
ENV THIRD_PARTY_API_KEY="" \
    DB_PASSWORD="" \
    JWT_SECRET="" \
    ALLOWED_DOMAINS="example.com,api.example.com"

# Expose port (if needed for testing)
EXPOSE 5000

# Default command
CMD ["python", "inputs.py"]
