import os
from dotenv import load_dotenv

load_dotenv()


class DeltaConfig:

    API_KEY = os.getenv("DELTA_API_KEY")
    API_SECRET = os.getenv("DELTA_API_SECRET")
    BASE_URL = os.getenv(
        "DELTA_BASE_URL",
        "https://api.delta.exchange",
    )