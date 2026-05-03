from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging

logger = logging.getLogger('filters')

class MACD_HistFilter(BaseFilter):
    def __init__(self, fast: int, slow: int, signal: int, entry_level: float, exit_level: float, interval: str):
        """
        :param fast: Fast EMA period (default 12)
        :param slow: Slow EMA period (default 26)
        :param signal: Signal EMA period (default 9)
        :param entry_level: Minimum histogram value to confirm bullish momentum
        :param exit_level: Maximum negative histogram value to confirm bearish momentum
        """
        self.fast = fast
        self.slow = slow
        self.signal = signal
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()

        if df.empty or "close" not in df.columns:
            logger.warning("Missing data for MACD histogram filter")
            return FilterEvent.unknown

        macd_df = ta.macd(df["close"], fast=self.fast, slow=self.slow, signal=self.signal)

        if macd_df is None or macd_df.empty:
            logger.warning("Failed to compute MACD values")
            return FilterEvent.unknown

        df = pd.concat([df, macd_df], axis=1)

        hist_col = [col for col in df.columns if "MACDh" in col]
        if not hist_col:
            logger.warning("MACD histogram column not found")
            return FilterEvent.unknown

        histogram = df[hist_col[0]].iloc[-1]

        if pd.isna(histogram):
            logger.warning("Invalid MACD histogram value")
            return FilterEvent.unknown

        logger.debug(f"MACD Histogram value: {histogram:.5f}")

        if histogram > self.entry_level:
            logger.info("MACD Histogram filter: bullish momentum → enter")
            return FilterEvent.enter
        elif histogram < self.exit_level:
            logger.info("MACD Histogram filter: bearish momentum → sell/exit")
            return FilterEvent.sell
        else:
            return FilterEvent.unknown

    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "MACD_HistFilter":
        params = filter["params"]
        name = filter["name"].lower()

        if name != "macd_hist":
            raise ValueError(f"MACD Histogram filter can't parse name for filter: {name}")

        if ('fast' not in params or
            'slow' not in params or
            'signal' not in params or
            'entry_level' not in params or
            'exit_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for MACD Histogram filter: {filter}")

        return MACD_HistFilter(
            fast=params["fast"],
            slow=params["slow"],
            signal=params["signal"],
            entry_level=params["entry_level"],
            exit_level=params["exit_level"],
            interval=params["interval"],
        )
