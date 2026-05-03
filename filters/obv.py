from .base import BaseFilter, FilterEvent
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class OBVFilter(BaseFilter):
    def __init__(self, interval: str, period: int = 20):
        self.length = period  # period for OBV smoothing
        self.interval = interval

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = history.copy()
        
        if df.empty or not {"close", "volume"}.issubset(df.columns):
            logger.warning("Missing columns for OBV filter")
            return FilterEvent.unknown

        df["OBV"] = ta.obv(df["close"], df["volume"])
        df["OBV_MA"] = df["OBV"].rolling(self.length).mean()

        if len(df) < self.length:
            logger.warning("Insufficient data for OBV calculation")
            return FilterEvent.unknown

        obv = df["OBV"].iloc[-1]
        obv_ma = df["OBV_MA"].iloc[-1]

        logger.debug(f"OBV: {obv}, OBV_MA: {obv_ma}")

        if obv > obv_ma:
            return FilterEvent.enter
        elif obv < obv_ma:
            return FilterEvent.sell
        else:
            return FilterEvent.unknown
    
    
    @classmethod
    def parse(cls, filter: dict, **kwargs) -> "OBVFilter":
        params = filter['params']
        name = filter['name'].lower()
        
        if name != 'obv':
            raise ValueError(f'OBV filter can\'t parse name for filter: {name}')

        if ('period' not in params or
            'interval' not in params):
            raise ValueError(f"Wrong schema for OBV filter: {filter}")

        return OBVFilter(period = params['period'], interval=params['interval'])
