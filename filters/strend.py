from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class StrendFilter(BaseFilter):
    def __init__(self, multiplier: float, interval: str, period: int):
        self.multiplier = multiplier
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors="coerce")
        df["high"] = pd.to_numeric(df["high"], errors="coerce")
        df["low"] = pd.to_numeric(df["low"], errors="coerce")

        df.dropna(subset=["close", "high", "low"], inplace=True)

        if df.empty or len(df) < self.period:
            logger.warning("Insufficient data for Supertrend calculation.")
            return FilterEvent.unknown

        st = ta.supertrend(df["high"], df["low"], df["close"], length=self.period, multiplier=self.multiplier)

        df = pd.concat([df, st], axis=1)

        dir_col_candidates = [c for c in st.columns if c.startswith("SUPERTd")]
        if not dir_col_candidates:
            logger.warning("Could not find Supertrend direction column.")
            return FilterEvent.unknown

        dir_col = dir_col_candidates[0]

        direction = st[dir_col].iloc[-1]

        if direction == 1:
            return FilterEvent.enter
        elif direction == -1:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "StrendFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'strend':
            raise ValueError(f'Supertrend filter can\'t parse name for filter: {name}')

        if ('multiplier' not in params or
            'period' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for Strend filter: {filter}")

        return StrendFilter(multiplier = params['multiplier'],
                         period = params['period'],
                         interval = params['interval'])
