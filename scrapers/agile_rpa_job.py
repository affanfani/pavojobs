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
    rpa_account_details,
)
from utils.retry_decorator import retry


DRIVER_WAIT_TIME = 30
logger = Logger(level=os.environ.get("ENV", "LOCAL"))
provider_name = os.environ.get("AGILE_PROVIDER_NAME")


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
    logger.info(f"Starting {provider_name} RPA...")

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
    
    logger.info(f"URL: {url}")
    logger.info(f"Username: {username}")
    logger.info(f"Password: {password}")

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

        logger.info("Switched to first frame.")

        # Moving to the reports tab.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "lblReports"))
        ).click()

        logger.info("Clicked on Reports.")

        # move to default window.
        driver.switch_to.default_content()

        logger.info("Switched to default window.")

        # move to the body frame
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        logger.info("Switched to body frame.")

        # move to Quote listing and click.
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table[1]/tbody/tr/td[2]/dl[4]/dd[17]/a",
                )
            )
        ).click()

        logger.info("Clicked on Quote Listing.")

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

        logger.info(f"Date range set to {start_date_value} - {end_date_value}")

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

        logger.info("Additional filters set.")

        # Submit the form to generate the report
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_btnGenerateReport")
            )
        ).click()

        logger.info("Report generated.")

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
            logger.info("Table found.")
        except Exception:
            logger.info("Table not found.")
            table_quote = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "/html/body/form/div[3]/div[4]/table",
                    )
                )
            )
            logger.info("Exception Table found.")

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
            if row_class == "group":
                continue

            cells = row.find_elements(By.TAG_NAME, "td")

            if cells:
                row_data = {
                    header_texts[i]: cells[i].text.strip() for i in range(len(cells))
                }
                logger.info(f"row_data: {row_data}")
                account_number = row_data.get("Account\nNumber", "").strip()
                quote_number = row_data.get("Quote", "").strip()
                if account_number:
                    quote_account_mapper[account_number] = quote_number
                    await rpa_account_details(
                        provider_name, quote_number, account_number
                    )
                table_data.append(row_data)

        logger.info(f"Extracted {len(table_data)} rows of data.")
        logger.info(f"Extracted Data: {table_data}")
        logger.info(f"Quote and Account mapping: {quote_account_mapper}")

        # move to default window.
        driver.switch_to.default_content()

        # ####################### quote list ended #####################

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
