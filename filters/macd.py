from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')


class MACDFilter(BaseFilter):
    def __init__(self, enter_macd: bool, enter_macd_signal: bool, enter_hist: bool, interval: str, period: int = 20):
        self.enter_macd = enter_macd
        self.enter_macd_signal = enter_macd_signal
        self.enter_hist = enter_hist
        self.interval = interval
        self.period = period

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        df["close"] = pd.to_numeric(df["close"], errors = "coerce")

        df.dropna(subset = ["close"], inplace = True)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in MACD filter.")
            return FilterEvent.unknown

        if len(df) < self.period:
            logger.warning("Insufficient data for MACD calculation")
            return FilterEvent.unknown

        macd = df.ta.macd(fast = 12, slow = 26, signal = 9)

        logger.debug(f"MACD calculated value: {macd}")

        df = pd.concat([df, macd], axis = 1)

        macd_line = df["MACD_12_26_9"].iloc[-1]
        signal_line = df["MACDs_12_26_9"].iloc[-1]
        hist = df["MACDh_12_26_9"].iloc[-1]

        if macd_line > signal_line or hist > 0:
            return FilterEvent.enter
        elif macd_line < signal_line or hist < 0:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown


    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "MACDFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'macd':
            raise ValueError(f'MACD filter can\'t parse name for filter: {name}')

        if ('enter_macd' not in params or
            'enter_macd_signal' not in params or
            'enter_hist' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for MACD filter: {filter}")

        return MACDFilter(enter_macd = params['enter_macd'],
                         enter_macd_signal = params['enter_macd_signal'],
                         enter_hist = params['enter_hist'],
                         interval = params['interval'])
