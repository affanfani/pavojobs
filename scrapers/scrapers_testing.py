# scrapers docker container testing script
import asyncio
from utils.logging import Logger
import os

logger = Logger(level=os.environ.get("ENV", "LOCAL"))

async def hello_world():
    logger.info("Starting Hello World RPA Job...")
    logger.info("Hello from the RPA Scraper Container!")
    logger.info("Environment: " + os.environ.get("ENVIRONMENT", "dev"))

if __name__ == "__main__":
    asyncio.run(hello_world()) 