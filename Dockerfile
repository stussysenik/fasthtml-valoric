# StoryFrames — production Dockerfile
# Usage: docker build -t storyframes . && docker run -p 8000:8000 --env-file .env.local storyframes

FROM python:3.12-slim

WORKDIR /app

# Install uv for fast, deterministic package management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy dependency manifests first (layer caching)
COPY pyproject.toml uv.lock requirements.txt ./

# Install dependencies into the system Python (no venv needed in a container)
RUN uv pip install --system --no-cache -r requirements.txt

# Copy application code
COPY . .

# Ensure data directory exists for SQLite
RUN mkdir -p data

# Non-root user for security
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/')" || exit 1

# Run with uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
