import os
import asyncio
from utils.data_verify import rpa_account_details, get_accounts
from utils.logging import Logger
from utils.slack import Slack

logger = Logger(level=os.environ.get("ENV", "LOCAL"))


async def check_account_data():
    print("Starting the process of checking the account data ...")
    slack_util = Slack()

    # First we need to get all the active account numbers
    account_response = await get_accounts()

    print("Account response", account_response)

    # Then we loop through the account numbers and check the account data
    for account_number in account_response:
        print(f"Checking account data for account number: {account_number}")
        response = await rpa_account_details(account_number["providerShortName"], account_number["accountNumber"])

if __name__ == "__main__":
    try:
        asyncio.run(check_account_data())
    except Exception as e:
        logger.error(f"Critical error in check account data process: {str(e)}")
