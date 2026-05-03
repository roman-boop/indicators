from abc import ABC, abstractmethod
from pandas import DataFrame
from enum import Enum

"""
Represents the events, that can be returned after Filter's calculation
"""
class FilterEvent(Enum):
    sell = 1
    enter = 2
    unknown = 0


class BaseFilter(ABC):

    @abstractmethod
    def calculate(self, history: DataFrame) -> FilterEvent: ...

    @classmethod
    def parse(cls, dic: dict, **kwargs) -> "BaseFilter": ...
