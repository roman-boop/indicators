from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')


class EMAFilter(BaseFilter):
    def __init__(self, short_period: float, long_period: float, interval: str):
        self.short_period = short_period
        self.long_period = long_period
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors = "coerce")

        df.dropna(subset = ["close"], inplace = True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in EMA filter.")
            return FilterEvent.unknown

        if len(df) < max(self.short_period, self.long_period):
            logger.warning("Insufficient data for EMA calculation")
            return FilterEvent.unknown

        df["EMA_short"] = ta.ema(df["close"], length = self.short_period)
        df["EMA_long"] = ta.ema(df["close"], length = self.long_period)

        if df["close"].iloc[-1] > df["EMA_short"].iloc[-1] > df["EMA_long"].iloc[-1]:
            return FilterEvent.enter
        elif df["close"].iloc[-1] < df["EMA_short"].iloc[-1] < df["EMA_long"].iloc[-1]:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "EMAFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'ema':
            raise ValueError(f'EMA filter can\'t parse name for filter: {name}')

        if ('short_period' not in params or
        'long_period' not in params or
        'interval' not in params):
            raise ValueError(f"Wrong schema for EMA filter: {filter}")

        return EMAFilter(short_period = params['short_period'],
                         long_period = params['long_period'],
                         interval = params['interval'])
