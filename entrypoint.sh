#!/bin/bash
# This script is the entrypoint for the Docker container.
# It starts Xvfb and runs the specified Python script.
# It can run scripts from either scrapers/ or crons/ directory.

# Start Xvfb
Xvfb :99 -screen 0 1920x1080x24 > /dev/null 2>&1 &
export DISPLAY=:99

# Add the current directory to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/app"

# Check if a parameter was provided
if [ -z "$1" ]; then
  echo "Error: No script specified. Please provide the name of the script."
  echo "Usage: docker run <image> <script_name>"
  exit 1
fi

# First try scrapers directory (for backward compatibility)
SCRIPT_PATH="scrapers/$1.py"

# If not in scrapers, check crons directory
if [ ! -f "$SCRIPT_PATH" ]; then
  SCRIPT_PATH="crons/$1.py"
fi

# Check if the script exists in either directory
if [ ! -f "$SCRIPT_PATH" ]; then
  echo "Error: Script $1.py not found in either scrapers/ or crons/ directory."
  exit 1
fi

echo "Running script: $SCRIPT_PATH"

# Run the specified Python script
python "$SCRIPT_PATH"
