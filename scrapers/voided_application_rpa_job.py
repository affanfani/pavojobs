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
        await set_application_voided()
        logger.info("Application status successfully set to voided.")

        # Sending success message to Slack
        slack_util = Slack()
        slack_util.send_message(
            "Application status successfully set to voided.", "#rpa-job-alert"
        )

    except Exception as e:
        logger.error(f"Error occurred: {str(e)}")  # Log the exception details
        slack_util = Slack()
        slack_util.send_message(
            f"Error setting application status to voided: {str(e)}", "#rpa-job-alert"
        )
        raise  # Re-raise the exception to ensure the error is propagated


if __name__ == "__main__":
    try:
        asyncio.run(application_status_voided())
    except Exception as e:
        logger.error(f"Critical error in application status voided process: {str(e)}")
