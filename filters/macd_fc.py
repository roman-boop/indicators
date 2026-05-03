from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class MACD_FCFilter(BaseFilter):
    def __init__(self, fast: int, slow: int, signal: int, interval: str):
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()
        
        if df.empty or "close" not in df.columns:
            logger.warning("Missing data for MACD fast cross")
            return FilterEvent.unknown

        macd_df = ta.macd(df["close"], fast=self.fast, slow=self.slow, signal=self.signal)
        df = pd.concat([df, macd_df], axis=1)

        macd_col = [c for c in df.columns if c.startswith("MACD_") and c.endswith("_MACD")][0]
        signal_col = [c for c in df.columns if c.startswith("MACD_") and c.endswith("_SIGNAL")][0]
        hist_col = [c for c in df.columns if c.startswith("MACD_") and c.endswith("_HISTO")][0]

        if len(df) < 2:
            return FilterEvent.unknown

        prev_hist = df[hist_col].iloc[-2]
        curr_hist = df[hist_col].iloc[-1]

        logger.debug(f"Prev hist: {prev_hist}, Curr hist: {curr_hist}")

        if prev_hist < 0 and curr_hist > 0:
            logger.info("MACD Fast Cross UP detected")
            return FilterEvent.enter
        elif prev_hist > 0 and curr_hist < 0:
            logger.info("MACD Fast Cross DOWN detected")
            return FilterEvent.sell
        else:
            return FilterEvent.unknown
        
    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "MACD_FCFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'macd_fc':
            raise ValueError(f'MACD_FC filter can\'t parse name for filter: {name}')

        if ('fast' not in params or
            'slow' not in params or
            'signal' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for MACD_FC filter: {filter}")

        return MACD_FCFilter(fast = params['fast'],
                             slow = params['slow'],
                             signal = params['signal'],
                             interval = params['interval'])

