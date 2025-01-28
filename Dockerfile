FROM python:3.12.7-slim

# Set environment variables to avoid interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Update packages and install dependencies
RUN apt-get update && apt-get install -y \
    xvfb \
    wget \
    unzip \
    libnss3 \
    libatk-bridge2.0-0 \
    libx11-xcb1 \
    libxcomposite1 \
    libxrandr2 \
    libgbm-dev \
    libgtk-3-0 \
    libasound2 \
    fonts-liberation \
    libappindicator3-1 \
    xdg-utils \
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Set download URLs for Chrome and ChromeDriver
ENV CHROME_URL=https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.87/linux64/chrome-linux64.zip
ENV CHROMEDRIVER_URL=https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.87/linux64/chromedriver-linux64.zip

# Create directories for Chrome and ChromeDriver
RUN mkdir -p /usr/local/chrome /usr/local/chromedriver

# Download and install Chrome
RUN wget -q $CHROME_URL -O /tmp/chrome.zip && \
    unzip /tmp/chrome.zip -d /usr/local/chrome && \
    rm /tmp/chrome.zip

# Download and install ChromeDriver
RUN wget -q $CHROMEDRIVER_URL -O /tmp/chromedriver.zip && \
    unzip /tmp/chromedriver.zip -d /usr/local/chromedriver && \
    rm /tmp/chromedriver.zip

# Add Chrome and ChromeDriver to PATH
ENV PATH="/usr/local/chrome/chrome-linux/:/usr/local/chromedriver:$PATH"

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

# Copy both scrapers and crons directories
COPY scrapers scrapers
COPY crons crons
COPY utils utils

COPY entrypoint.sh .

RUN chmod +x entrypoint.sh

# This is the script that will be run when the container is started
ENTRYPOINT ["./entrypoint.sh"]
