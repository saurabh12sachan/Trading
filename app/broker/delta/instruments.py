from .delta.client import DeltaClient


class InstrumentService:

    def __init__(self):

        self.delta = DeltaClient().client

    def get_all(self):

        return self.delta.get_products()