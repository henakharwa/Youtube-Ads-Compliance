FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files first
COPY ../pyproject.toml .
COPY ../uv.lock .

# Install uv
RUN pip install uv

# Install dependencies
RUN uv pip install --system -r pyproject.toml

# Copy project
COPY .. .

EXPOSE 8000

CMD ["uvicorn", "backend.src.api.server:app", "--host", "0.0.0.0", "--port", "8000"]