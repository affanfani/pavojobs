import os
import asyncio
from utils.data_verify import check_application_payment_records
from utils.logging import Logger
from utils.slack import Slack

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def application_payment_records():
    logger.info("Starting job for application payments records...")
    slack_util = Slack()

    try:
        # Attempt to void the application
        response = await check_application_payment_records()

        # Check the response status code
        if response.status_code == 200:
            message = "Application Payments records successfully updated."
            logger.info(message)

            # Sending success message to Slack
            slack_util.send_message(message, "#rpa-job-alert")
        else:
            # Raise an exception for non-200 status codes
            error_message = f"Unexpected status code: {response.status_code}, Response: {response.text}"
            logger.error(error_message)
            raise ValueError(error_message)

    except Exception as e:
        logger.error(f"Error occurred: {str(e)}")

        # Sending error message to Slack
        slack_util.send_message(
            f"Error setting application Payments records: {str(e)}", "#rpa-job-alert"
        )
        raise


if __name__ == "__main__":
    try:
        asyncio.run(application_payment_records())
    except Exception as e:
        logger.error(
            f"Critical error in application payments records checking process: {str(e)}"
        )
