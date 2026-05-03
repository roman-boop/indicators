from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging

logger = logging.getLogger('filters')

class ATRFilter(BaseFilter):
    def __init__(self, entry_level: float, exit_level: float, interval: str, period: int = 14):
        """
        :param length: Period for ATR calculation (e.g., 14)
        :param entry_level: Minimum ATR value to allow trading (e.g., 100)
        :param exit_level: Threshold below which market is too quiet (e.g., 50)
        """
        self.length = period
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()
        
        # Basic validation
        if df.empty or not {"high", "low", "close"}.issubset(df.columns):
            logger.warning("Missing data for ATR filter")
            return FilterEvent.unknown

        df["ATR"] = ta.atr(df["high"], df["low"], df["close"], length=self.length)

        if df["ATR"].isna().all():
            logger.warning("No valid ATR values calculated")
            return FilterEvent.unknown

        atr = df["ATR"].iloc[-1]
        logger.debug(f"ATR: {atr:.3f}")

        if atr >= self.entry_level:
            logger.info("ATR filter: volatility high enough → enter")
            return FilterEvent.enter
        elif atr <= self.exit_level:
            logger.info("ATR filter: volatility too low → sell/exit")
            return FilterEvent.sell
        else:
            return FilterEvent.unknown

    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "ATRFilter":
        params = filter["params"]
        name = filter["name"].lower()

        if name != "atr":
            raise ValueError(f"ATR filter can't parse name for filter: {name}")

        if ('period' not in params or
            'entry_level' not in params or
            'exit_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for ATR filter: {filter}")

        return ATRFilter(
            period=params["period"],
            entry_level=params["entry_level"],
            exit_level=params["exit_level"],
            interval=params['interval']
        )
