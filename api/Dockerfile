FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Run migrations (if available) and start server
CMD ["sh", "-c", "if [ -d 'alembic' ]; then alembic upgrade head; fi && uvicorn main:app --host 0.0.0.0 --port 8000"]
