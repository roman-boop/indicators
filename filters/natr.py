from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')


class NATRFilter(BaseFilter):
    def __init__(self, entry_level: float, exit_level_low: float, exit_level_high: float, interval: str, period: int = 20):
        self.entry_level = entry_level
        self.exit_level_low = exit_level_low
        self.exit_level_high = exit_level_high
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors = "coerce")

        df.dropna(subset = ["close"], inplace = True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in NATR filter.")
            return FilterEvent.unknown

        if len(df) < self.period:
            logger.warning("Insufficient data for NATR calculation")
            return FilterEvent.unknown
        
        df["NATR"] = ta.natr(df["high"], df["low"], df["close"], length = self.period)

        natr = df["NATR"].iloc[-1]

        logger.debug(f"NATR calculated value: {natr}")

        if natr > self.entry_level:
            return FilterEvent.enter
        elif natr < self.exit_level_low or natr > self.exit_level_high:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "NATRFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'natr':
            raise ValueError(f'NATR filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
        'exit_level_low' not in params or
        'exit_level_high' not in params or
        'interval' not in params):
            raise ValueError(f"Wrong schema for NATR filter: {filter}")

        return NATRFilter(entry_level = params['entry_level'],
                         exit_level_low = params['exit_level_low'],
                         exit_level_high = params['exit_level_high'],
                         interval = params['interval'])
