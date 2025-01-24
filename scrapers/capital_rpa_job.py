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
from utils.data_verify import rpa_account_details
from utils.retry_decorator import retry

DRIVER_WAIT_TIME = 30
logger = Logger(level=os.environ.get("ENV", "LOCAL"))
provider_name = os.environ.get("CAPITAL_PROVIDER_NAME")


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
async def scrap_data():
    logger.info(f"Starting {provider_name} RPA...")
    # Get environment from env variable, default to 'dev'
    environment = os.getenv("ENVIRONMENT", "dev")

    # Try to get parameters from SSM first, fallback to .env
    try:
        base_path = f"/{environment}/insurance_regulatory_jobs/capital"
        url = get_ssm_parameter_value(f"{base_path}/url")
        username = get_ssm_parameter_value(f"{base_path}/username")
        password = get_ssm_parameter_value(f"{base_path}/password")
    except Exception:
        # Fallback to .env for local development
        load_dotenv()
        url = os.getenv("CAPITAL_URL")
        username = os.getenv("CAPITAL_USERNAME")
        password = os.getenv("CAPITAL_PASSWORD")

    # Ensure variables are set
    if not url or not username or not password:
        raise ValueError(
            "Missing URL, USERNAME, or PASSWORD. Check SSM parameters or environment variables."
        )

    # Initialize WebDriver with options
    driver = initialize_driver()

    try:
        # Open the login page and log in
        driver.get(url)
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located((By.ID, "FPA_username"))
        ).send_keys(username)
        driver.find_element(By.ID, "FPA_password").send_keys(password)
        driver.find_element(By.CLASS_NAME, "submit").click()

        logger.info("Login successful.")

        # Wait for the page to load and switch tabs
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(EC.number_of_windows_to_be(2))
        driver.switch_to.window(driver.window_handles[-1])

        # Switch to first frame and click Reports
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[1]")
            )
        )
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.element_to_be_clickable((By.ID, "lblReports"))
        ).click()

        # Switch back to default and go to second frame
        driver.switch_to.default_content()
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        # Open the first report and set the date range
        WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table/tbody/tr/td[2]/dl[1]/dd[2]/a",
                )
            )
        ).click()

        # Get current date and one month ago for the date range
        today = datetime.now()
        one_month_ago = today - relativedelta(months=1)

        start_date_value = one_month_ago.strftime("%m/%d/%Y")
        end_date_value = today.strftime("%m/%d/%Y")

        start_date = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
            EC.presence_of_element_located(
                (By.ID, "ctl00_MainContent_txtRangeStartDate")
            )
        )
        start_date.clear()
        start_date.send_keys(start_date_value)

        end_date = driver.find_element(By.ID, "ctl00_MainContent_txtRangeEndDate")
        end_date.clear()
        end_date.send_keys(end_date_value)

        # Set additional filters and submit the form
        driver.find_element(By.ID, "ctl00_MainContent_chkIncludeActiveQuotes").click()
        driver.find_element(
            By.ID, "ctl00_MainContent_chkIncudeClosedAndCancelledQuotes"
        ).click()
        driver.find_element(By.ID, "ctl00_MainContent_btnGenerateReport").click()

        # Wait for the table to appear and extract data
        try:
            table_quote = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.XPATH, "/html/body/form/div[3]/div[4]/table[2]")
                )
            )
        except Exception:
            table_quote = WebDriverWait(driver, DRIVER_WAIT_TIME).until(
                EC.presence_of_element_located(
                    (By.XPATH, "/html/body/form/div[3]/div[4]/table")
                )
            )

        headers = table_quote.find_elements(By.XPATH, ".//thead/tr/td")
        header_texts = [header.text.strip() for header in headers]

        rows = table_quote.find_elements(By.XPATH, ".//tbody/tr")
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
                account_number = row_data.get("Account\nNumber", "").strip()
                quote_number = row_data.get("Quote", "").strip()
                if account_number:
                    # setting the value for the quote account
                    quote_account_mapper[account_number] = quote_number

                    # calling the routes.
                    await rpa_account_details(
                        provider_name, quote_number, account_number
                    )

                table_data.append(row_data)

        logger.info(f"Extracted {len(table_data)} rows of data.")
        logger.info(f"Quote and Account mapping: {quote_account_mapper}")

        # ####################### quote list ended #####################

    except Exception as e:
        error_message = f"""
🚨 *Capital Rpa Job Failed*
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
            success_message = "✅ *Capital RPA Job Completed Successfully*"
            slack_util.send_message(success_message, "#rpa-job-alert")
        except Exception as slack_error:
            logger.debug(f"Failed to send success notification: {slack_error}")

    finally:
        driver.quit()
        logger.info("Driver quit")


if __name__ == "__main__":
    asyncio.run(scrap_data())
