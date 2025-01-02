import asyncio
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException
from datetime import datetime
from dateutil.relativedelta import relativedelta
from dotenv import load_dotenv
import os
from utils.ssm_parameter import get_ssm_parameter_value
from utils.logging import Logger

from utils.slack import Slack
from utils.data_verify import (
    quote_data_verify,
    application_status_verify,
    application_payment_fee,
)
from utils.retry_decorator import retry


DRIVER_WAIT_TIME = 30
logger = Logger(level=os.environ.get("ENV", "LOCAL"))


def initialize_driver():
    """Initialize Selenium WebDriver with desired options."""
    options = webdriver.ChromeOptions()
    options.add_argument("no-sandbox")
    options.add_argument("headless")
    options.add_argument("disable-gpu")
    options.add_argument("disable-dev-shm-usage")
    options.add_argument("window-size=1920,1080")
    options.add_argument("start-maximized")
    return webdriver.Chrome(options=options)


@retry(max_retries=3, exception_to_check=WebDriverException)
async def agile_scrapper():
    logger.info("Starting Agile RPA...")

    load_dotenv()
    # Get environment from env variable, default to 'dev'
    environment = os.getenv("ENVIRONMENT", "dev")

    # Try to get parameters from SSM first, fallback to .env
    try:
        base_path = f"/{environment}/insurance_regulatory_jobs/agile"
        url = get_ssm_parameter_value(f"{base_path}/url")
        username = get_ssm_parameter_value(f"{base_path}/username")
        password = get_ssm_parameter_value(f"{base_path}/password")
    except Exception:
        url = os.getenv("AGILE_URL")
        username = os.getenv("AGILE_USERNAME")
        password = os.getenv("AGILE_PASSWORD")

    if not url or not username or not password:
        raise ValueError(
            "Missing URL, USERNAME, or PASSWORD. Check SSM parameters or environment variables For Agile Premium."
        )

    # Initialize WebDriver with options
    driver = initialize_driver()

    try:
        # Open the login page and log in
        driver.get(url)
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "tblForm_txtUserName"))
        ).send_keys(username)
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "tblForm_txtPassword"))
        ).send_keys(password)

        # submit the credentials
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "tblForm_btnLogin"))
        ).click()

        logger.info("Login Successfully.")

        # Switch to first frame and click Reports
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[1]")
            )
        )

        # Moving to the reports tab.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "lblReports"))
        ).click()

        # move to default window.
        driver.switch_to.default_content()

        # move to the body frame
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        # move to Qiote listing and click.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table[1]/tbody/tr/td[2]/dl[4]/dd[18]/a",
                )
            )
        ).click()

        # Get current date and one month ago for the date range
        today = datetime.now()
        one_month_ago = today - relativedelta(months=1)

        start_date_value = one_month_ago.strftime("%m/%d/%Y")
        end_date_value = today.strftime("%m/%d/%Y")

        # Locate and set the start date
        start_date = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_txtRangeStartDate")
            )
        )
        start_date.clear()
        start_date.send_keys(start_date_value)

        # Locate and set the end date
        end_date = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "ctl00_MainContent_txtRangeEndDate"))
        )
        end_date.clear()
        end_date.send_keys(end_date_value)

        # Set additional filters
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_chkIncludeActiveQuotes")
            )
        ).click()

        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_chkIncudeClosedAndCancelledQuotes")
            )
        ).click()

        # Submit the form to generate the report
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_btnGenerateReport")
            )
        ).click()

        # iterating the record in table.
        try:
            table_quote = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "/html/body/form/div[3]/div[4]/table[2]",
                    )
                )
            )
        except Exception:
            table_quote = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "/html/body/form/div[3]/div[4]/table",
                    )
                )
            )

        headers = table_quote.find_elements(By.XPATH, ".//thead/tr/td")
        header_texts = [header.text.strip() for header in headers]
        rows = table_quote.find_elements(By.XPATH, ".//tbody/tr")

        logger.info(f"header_texts: {header_texts}")
        logger.info(f"rows: {rows}")

        table_data = []
        quote_account_mapper = {}

        for row in rows[:-3]:
            # Skip rows with class 'group'
            row_class = row.get_attribute("class")
            logger.info(f"row_class: {row_class}")
            if row_class == "group":
                continue

            cells = row.find_elements(By.TAG_NAME, "td")

            logger.info(f"cells: {cells}")
            if cells:
                row_data = {
                    header_texts[i]: cells[i].text.strip() for i in range(len(cells))
                }
                logger.info("row_data: {row_data}")
                account_number = row_data.get("Account\nNumber", "").strip()
                quote_number = row_data.get("Quote", "").strip()
                if account_number:
                    quote_account_mapper[account_number] = quote_number
                    await quote_data_verify(quote_number, account_number)
                table_data.append(row_data)

        logger.info(f"Extracted {len(table_data)} rows of data.")
        logger.info(f"Extracted Data: {table_data}")
        logger.info(f"Quote and Account mapping: {quote_account_mapper}")

        # move to default window.
        driver.switch_to.default_content()

        # ####################### quote list ended #####################

        # Switch to first frame and click Reports
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[1]")
            )
        )

        # Moving to the reports tab.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "lblReports"))
        ).click()

        # Return to default window.
        driver.switch_to.default_content()

        # move to the body frame
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        # move to Qiote listing and click.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table[1]/tbody/tr/td[2]/dl[4]/dd[16]/a",
                )
            )
        ).click()

        # Get current date and one month ago for the date range
        today = datetime.now()
        one_month_ago = today - relativedelta(months=1)

        start_date_value = one_month_ago.strftime("%m/%d/%Y")
        end_date_value = today.strftime("%m/%d/%Y")

        # Locate and set the start date
        start_date = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "DateRangeFilter_txtStartDate"))
        )
        start_date.clear()
        start_date.send_keys(start_date_value)

        # Locate and set the end date
        end_date = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "DateRangeFilter_txtEndDate"))
        )
        end_date.clear()
        end_date.send_keys(end_date_value)

        # Click Go to get table
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "btnGo"))
        ).click()

        # Extract the account status.
        try:
            table_account = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "/html/body/div[1]/form/div[6]/table[2]",
                    )
                )
            )
        except Exception:
            table_account = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.XPATH, "/html/body/div[1]/form/div[6]/table")
                )
            )

        headers = table_account.find_elements(By.XPATH, ".//thead/tr/td")
        header_texts = [header.text.strip() for header in headers]
        rows = table_account.find_elements(By.XPATH, ".//tbody/tr")
        table_data = []
        current_account_number = None

        # Iterate over all rows
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            row_text = row.text.strip()

            # Detect rows containing account information
            if "Account:" in row_text:
                current_account_number = row_text.split("Account:")[-1].strip()
                continue

            # Extract data only if there's a valid account number
            if current_account_number and cells:
                if "Account Status:" in row_text:
                    for cell in cells:
                        cell_text = cell.text.strip()
                        if "As of Now:" in cell_text:
                            # Safely fetch the quote number
                            current_quote_number = quote_account_mapper.get(
                                current_account_number
                            )
                            account_status = cell_text.split("As of Now:")[1].strip()
                            await application_status_verify(
                                current_quote_number, account_status
                            )

                            # Append extracted data
                            logger.info(
                                f"Account: {current_account_number}, Status: {account_status}, Quote: {current_quote_number}"
                            )
                            table_data.append(
                                {
                                    "As of Now": account_status,
                                    "Quote number": current_quote_number,
                                    "Account number": current_account_number,
                                }
                            )

        # Output the final table data
        logger.info(f"Extracted Data: {table_data}")

        # move to default window.
        driver.switch_to.default_content()

        # #######################  account status ended #####################

        account_numbers = list(quote_account_mapper.keys())
        # check we have account numbers in the list .
        if account_numbers:
            # Switch to first frame and click Accounts
            WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.frame_to_be_available_and_switch_to_it(
                    (By.XPATH, "/html/frameset/frame[1]")
                )
            )

            # Moving to the reports tab.
            WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located((By.ID, "lblAccounts"))
            ).click()

            # move to default window.
            driver.switch_to.default_content()

            # move to the body frame
            WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.frame_to_be_available_and_switch_to_it(
                    (By.XPATH, "/html/frameset/frame[2]")
                )
            )
            # iterate  the account number list.
            for account in account_numbers:
                # List of Accocunt Number
                account_input = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                    EC.presence_of_element_located(
                        (
                            By.XPATH,
                            "/html/body/div/form/table/tbody/tr/td[1]/table/tbody/tr/td[1]/div/table/tbody/tr[2]/td[2]/input",
                        )
                    )
                )
                account_input.send_keys(f"{account}")

                # click the find account.
                WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                    EC.presence_of_element_located((By.ID, "fndAccountSearch_btnFind"))
                ).click()

                # Move to the account records and locate the required element.
                next_payment_due_date_element = WebDriverWait(
                    driver, DRIVER_WAIT_TIME
                ).until(
                    EC.presence_of_element_located(
                        (
                            By.ID,
                            "lblNextPaymentDueDate",
                        )
                    )
                )

                # Unpaid late fee
                unipaid_late_fee_element = WebDriverWait(
                    driver, DRIVER_WAIT_TIME
                ).until(
                    EC.presence_of_element_located(
                        (
                            By.ID,
                            "lblUnpaidLateFees",
                        )
                    )
                )

                # unpaid cancel fee
                unipaid_late_fee_element = WebDriverWait(
                    driver, DRIVER_WAIT_TIME
                ).until(
                    EC.presence_of_element_located(
                        (
                            By.ID,
                            "lblUnpaidCancelFees",
                        )
                    )
                )

                # Extract the text value from the element.
                next_payment_due_date = next_payment_due_date_element.text
                unipaid_late_fee = unipaid_late_fee_element.text
                unipaid_cancel_fee = unipaid_late_fee_element.text
                current_quote_number = quote_account_mapper.get(account)

                # Create a dictionary with the extracted data.
                data = {
                    "Next Due Date": datetime.strptime(
                        next_payment_due_date, "%m/%d/%Y"
                    ).isoformat(),
                    "Late fees": unipaid_late_fee.replace("$", "")
                    .replace(",", "")
                    .strip(),
                    "Cancel Fees": unipaid_cancel_fee.replace("$", "")
                    .replace(",", "")
                    .strip(),
                }
                await application_payment_fee(current_quote_number, data)

                logger.info(f"data: {data}")

            # move to default window.
            driver.switch_to.default_content()

            logger.info("Application payment fee data extracted successfully.")

    except Exception as e:
        error_message = f"""
        🚨 *Agile RPA Job Failed*
        *Error Type:* `{type(e).__name__}`
        *Error Message:* ```{str(e)}```
"""
        try:
            # Add context about where the error occurred
            # page_source = driver.page_source
            current_url = driver.current_url
            error_message += f"\n*URL:* {current_url}"

            # Initialize and send Slack message
            slack_util = Slack()
            slack_util.send_message(error_message, "#rpa-job-alert")

        except Exception as slack_error:
            logger.error(f"Failed to send Slack notification: {slack_error}")
            logger.debug(f"Original error: {error_message}")

        # Re-raise the exception to ensure the task fails
        raise

    else:
        # Send success notification
        try:
            slack_util = Slack()
            success_message = "✅ *Agile RPA Job Completed Successfully*"
            slack_util.send_message(success_message, "#rpa-job-alert")
        except Exception as slack_error:
            logger.error(f"Failed to send success notification: {slack_error}")

    finally:
        # Ensure the driver closes
        driver.quit()
        logger.info("Driver quit")


if __name__ == "__main__":
    asyncio.run(agile_scrapper())
