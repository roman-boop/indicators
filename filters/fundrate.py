from .base import BaseFilter, FilterEvent
from app.trading.api import BaseAPI
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')


class FRFilter(BaseFilter):
    def __init__(self, entry_level: float, exit_level: float, symbol: str, api: BaseAPI):
        """
        :param threshold_positive: e.g. 0.0003 means 0.03% (0.0003 in decimal)
        :param threshold_negative: e.g. 0.0 – treat funding < 0 as negative sentiment
        """
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.symbol = symbol
        self.api = api
        self.interval = '15m'

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        fr = self.api.get_last_funding_rate(self.symbol)
        logger.debug(f"Funding rate for {self.symbol}: {fr}")
        if fr == None:
            return FilterEvent.unknown
        
        if fr < self.entry_level:
            return FilterEvent.enter
        elif fr > self.exit_level:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown

    @classmethod
    def parse(cls, filter: dict, api: BaseAPI) -> "FRFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'fr':
            raise ValueError(f'ADX filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
            'exit_level' not in params or
            'symbol' not in params):
            raise ValueError(f"Wrong schema for FR filter: {filter}")

        return FRFilter(entry_level = params['entry_level'],
                        exit_level = params['exit_level'],
                        symbol = params['symbol'],
                        api = api)
