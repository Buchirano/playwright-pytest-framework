"""Framework configuration, from the environment with sane defaults."""

import os


class Settings:
    def __init__(self) -> None:
        self.base_url = os.environ.get("BASE_URL", "http://127.0.0.1:8765")
        self.api_timeout = float(os.environ.get("API_TIMEOUT", "10"))
        self.headless = os.environ.get("HEADLESS", "1") != "0"


settings = Settings()
