
from __future__ import annotations
import csv, json
from pathlib import Path
from typing import Iterable
from .model import Item

def save_csv(path, items: Iterable[Item]):
    p = Path(path)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "qty"])
        for it in items:
            w.writerow([it.name, it.qty])

def load_csv(path) -> list[Item]:
    p = Path(path); out: list[Item] = []
    with p.open("r", newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            name = (row.get("name") or "").strip()
            qtys = (row.get("qty") or "").strip()
            if not name: 
                continue
            try:
                qty = int(qtys)
                if qty < 0: 
                    continue
            except Exception:
                continue
            out.append(Item(name=name, qty=qty))
    return out

def save_json(path, items: Iterable[Item]):
    p = Path(path)
    with p.open("w", encoding="utf-8") as f:
        json.dump([{"name": it.name, "qty": it.qty} for it in items], f, ensure_ascii=False, indent=2)

def load_json(path) -> list[Item]:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    out: list[Item] = []
    for row in data:
        name = str(row.get("name", "")).strip()
        qty = int(row.get("qty", 0))
        if name and qty >= 0:
            out.append(Item(name=name, qty=qty))
    return out
