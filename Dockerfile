# ═══════════════════════════════════════════════════════════════════
# STAGE 1: BUILDER
# This stage installs all Python dependencies.
# We do this separately so the final image doesn't include
# pip, compilers, or build tools — making it smaller and more secure.
# ═══════════════════════════════════════════════════════════════════

FROM python:3.11-slim AS builder

# Set working directory inside the container
WORKDIR /build

# Copy ONLY the requirements file first
# Why? Docker caches each step. If requirements.txt hasn't changed,
# Docker skips this step on rebuild — saving time.
COPY app/requirements.txt .

# Install Python packages into a separate directory (/install)
# so we can copy JUST the packages to the final image
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ═══════════════════════════════════════════════════════════════════
# STAGE 2: PRODUCTION
# This is the actual image that runs. It only contains:
# - Python runtime
# - Our installed packages (copied from builder)
# - Our application code
# No build tools, no pip, no cache — small and secure.
# ═══════════════════════════════════════════════════════════════════
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy installed packages from the builder stage
COPY --from=builder /install /usr/local

# Copy our application code
COPY app/ .

# The app listens on port 8000
EXPOSE 8000

# Run as non-root user for security
# (In production, you should never run as root)
USER nobody

# Start the application
# --host 0.0.0.0 means "listen on all network interfaces"
# (required for Docker — otherwise the app only listens on localhost
#  inside the container, which is unreachable from outside)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]