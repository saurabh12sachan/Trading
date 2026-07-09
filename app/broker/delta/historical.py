from datetime import datetime

from .client import DeltaClient
import requests


class HistoricalService:

    def __init__(self):

        self.delta = DeltaClient().client

    def get_candles(
        self,
        symbol: str,
        resolution: str,
        start: datetime,
        end: datetime,
    ):

        # return self.delta.history(
        #     symbol=symbol,
        #     resolution=resolution,
        #     start=int(start.timestamp()),
        #     end=int(end.timestamp()),
        # )
   
        headers = {
        'Accept': 'application/json'
        }

        r = requests.get('https://api.india.delta.exchange/v2/history/candles', params={
        'resolution': resolution,  'symbol': symbol,  'start': int(start.timestamp()),  'end': int(end.timestamp())
        }, headers = headers)

        return r.json().get('result')