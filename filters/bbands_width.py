from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging

logger = logging.getLogger('filters')

class BBWidthFilter(BaseFilter):
    def __init__(self, period: int, std: float, entry_level: float, exit_level: float, interval: str):
        """
        :param period: Period for Bollinger Bands (e.g., 20)
        :param std: Standard deviation multiplier (e.g., 2.0)
        :param entry_level: Minimum BB width % for entry (e.g., 1.0)
        :param exit_level: Maximum BB width % for exit (e.g., 0.5)
        """
        self.length = period
        self.std = std
        self.entry_level = entry_level
        self.exit_level = exit_level
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()
        
        if df.empty or "close" not in df.columns:
            logger.warning("Missing data for BB Width filter")
            return FilterEvent.unknown

        bb = ta.bbands(df["close"], length=self.length, std=self.std)
        df = pd.concat([df, bb], axis=1)

        upper_col = [c for c in df.columns if c.startswith("BBU_")][-1]
        lower_col = [c for c in df.columns if c.startswith("BBL_")][-1]
        mid_col = [c for c in df.columns if c.startswith("BBM_")][-1]

        df["BB_Width"] = ((df[upper_col] - df[lower_col]) / df[mid_col]) * 100

        if df["BB_Width"].isna().all():
            logger.warning("No valid BB Width values calculated")
            return FilterEvent.unknown

        bb_width = df["BB_Width"].iloc[-1]
        logger.debug(f"BB Width: {bb_width:.3f}")

        if bb_width >= self.entry_level:
            logger.info("BB Width filter: volatility high enough → enter")
            return FilterEvent.enter
        elif bb_width <= self.exit_level:
            logger.info("BB Width filter: volatility too low → sell/exit")
            return FilterEvent.sell
        else:
            return FilterEvent.unknown

    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "BBWidthFilter":
        params = filter["params"]
        name = filter["name"].lower()

        if name != "bb_width":
            raise ValueError(f"BB_Width filter can't parse name for filter: {name}")

        if ('period' not in params or
            'std' not in params or
            'entry_level' not in params or
            'exit_level' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for BB_Width filter: {filter}")

        return BBWidthFilter(
            period=params["period"],
            std=params["std"],
            entry_level=params["entry_level"],
            exit_level=params["exit_level"],
            interval=params["interval"],
        )
