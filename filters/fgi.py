from .base import BaseFilter, FilterEvent
import requests
import logging
import random

logger = logging.getLogger('filters')

class FGIFilter(BaseFilter):
    def __init__(self, entry_threshold: int, exit_threshold: int):
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.api_url = "https://api.alternative.me/fng/?limit=1&format=json"
        self.interval = '15m'

    def get_fgi(self):
        try:
            res = requests.get(self.api_url, timeout=5)
            data = res.json()
            value = int(data["data"][0]["value"])
            return value
        except Exception as e:
            logger.error(f"Failed to fetch Fear & Greed Index: {e}")
            return None

    def calculate(self, history):
        fgi = self.get_fgi()
        if fgi is None:
            return FilterEvent.unknown

        logger.info(f"Fear & Greed Index value: {fgi}")

        if fgi < self.entry_threshold:
            return FilterEvent.enter
        elif fgi > self.exit_threshold:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown
    
    
    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "FGIFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'fgi':
            raise ValueError(f'FGI filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
            'exit_level' not in params):
            raise ValueError(f"Wrong schema for FGI filter: {filter}")

        return FGIFilter(entry_threshold = params['entry_level'],
                         exit_threshold = params['exit_level'],)
