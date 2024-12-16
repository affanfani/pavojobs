from utils.pavo_api import PavoAPI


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
    if "Overdue".startswith(account_status):
        status = account_status.split()[0]
    else:
        status = account_status

    body_data = {"quote_number": quote_number, "account_status": status}
    pavo_api.make_request(method="PATCH", endpoint=url, body_data=body_data)
