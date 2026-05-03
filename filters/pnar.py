from .base import BaseFilter, FilterEvent
import pandas as pd
import logging

logger = logging.getLogger('filters')

class PNARFilter(BaseFilter):
    def __init__(self, lookback: int, threshold_pct: float, interval: str):
        """
        :param lookback: Number of candles to look back for resistance (swing highs)
        :param threshold_pct: Minimum percentage distance from nearest resistance to allow entry
        """
        self.lookback = lookback
        self.threshold_pct = threshold_pct
        self.interval = interval

    def calculate(self, df: pd.DataFrame) -> FilterEvent:
        if df.empty or not {"high", "close"}.issubset(df.columns):
            logger.warning("Missing required columns for resistance filter.")
            return FilterEvent.unknown

        recent_highs = df["high"].tail(self.lookback)
        resistance_level = recent_highs.max()

        if pd.isna(resistance_level):
            logger.warning("Could not determine resistance level.")
            return FilterEvent.unknown

        current_price = df["close"].iloc[-1]
        distance_pct = (resistance_level - current_price) / resistance_level * 100

        logger.debug(
            f"Resistance level: {resistance_level:.2f}, "
            f"Current price: {current_price:.2f}, "
            f"Distance: {distance_pct:.2f}%"
        )

        if distance_pct > self.threshold_pct:
            logger.info("Price safely below resistance → entry allowed.")
            return FilterEvent.enter
        else:
            logger.info("Price too close to resistance → block entry.")
            return FilterEvent.unknown

    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "PNARFilter":
        params = filter["params"]
        name = filter["name"].lower()

        if name != "pnar":
            raise ValueError(f"PNAR can't parse name for filter: {name}")

        if ("lookback" not in params or
            "threshold_pct" not in params or
            "interval" not in params):
            raise ValueError(f"Wrong schema for PNAR: {filter}")

        return PNARFilter(
            lookback=params["lookback"],
            threshold_pct=params["threshold_pct"],
            interval=params["interval"]
        )
