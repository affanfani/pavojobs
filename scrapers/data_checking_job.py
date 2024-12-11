import asyncio
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import datetime
from dateutil.relativedelta import relativedelta
from dotenv import load_dotenv
import os
from utils.ssm_parameter import get_ssm_parameter_value

from utils.slack import Slack
from utils.quote_data_verify import (
    quote_data_verify,
    application_status_verify,
)


async def scrap_data():
    print("Statring RPA...")
    # Get environment from env variable, default to 'dev'
    environment = os.getenv("ENVIRONMENT", "dev")
    
    # Try to get parameters from SSM first, fallback to .env
    try:
        base_path = f"/{environment}/insurance_regulatory_jobs/scraper"
        url = get_ssm_parameter_value(f"{base_path}/url")
        username = get_ssm_parameter_value(f"{base_path}/username")
        password = get_ssm_parameter_value(f"{base_path}/password")
        #Testing
        print(f"Value from SSM for URL: {url}")
        print(f"Value from SSM for Username: {username}")
        print(f"Value from SSM for Password: {password}")
    except Exception:
        # Fallback to .env for local development
        load_dotenv()
        url = os.getenv("URL")
        username = os.getenv("USERNAME")
        password = os.getenv("PASSWORD")

    # Ensure variables are set
    if not url or not username or not password:
        raise ValueError("Missing URL, USERNAME, or PASSWORD. Check SSM parameters or environment variables.")

    # Initialize WebDriver with options
    options = webdriver.ChromeOptions()
    options.add_argument("no-sandbox")
    options.add_argument("headless")
    options.add_argument("disable-gpu")
    options.add_argument("disable-dev-shm-usage")
    options.add_argument("window-size=1920,1080")
    options.add_argument("start-maximized")
    driver = webdriver.Chrome(options=options)

    try:
        # Open the login page and log in
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "FPA_username"))
        ).send_keys(username)
        driver.find_element(By.ID, "FPA_password").send_keys(password)
        driver.find_element(By.CLASS_NAME, "submit").click()

        print("Login successful.")

        # Wait for the page to load and switch tabs
        WebDriverWait(driver, 10).until(EC.number_of_windows_to_be(2))
        driver.switch_to.window(driver.window_handles[-1])

        # Switch to first frame and click Reports
        WebDriverWait(driver, 10).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[1]")
            )
        )
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "lblReports"))
        ).click()

        # Switch back to default and go to second frame
        driver.switch_to.default_content()
        WebDriverWait(driver, 10).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        # Open the first report and set the date range
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table/tbody/tr/td[2]/dl[1]/dd[2]/a",
                )
            )
        ).click()

        # Get current date and one month ago for the date range
        today = datetime.datetime.now()
        one_month_ago = today - relativedelta(months=1)

        start_date_value = one_month_ago.strftime("%m/%d/%Y")
        end_date_value = today.strftime("%m/%d/%Y")

        start_date = WebDriverWait(driver, 10).until(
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
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "/html/body/form/div[3]/div[4]/table[2]")
            )
        )
        table = driver.find_element(By.XPATH, "/html/body/form/div[3]/div[4]/table[2]")
        headers = table.find_elements(By.XPATH, ".//thead/tr/td")
        header_texts = [header.text.strip() for header in headers]

        rows = table.find_elements(By.XPATH, ".//tbody/tr")
        table_data = []

        for row in rows[:-3]:
            cells = row.find_elements(By.TAG_NAME, "td")
            if cells:
                row_data = {
                    header_texts[i]: cells[i].text.strip() for i in range(len(cells))
                }
                account_number = row_data.get("Account\nNumber", "").strip()
                quote_number = row_data.get("Quote", "").strip()
                if account_number:
                    await quote_data_verify(quote_number, account_number)
                table_data.append(row_data)

        print(f"Extracted {len(table_data)} rows of data.")

        # Repeat the same for the second report
        driver.switch_to.default_content()
        WebDriverWait(driver, 10).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[1]")
            )
        )
        driver.find_element(By.ID, "lblReports").click()

        driver.switch_to.default_content()
        WebDriverWait(driver, 10).until(
            EC.frame_to_be_available_and_switch_to_it(
                (By.XPATH, "/html/frameset/frame[2]")
            )
        )

        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "/html/body/div/form/div[5]/table/tbody/tr/td[2]/dl[1]/dd[1]/a",
                )
            )
        ).click()

        # Reapply the date range and submit for the second report
        start_date = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "DateRangeFilter_txtStartDate"))
        )
        start_date.clear()
        start_date.send_keys(start_date_value)

        end_date = driver.find_element(By.ID, "DateRangeFilter_txtEndDate")
        end_date.clear()
        end_date.send_keys(end_date_value)

        driver.find_element(By.ID, "btnGo").click()

        # Extract the second report's table
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "/html/body/div[1]/form/div[6]/table[2]")
            )
        )
        table = driver.find_element(By.XPATH, "/html/body/div[1]/form/div[6]/table[2]")
        headers = table.find_elements(By.XPATH, ".//thead/tr/td")
        header_texts = [header.text.strip() for header in headers]

        rows = table.find_elements(By.XPATH, ".//tbody/tr")
        table_data = []

        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if cells:
                row_text = row.text.strip()
                if "Account Status:" in row_text:
                    for cell in cells:
                        cell_text = cell.text.strip()
                        if "As of Now:" in cell_text:
                            account_status = cell_text.split("As of Now:")[1].strip()
                            await application_status_verify(
                                quote_number, account_status
                            )
                            table_data.append({"As of Now": account_status})

        print("Extracted Data:", table_data)

    except Exception as e:
        try:
            page_source = driver.page_source
            current_url = driver.current_url
            print(f"Error occurred at URL: {current_url}")
            print("Page source at time of error:", page_source[:500])  # First 500 chars
        except:
            print("Could not get page details")
        # Get more detailed error information
        error_details = {
            'error_type': type(e).__name__,
            'error_message': str(e),
            'error_location': 'Unknown'
        }
        
        # If it's a Selenium exception, try to get more context
        if hasattr(e, 'msg'):
            error_details['error_message'] = e.msg
        
        slack_util = Slack()
        slack_message = (
            f"Error While running RPA:\n"
            f"Type: {error_details['error_type']}\n"
            f"Message: {error_details['error_message']}\n"
            f"Location: {error_details['error_location']}\n"
        )
        slack_util.send_message(slack_message, "#rpa-job-alert")
        print(f"Detailed error: {error_details}")

    finally:
        driver.quit()
        print("Driver quit")


if __name__ == "__main__":
    asyncio.run(scrap_data())
