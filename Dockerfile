# Dockerfile
# Production-grade image for the Flask demo app.
# Harness CI builds this image in the "Build and push Docker image" step
# and pushes it to DockerHub with three tags: latest, pipeline sequence id,
# and the short git commit SHA — so you can always trace a running container
# back to the exact source commit.

# ── Base image ─────────────────────────────────────────────────────────────
# python:3.12-slim is a minimal Debian image with only Python installed.
# 'slim' saves ~100 MB vs the full image, which speeds up Harness CI pulls
# and reduces the attack surface of the final container.
FROM python:3.12-slim

# ── Non-root user ──────────────────────────────────────────────────────────
# Running as root inside a container is a security risk.
# We create a dedicated user 'appuser' with no home dir and no login shell
# so that even if an attacker breaks out of the app, they land as a
# low-privilege user with no write access to system directories.
RUN adduser --disabled-password --no-create-home appuser

# ── Working directory ──────────────────────────────────────────────────────
# All subsequent COPY / RUN / CMD instructions operate relative to /app.
# Using an explicit path (not /) keeps the filesystem clean and predictable.
WORKDIR /app

# ── Copy requirements FIRST (Docker layer caching) ─────────────────────────
# Docker builds images layer by layer and caches each layer.
# Harness CI's Docker Layer Caching (DLC) feature persists these cached
# layers between pipeline runs stored in Harness-managed storage.
# By copying requirements.txt BEFORE the rest of the source code, we ensure
# that the expensive 'pip install' layer is only rebuilt when requirements.txt
# actually changes — not on every source code edit.
# This can cut build time from ~60s to ~5s on cache hits.
COPY requirements.txt .

# ── Install Python dependencies ────────────────────────────────────────────
# --no-cache-dir prevents pip from storing its download cache inside the
# image layer, keeping the image smaller.
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application source ────────────────────────────────────────────────
# Done AFTER pip install so that source changes don't invalidate the
# dependency layer (see caching note above).
COPY . .

# ── Expose port ────────────────────────────────────────────────────────────
# EXPOSE is documentation — it tells Docker (and Harness CD) which port
# the process listens on. It does NOT open a firewall hole by itself;
# you still need -p 5000:5000 on 'docker run' or a service definition in K8s.
EXPOSE 5000

# ── Switch to non-root user ────────────────────────────────────────────────
# Must come after all COPY/RUN commands (which need root to write to /app).
USER appuser

# ── Default command ────────────────────────────────────────────────────────
# Starts Flask's built-in server. For production deployments via Harness CD
# you would swap this for: gunicorn -w 4 -b 0.0.0.0:5000 app:app
CMD ["python", "app.py"]
