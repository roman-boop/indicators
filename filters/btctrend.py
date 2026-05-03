from .base import BaseFilter, FilterEvent
from app.trading.api import BaseAPI
import pandas_ta as ta
import pandas as pd
import logging
import random

logger = logging.getLogger('filters')

class BTCTrendFilter:
    def __init__(self, interval: str, api: BaseAPI):
        self.interval = interval
        self.ema_length = 200
        self.adx_length = 20
        self.adx_threshold = 2
        self.api = api

    def calculate(self, history: pd.DataFrame) -> FilterEvent:
        df = self.api.get_btc_trend(interval = self.interval, limit = max(self.ema_length, self.adx_length) + 10)
        df["EMA_200"] = ta.ema(df["close"], length=self.ema_length)
        adx_df = df.ta.adx(length=self.adx_length)
        df = pd.concat([df, adx_df], axis=1)

        if df is None or df.empty or "close" not in df.columns:
            logger.warning("Empty DataFrame or missing 'close' column in BTC Trend filter.")
            return FilterEvent.unknown

        latest_close = df["close"].iloc[-1]
        #print(df.head())
        latest_ema = df[f"EMA_{self.ema_length}"].iloc[-1]
        latest_adx = df[f"ADX_{self.adx_length}"].iloc[-1]

        logger.debug(f"BTCTrend: close: {latest_close}, EMA{self.ema_length} {latest_ema}, ADX: {latest_adx}")

        if latest_close > latest_ema and latest_adx > self.adx_threshold:
            return FilterEvent.enter
        else:
            return FilterEvent.sell # unknown?

    @classmethod
    def parse(cls, filter: dict, api: BaseAPI) -> "BTCTrendFilter":
        params = filter['params']
        name = filter['name'].lower()

        if name != 'btc':
            raise ValueError(f'BTCTrend filter can\'t parse name for filter: {name}')

        if ('interval' not in params):
            raise ValueError(f"Wrong schema for BTC filter: {filter}")

        return BTCTrendFilter(interval = params['interval'], api = api)
