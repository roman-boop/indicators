from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class ADXFilter(BaseFilter):
    def __init__(self, threshold: float, interval: str, period = 20):
        self.threshold = threshold
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors = "coerce")

        df.dropna(subset = ["close"], inplace = True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in ADX filter.")
            return FilterEvent.unknown

        if len(df) < self.period:
            logger.warning("Insufficient data for ADX calculation")
            return FilterEvent.unknown

        adx = ta.adx(df["high"], df["low"], df["close"], length = self.period)
        df = pd.concat([df, adx], axis=1)
        adx_value = df[f"ADX_{self.period}"].iloc[-1]

        if adx_value > self.threshold:
            return FilterEvent.enter
        elif adx_value < self.threshold:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "ADXFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'adx':
            raise ValueError(f'ADX filter can\'t parse name for filter: {name}')

        if ('threshold' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for ADX filter: {filter}")

        return ADXFilter(threshold = params['threshold'],
                         interval = params['interval'])
