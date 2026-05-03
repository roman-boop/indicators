from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class ROCFilter(BaseFilter):
    def __init__(self, entry_level: float, exit_level: float, interval: str, period: int = 20):
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors="coerce")

        df.dropna(subset=["close"], inplace=True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in ROC filter.")
            return FilterEvent.unknown

        if len(df) < self.period:
            logger.warning("Insufficient data for ROC calculation")
            return FilterEvent.unknown

        df["ROC"] = ta.roc(df["close"], length = self.period)
        roc = df["ROC"].iloc[-1]

        logger.debug(f"ROC calculated value: {roc}")

        if roc > self.entry_level:
            return FilterEvent.enter
        elif roc <= self.exit_level:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "ROCFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'roc':
            raise ValueError(f'ROC filter can\'t parse name for filter: {name}')

        if ('entry_level' not in params or
            'exit_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for ROC filter: {filter}")

        return ROCFilter(entry_level = params['entry_level'],
                         exit_level = params['exit_level'],
                         interval = params['interval'])
