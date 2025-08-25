
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Callable, Tuple

@dataclass(frozen=True)
class Item:
    name: str
    qty: int
    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Item.name must be a non-empty string")
        if not isinstance(self.qty, int) or self.qty < 0:
            raise ValueError("Item.qty must be a non-negative integer")

class Inventory:
    """
    Encapsulated store + Observer + Command (undo/redo) support.
    """
    def __init__(self):
        self._items: Dict[str, Item] = {}
        self._listeners: List[Callable[[], None]] = []
        self._undo_stack: List[Callable[[], None]] = []
        self._redo_stack: List[Callable[[], None]] = []

    # ---------- Observer ----------
    def add_listener(self, cb: Callable[[], None]) -> None:
        if cb not in self._listeners:
            self._listeners.append(cb)
    def remove_listener(self, cb: Callable[[], None]) -> None:
        if cb in self._listeners:
            self._listeners.remove(cb)
    def _notify(self) -> None:
        for cb in list(self._listeners):
            try:
                cb()
            except Exception:
                pass

    # ---------- Core ops ----------
    def add_or_update(self, name: str, qty: int) -> Item:
        it = Item(name=name.strip(), qty=int(qty))
        key = it.name.lower()
        prev = self._items.get(key)
        self._items[key] = it
        # push undo
        def undo():
            if prev is None:
                self._items.pop(key, None)
            else:
                self._items[key] = prev
            self._notify()
        self._undo_stack.append(undo)
        self._redo_stack.clear()
        self._notify()
        return it

    def remove(self, name: str) -> bool:
        key = name.strip().lower()
        prev = self._items.pop(key, None)
        if prev is None:
            return False
        # push undo: restore prev
        def undo():
            self._items[key] = prev
            self._notify()
        self._undo_stack.append(undo)
        self._redo_stack.clear()
        self._notify()
        return True

    def get(self, name: str) -> Optional[Item]:
        return self._items.get(name.strip().lower())

    def list_items(self) -> List[Item]:
        return list(self._items.values())

    # ---------- Searching ----------
    def find_linear(self, name: str) -> Optional[Item]:
        key = name.strip().lower()
        for it in self._items.values():
            if it.name.lower() == key:
                return it
        return None

    def find_binary(self, name: str) -> Optional[Item]:
        items = sorted(self._items.values(), key=lambda x: x.name.lower())
        key = name.strip().lower()
        lo, hi = 0, len(items) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            nm = items[mid].name.lower()
            if nm == key:
                return items[mid]
            if nm < key:
                lo = mid + 1
            else:
                hi = mid - 1
        return None

    # ---------- Undo / Redo ----------
    def can_undo(self) -> bool:
        return bool(self._undo_stack)
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def undo(self) -> bool:
        if not self._undo_stack:
            return False
        undo_fn = self._undo_stack.pop()
        # to enable redo, we capture current snapshot to revert back
        snapshot = dict(self._items)
        undo_fn()
        # redo should restore snapshot
        def redo():
            self._items.clear(); self._items.update(snapshot)
            self._notify()
        self._redo_stack.append(redo)
        return True

    def redo(self) -> bool:
        if not self._redo_stack:
            return False
        redo_fn = self._redo_stack.pop()
        snapshot = dict(self._items)
        redo_fn()
        # after redo, enable undo back to snapshot
        def undo_back():
            self._items.clear(); self._items.update(snapshot)
            self._notify()
        self._undo_stack.append(undo_back)
        return True
