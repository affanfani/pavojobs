import requests
import os
from .ssm_parameter import get_ssm_parameter_value


class PavoAPI:
    def __init__(self):
        # Get environment from env variable, default to 'dev'
        environment = os.getenv("ENVIRONMENT", "dev")
        
        # Try to get from SSM first, fallback to env vars
        try:
            base_path = f"/{environment}/insurance_regulatory_jobs/pavo"
            self.api_url = get_ssm_parameter_value(f"{base_path}/api-url")
            self.api_token = get_ssm_parameter_value(f"{base_path}/api-token")
        except Exception:
            # Fallback to environment variables
            self.api_url = os.environ.get("PAVO_API_URL")
            self.api_token = os.environ.get("PAVO_API_TOKEN")

        print("API URL: ", self.api_url)
        print("API TOKEN: ", self.api_token)

    def make_request(self, method: str, endpoint: str, body_data: dict = None):
        url = self.api_url + "/api/v1" + endpoint
        headers = {"Authorization": f'Bearer {self.api_token}'}

        if method == "POST":
            response = requests.post(url, headers=headers, json=body_data)
        elif method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "GETB":
            response = requests.get(url, headers=headers, json=body_data)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=body_data)
        elif method == "PATCH":
            response = requests.patch(url, headers=headers, json=body_data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            raise ValueError("Invalid HTTP method")

        return response
