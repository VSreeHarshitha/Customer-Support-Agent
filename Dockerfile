FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Python environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Set Python path
ENV PYTHONPATH=/app

# Expose application ports
EXPOSE 8000 8501

# Default command
CMD ["uvicorn", "backend.main:fastapi_obj", "--host", "0.0.0.0", "--port", "8000"]