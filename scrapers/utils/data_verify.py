from .pavo_api import PavoAPI
from .logging import Logger
import os

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def quote_data_verify(quote_number, account_number):
    url: str = "/rpa/quote"
    pavo_api = PavoAPI()
    body_data = {"quote_number": quote_number, "account_number": account_number}

    # Log before making the request
    logger.info(f"Verifying Quote number and Account number: {body_data}")

    # Send the PATCH request
    response = pavo_api.make_request(method="PATCH", endpoint=url, body_data=body_data)

    result = response.json()

    # 'response' contains the log data under 'logs' key.
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")


async def application_status_verify(quote_number, account_status):
    url: str = "/rpa/application"
    pavo_api = PavoAPI()

    status: str
    if account_status.strip().startswith("Overdue"):
        status = account_status.split()[0]
    elif account_status.strip().startswith("Intent To Cancel"):
        status = account_status.split(".")[0]
    else:
        status = account_status

    body_data = {"quote_number": quote_number, "account_status": status}
    logger.info(f"verifing application status: {body_data}")

    response = pavo_api.make_request(method="PATCH", endpoint=url, body_data=body_data)

    result = response.json()

    # 'response' contains the log data under 'logs' key.
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")


async def application_payment_fee(quote_number, fee_data: dict):
    url: str = "/rpa/application/payment/fee"
    pavo_api = PavoAPI()
    body_data = {
        "quote_number": quote_number,
        "payment_request": fee_data,
    }
    logger.info(f"Application Payment fee data: {body_data}")

    response = pavo_api.make_request(method="POST", endpoint=url, body_data=body_data)

    result = response.json()

    # 'response' contains the log data under 'logs' key.
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")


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
