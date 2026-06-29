FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=7860 \
    PYTHONPATH=/home/user/app

# Install system dependencies required for building psycopg2 and other tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user (Hugging Face Spaces runs with UID 1000)
RUN useradd -m -u 1000 user
WORKDIR /home/user/app

# Copy requirements first to leverage caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files and change ownership
COPY . .
RUN chown -y user:user /home/user/app || true

# Switch to the non-root user
USER user

# Expose the port (Hugging Face Spaces exposes 7860 by default)
EXPOSE 7860

# Run migrations and start gunicorn
CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:7860 credit_scoring.wsgi:application"]
