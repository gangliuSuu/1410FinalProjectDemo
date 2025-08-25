
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from .model import Item

class SortStrategy(ABC):
    name: str
    @abstractmethod
    def sort(self, items: List[Item]) -> List[Item]:
        ...

class NameAsc(SortStrategy):
    name = "Name ↑"
    def sort(self, items: List[Item]) -> List[Item]:
        return sorted(items, key=lambda x: x.name.lower())

class NameDesc(SortStrategy):
    name = "Name ↓"
    def sort(self, items: List[Item]) -> List[Item]:
        return sorted(items, key=lambda x: x.name.lower(), reverse=True)

class QtyAsc(SortStrategy):
    name = "Quantity ↑"
    def sort(self, items: List[Item]) -> List[Item]:
        return sorted(items, key=lambda x: x.qty)

class QtyDesc(SortStrategy):
    name = "Quantity ↓"
    def sort(self, items: List[Item]) -> List[Item]:
        return sorted(items, key=lambda x: x.qty, reverse=True)

STRATEGIES = [NameAsc(), NameDesc(), QtyAsc(), QtyDesc()]
NAME_TO_STRATEGY = {s.name: s for s in STRATEGIES}
DEFAULT_STRATEGY = STRATEGIES[0]
