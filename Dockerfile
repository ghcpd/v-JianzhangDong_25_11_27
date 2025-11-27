# Minimal Dockerfile to run tests
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=inputs.py

# Default command runs the test suite
CMD ["/bin/bash", "run_test.sh"]
