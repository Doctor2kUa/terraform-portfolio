# Use specific Python version
ARG PYTHON_VERSION=3.11-alpine
FROM python:${PYTHON_VERSION}

# Define build argument for APP_NAME and user ID
ARG APP_NAME
ARG PROXY_DNS_NAME
ARG UID=10001

# Set environment variables to minimize Python bytecode files and ensure unbuffered outputs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    NLTK_DATA=/app/nltk_data \
    APP_NAME=${APP_NAME}

# Set work directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt ./

# Install Python dependencies from requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Add non-privileged user
RUN adduser \
    --disabled-password \
    --gecos "" \
    --home "/nonexistent" \
    --shell "/sbin/nologin" \
    --uid "${UID}" \
    appuser

RUN mkdir -p /nonexistent && chown appuser:appuser /nonexistent

# Change to non-privileged user
#USER appuser

# Copy the whole project
COPY . ./

# Default command to run application
CMD [ "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8099" ]
