FROM python:3.11-slim

# Print logs right away so the docker logs can show them
# Work from the project root inside the container
ENV PYTHONUNBUFFERED = 1

WORKDIR /app

# Install the requirements first
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the files the API needs
COPY app/ ./app/
# COPY data/ /app/data/

# Start the API from the project root
CMD ["python", "-m", "app"]