from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class VOLFilter(BaseFilter):
    def __init__(self, entry_level: float, interval: str, period: int = 20):
        self.entry_level = entry_level
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["volume"] = pd.to_numeric(df["volume"], errors = "coerce")
        df.dropna(subset = ["volume"], inplace = True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in Volume filter.")
            return FilterEvent.unknown

        if len(df) < self.period:
            logger.warning("Not enough data for Volume filter.")
            return FilterEvent.unknown

        df["avg_volume"] = df["volume"].rolling(window = self.period).mean()

        current_vol = df["volume"].iloc[-1]
        avg_vol = df["avg_volume"].iloc[-1]

        logger.debug(f"VOL filter cur_vol: {current_vol} avg_vol: {avg_vol}")

        if avg_vol == 0:
            return FilterEvent.unknown

        if current_vol > avg_vol * self.entry_level:
            return FilterEvent.enter
        elif current_vol < avg_vol:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "VOLFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'volume':
            raise ValueError(f'Volume filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for VOL filter: {filter}")

        return VOLFilter(entry_level = params['entry_level'],
                         interval = params['interval'])
