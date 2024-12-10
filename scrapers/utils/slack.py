import os
import time
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv
from .ssm_parameter import get_ssm_parameter_value


class Slack:
    def __init__(self):
        # Try to get from SSM first, fallback to .env
        try:
            self.slack_token = get_ssm_parameter_value("/your-app/slack/token")
            self.env = get_ssm_parameter_value("/your-app/environment")
        except Exception:
            # Fallback to .env for local development
            load_dotenv()
            self.slack_token = os.getenv("SLACK_TOKEN")
            self.env = os.getenv("ENV", "local")

        self.client = WebClient(token=self.slack_token)

    def send_message(self, message: str, channel: str = "#phoenix-prod-errors"):
        print(f"ENV: {self.env}")
        if self.env.lower() in ["local", "dev"]:
            print(f"{time.time()} Message would be sent: {message}")
        else:
            try:
                response = self.client.chat_postMessage(channel=channel, text=message)
                print(f"Message sent: {response['ts']}")
            except SlackApiError as e:
                print(f"Error sending message: {e.response['error']}")
