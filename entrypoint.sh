#!/bin/bash
# This script is the entrypoint for the Docker container.
# It starts Xvfb and runs the specified Python script.
# It is used to run the scrapers in the container.
# The script path is passed as a parameter to the container.

# Start Xvfb
Xvfb :99 -screen 0 1920x1080x24 > /dev/null 2>&1 &
export DISPLAY=:99

# Check if a parameter was provided
if [ -z "$1" ]; then
  echo "Error: No scraper specified. Please provide the name of the scraper script."
  echo "Usage: docker run <image> <scraper_script>"
  exit 1
fi

# Construct the script path
SCRIPT_PATH="scrapers/$1.py"

# Check if the script exists
if [ ! -f "$SCRIPT_PATH" ]; then
  echo "Error: Script $SCRIPT_PATH not found in the scrapers directory."
  exit 1
fi

# Run the specified Python script
python "$SCRIPT_PATH"
