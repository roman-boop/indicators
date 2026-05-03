from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class BBandsFilter(BaseFilter):
    def __init__(self, entry_level: float, exit_level: float, interval: str, period: int = 20):
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.interval = interval
        self.period = period
        self.std_multiplier = 2.0 #must be float or naming fails

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()
        df["close"] = pd.to_numeric(df["close"], errors="coerce")
        df.dropna(subset=["close"], inplace=True)
        
        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in Bbands filter.")
            return FilterEvent.unknown

        bb = ta.bbands(df["close"], length = self.period, std = self.std_multiplier, append=False)
        df = pd.concat([df, bb], axis = 1)

        upper_col = [c for c in bb.columns if c.startswith("BBU")][0]
        middle_col = [c for c in bb.columns if c.startswith("BBM")][0]
        lower_col = [c for c in bb.columns if c.startswith("BBL")][0]

        upper = bb[upper_col].iloc[-1]
        middle = bb[middle_col].iloc[-1]
        lower = bb[lower_col].iloc[-1]

        price = df["close"].iloc[-1]

        bandwidth = (upper - lower) / middle if middle != 0 else 0

        logger.debug(f"BBands upper: {upper} lower: {lower} middle: {middle} bw: {bandwidth:.4f}")

        if bandwidth > self.entry_level and price > middle:
            return FilterEvent.enter

        elif bandwidth < self.exit_level or price < middle:
            return FilterEvent.sell

        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "BBandsFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'bbands':
            raise ValueError(f'BBands filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
            'exit_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for BBands filter: {filter}")

        return BBandsFilter(entry_level = params['entry_level'],
                         exit_level = params['exit_level'],
                         interval = params['interval'])
