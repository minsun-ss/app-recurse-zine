FROM python:3.12-slim

RUN apt-get update && apt-get install -y \
    libpango-1.0-0 \
    libharfbuzz0b \
    libpangoft2-1.0-0 \
    libfontconfig1 \
    ghostscript \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy dependency files
COPY . .

# Install dependencies with uv
RUN uv sync --frozen --no-cache

# Copy application code
COPY . .

EXPOSE 8080

# Run with uv
CMD ["uv", "run", "rczine", "app"]
