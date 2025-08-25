
from __future__ import annotations
from abc import ABC, abstractmethod
from .model import Inventory, Item

class Command(ABC):
    @abstractmethod
    def do(self, inv: Inventory) -> None: ...
    @abstractmethod
    def undo(self, inv: Inventory) -> None: ...

class AddOrUpdateCmd(Command):
    def __init__(self, name: str, qty: int):
        self.name = name; self.qty = qty; self.prev: Item | None = None
    def do(self, inv: Inventory) -> None:
        self.prev = inv.get(self.name)
        inv.add_or_update(self.name, self.qty)
    def undo(self, inv: Inventory) -> None:
        if self.prev is None:
            inv.remove(self.name)
        else:
            inv.add_or_update(self.prev.name, self.prev.qty)

class RemoveCmd(Command):
    def __init__(self, name: str):
        self.name=name; self.prev: Item | None = None
    def do(self, inv: Inventory) -> None:
        self.prev = inv.get(self.name)
        inv.remove(self.name)
    def undo(self, inv: Inventory) -> None:
        if self.prev is not None:
            inv.add_or_update(self.prev.name, self.prev.qty)
