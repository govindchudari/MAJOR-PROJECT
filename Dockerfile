FROM python:3.11-slim

WORKDIR /app

# Install system dependencies needed for forensic libraries & build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libewf-dev \
    libtsk-dev \
    libcairo2-dev \
    libpango1.0-dev \
    libgdk-pixbuf2.0-dev \
    libffi-dev \
    shared-mime-info \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -e .

COPY . .

EXPOSE 8000
