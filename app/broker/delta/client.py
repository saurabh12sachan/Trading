from delta_rest_client import DeltaRestClient

from .config import DeltaConfig


class DeltaClient:

    def __init__(self):

        self.client = DeltaRestClient(
            base_url=DeltaConfig.BASE_URL,
            api_key=DeltaConfig.API_KEY,
            api_secret=DeltaConfig.API_SECRET,
        )