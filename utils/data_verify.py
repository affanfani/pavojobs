from .pavo_api import PavoAPI
from .logging import Logger
import os

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def get_accounts():
    url: str = "/rpa/accounts"

    pavo_api = PavoAPI()

    print("get_accounts: url: ", url)
    
    response = pavo_api.make_request(method="GET", endpoint=url)

    print("get_accounts: response: ", response)
    
    result = response.json()
    print("get_accounts: result: ", result)

    return result

async def rpa_quote_verify(provider_short_name, quote_number, account_number):
    url: str = "/rpa/quote"
    pavo_api = PavoAPI()

    quote_data = { 
        "quote_number": quote_number,
        "account_number": account_number
    }

    body_data = {
        "provider_name": provider_short_name,
        "quote_data": quote_data,
    }
    # Log before making the request
    logger.info(f"Verifying Quote: {body_data}")

    # send request to phoenix
    response = pavo_api.make_request(method="POST", endpoint=url, body_data=body_data)

    result = response.json()

    return result

async def rpa_account_details(provider_short_name, account_number):
    url: str = "/rpa/job/api"
    pavo_api = PavoAPI()

    quote_data = { "account_number": account_number}

    body_data = {
        "provider_name": provider_short_name,
        "quote_data": quote_data,
    }
    # Log before making the request
    logger.info(f"Verifying Account number: {body_data}")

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


async def check_application_payment_records():
    url: str = "/rpa/job/payment/records"
    pavo_api = PavoAPI()

    response = pavo_api.make_request(method="POST", endpoint=url)
    result = response.json()

    providers: list = ["AGILE", "CAPITAL", "STETSON"]

    for provider in providers:
        provider_data = result.get(provider)
        if provider_data and "logs" in provider_data:
            logger.info(f"--- Logs for {provider} ---")
            for log in provider_data["logs"]:
                logger.info(log)

    return response


async def check_applications_for_completion():
    """Check which applications are eligible for completion without making changes"""
    url: str = "/rpa/application/status/completed/check"
    
    pavo_api = PavoAPI()
    
    logger.info("Checking applications for completion eligibility (DRY RUN)")
    
    response = pavo_api.make_request(method="GET", endpoint=url)
    
    result = response.json()
    
    # Log processing details
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"[DRY RUN] {log}")
    
    return response


async def set_applications_completed():
    """Actually update eligible applications to completed status"""
    url: str = "/rpa/application/status/completed"
    
    pavo_api = PavoAPI()
    
    logger.info("Processing applications for completion")
    
    response = pavo_api.make_request(method="POST", endpoint=url)
    
    result = response.json()
    
    # Log processing details
    if "logs" in result:
        for log in result["logs"]:
            logger.info(f"{log}")
    
    # Log summary
    if "summary" in result:
        logger.info(f"Completion Summary: {result['summary']}")
    
    return response