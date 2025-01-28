from .pavo_api import PavoAPI
from .logging import Logger
import os

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def get_accounts():
    url: str = "/rpa/accounts"

    pavo_api = PavoAPI()

    logger.info("get_accounts: url: %s", url)
    
    response = pavo_api.make_request(method="GET", endpoint=url)

    logger.info("get_accounts: response: %s", response)
    
    result = response.json()
    logger.info("get_accounts: result: %s", result)

    return response

async def rpa_account_details(provider_name, quote_number, account_number):
    url: str = "/rpa/job/api"
    pavo_api = PavoAPI()

    quote_data = {"quote_number": quote_number, "account_number": account_number}

    body_data = {
        "provider_name": provider_name,
        "quote_data": quote_data,
    }
    # Log before making the request
    logger.info(f"Verifying Quote number and Account number: {body_data}")

    # send request to phoenix
    response = pavo_api.make_request(method="POST", endpoint=url, body_data=body_data)

    result = response.json()

    # HAndle accountnumber verificartions
    if "account_number" in result:
        application_status = result["account_number"]
        logs = application_status.get("logs", [])

        # Log individual logs
        for log in logs:
            logger.info(f"{log}")

    logger.info("--------> Account Number checked <--------")

    # Handle application status logs
    if "application_status" in result:
        application_status = result["application_status"]
        logs = application_status.get("logs", [])

        # Log individual logs
        for log in logs:
            logger.info(f"{log}")

    logger.info("--------> Application status checked <--------")

    # Handle application payment fee logs
    if "application_payment_fee" in result:
        application_payment_fee = result["application_payment_fee"]
        logs = application_payment_fee.get("logs", [])

        # Log individual logs
        for log in logs:
            logger.info(f"{log}")

    logger.info("--------> Application payment fee checked <--------")


async def set_application_voided():
    url: str = "/rpa/application/status/voided"

    pavo_api = PavoAPI()

    response = pavo_api.make_request(method="POST", endpoint=url)

    result = response.json()

    # 'response' contains the log data under 'logs' key.
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")

    return response


async def set_application_payment_statuses():
    url: str = "/rpa/job/payment/status"

    pavo_api = PavoAPI()

    response = pavo_api.make_request(method="PATCH", endpoint=url)

    result = response.json()

    # 'response' contains the log data under 'logs' key.
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")

    return response
