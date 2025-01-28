#Script to test the dockerfile and entrypoint

import os
import sys
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.append(project_root)

from utils.logging import Logger

logger = Logger(level=os.environ.get("ENV", "LOCAL"))

def main():
    """test function to verify cron scripts execution"""
    message = "Cron script is working from the cron folder"
    print(message)
    logger.info(message)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Error in cron test script: {e}")
        raise 
