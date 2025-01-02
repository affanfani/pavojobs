import os
import asyncio
from utils.data_verify import set_application_voided
from utils.logging import Logger
from utils.slack import Slack

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def application_status_voided():
    logger.info("Starting the process of setting application status to voided...")
    try:
        # Attempt to void the application
        response = await set_application_voided()
        message: str = "Application status successfully set to voided."
        if response.status_code == 200:
            logger.info(message)

            # Sending success message to Slack
            slack_util = Slack()
            slack_util.send_message(message, "#rpa-job-alert")

    except Exception as e:
        logger.error(f"Error occurred: {str(e)}")
        slack_util = Slack()
        slack_util.send_message(
            f"Error setting application status to voided: {str(e)}", "#rpa-job-alert"
        )
        raise


if __name__ == "__main__":
    try:
        asyncio.run(application_status_voided())
    except Exception as e:
        logger.error(f"Critical error in application status voided process: {str(e)}")
