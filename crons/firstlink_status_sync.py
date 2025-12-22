#Script to test the dockerfile and entrypoint

import os
import sys
import asyncio
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
sys.path.append(project_root)

from utils.data_verify import rpa_sync_firstlink_application_statuses
from utils.logging import Logger

logger = Logger(level=os.environ.get("ENV", "LOCAL"))

async def sync_firstlink_application_statuses():
    print("Starting the process of verifying the data from Firslink applications ...")
    account_response = await rpa_sync_firstlink_application_statuses()

if __name__ == "__main__":
    try:
        asyncio.run(sync_firstlink_application_statuses())
    except Exception as e:
        logger.error(f"Error in check application data process: {str(e)}")
        raise 
