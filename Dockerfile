# start from a minimal Python 3.11 image (matches the version this project was built with).
FROM python:3.13.5-slim

# we use uv for package management everywhere else in this project, so we use it here too. This copies uv's binary straight from its own official image - no pip install uv step needed.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# everything after this happens inside /app in the container.
WORKDIR /app

# Docker caches each step. As long as requirements.txt doesn't change, this install step is skipped on future builds even if you've changed the app code - much faster rebuilds. Copying all the code first would break that cache on every single code change.
COPY requirements.txt .

RUN uv pip install --system --no-cache -r requirements.txt

COPY . .

# Streamlit's default port. Documentation only - it doesn't actually publish the port (see -p below).
EXPOSE 8501

# what runs when the container starts. --server.address=0.0.0.0 is required: Streamlit only listens on localhost by default, which is unreachable from outside the container without it.
CMD ["uv","run" , "python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0"]













