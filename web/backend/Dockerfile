# Use a Python base image
FROM python:3.9-slim-buster

# Set working directory for the backend
WORKDIR /app/backend

# Install Ruby and build essentials
RUN apt-get update && apt-get install -y --no-install-recommends \
    ruby \
    ruby-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy Gemfile from the root of the repo to install imap-backup dependencies
COPY ../../Gemfile /app/Gemfile
COPY ../../imap-backup.gemspec /app/imap-backup.gemspec
WORKDIR /app
# Install bundler and then the gems
RUN gem install bundler && bundle install
WORKDIR /app/backend

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the backend application code
COPY . .

# Copy the imap-backup application code from the root
COPY ../../lib /app/lib
COPY ../../bin /app/bin

# Command to run the FastAPI application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
