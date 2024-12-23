from .pavo_api import PavoAPI


async def quote_data_verify(quote_number, account_number):
    print("---> verifing Quote number and account number")
    url: str = "/rpa/quote"
    pavo_api = PavoAPI()
    body_data = {"quote_number": quote_number, "account_number": account_number}
    pavo_api.make_request(method="PATCH", endpoint=url, body_data=body_data)


async def application_status_verify(quote_number, account_status):
    print("---> verifing application status")
    url: str = "/rpa/application"
    pavo_api = PavoAPI()

    status: str
    if account_status.strip().startswith("Overdue"):
        status = account_status.split()[0]
        print("----->Overdue: ", status)
    elif account_status.strip().startswith("Intent To Cancel"):
        status = account_status.split(".")[0]
        print("------>status:", status)
    else:
        status = account_status

    body_data = {"quote_number": quote_number, "account_status": status}
    pavo_api.make_request(method="PATCH", endpoint=url, body_data=body_data)


async def application_payment_fee(quote_number, fee_data: dict):
    # quote_number, fee_data: dict
    print("---> application Payment fee")
    url: str = "/rpa/application/payment/fee"
    pavo_api = PavoAPI()

    body_data = {
        "quote_number": quote_number,
        "payment_request": fee_data,
    }

    pavo_api.make_request(method="POST", endpoint=url, body_data=body_data)
