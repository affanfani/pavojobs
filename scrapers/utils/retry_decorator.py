from selenium.common.exceptions import WebDriverException
from functools import wraps
import time


# Retry decorator definition
def retry(max_retries=3, exception_to_check=WebDriverException):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < max_retries:
                try:
                    return await func(*args, **kwargs)
                except exception_to_check as e:
                    attempt += 1
                    print(f"Attempt {attempt} failed with {type(e).__name__}: {e}")
                    if attempt >= max_retries:
                        print("Max retries reached. Raising exception.")
                        raise
                    else:
                        print("Retrying...")
                        time.sleep(3)

        return wrapper

    return decorator
