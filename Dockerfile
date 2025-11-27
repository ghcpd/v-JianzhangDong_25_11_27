FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY inputs.py .
COPY input_backup.py .

# Create logs directory
RUN mkdir -p logs

# Set environment variables for secrets (should be overridden at runtime)
ENV THIRD_PARTY_API_KEY=""
ENV DB_PASSWORD=""
ENV JWT_SECRET=""

# Expose port
EXPOSE 5000

# Run the application
CMD ["python", "inputs.py"]
