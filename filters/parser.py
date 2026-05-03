from app.trading.api import BaseAPI
from .base import BaseFilter
from .filters_imports import (
    RSIFilter,
    EMAFilter,
    MACDFilter,
    VOLFilter,
    NATRFilter,
    FRFilter,
    BTCTrendFilter,
    BBandsFilter,
    StrendFilter,
    ADXFilter,
    ROCFilter,
    FGIFilter,
    OBVFilter,
    ATRFilter,
    MACD_FCFilter,
    MACD_HistFilter,
    PNARFilter,
    BBWidthFilter
    )

FILTER_MAP = {
    'rsi': RSIFilter,
    'ema': EMAFilter,
    'macd': MACDFilter,
    'volume': VOLFilter,
    'natr': NATRFilter,
    'fr': FRFilter,
    'btc': BTCTrendFilter,
    'bbands': BBandsFilter,
    'strend': StrendFilter,
    'adx': ADXFilter,
    'roc': ROCFilter,
    'fgi': FGIFilter,
    'atr': ATRFilter,
    'obv': OBVFilter,
    'macd_fc': MACD_FCFilter,
    'macd_hist': MACD_HistFilter,
    'pnar': PNARFilter,
    'bb_width': BBWidthFilter
}

class FilterParser:
    @classmethod
    def from_dict(cls, l: list[dict], api: BaseAPI) -> list[BaseFilter]:
        filters = []
        for f in l:
            name = f['name']
            if name not in FILTER_MAP:
                raise ValueError(f'Failed to parse filter, unknown name: {name}')
            filter_cls = FILTER_MAP[name]
            filters.append(filter_cls.parse(f, api = api))
        return filters