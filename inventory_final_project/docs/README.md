
# Grocery Inventory Manager — Final Project (Patterns Edition)

Run:
```bash
python -m inventory_app
```
Open `data/sample_inventory.csv` to try.

## Topic Coverage (mapped to your syllabus)
- **Course Intro & Python Review (8/27)**: Pure stdlib; idiomatic classes / dataclass; typing hints.
- **Collections (9/3)**: `dict[str, Item]` + list views; csv/json parsing.
- **Classes & Objects (9/8); Methods & Attributes (9/10)**: `Item`, `Inventory`, `InventoryApp`.
- **Inheritance & Polymorphism (9/15, 9/17)**: `strategies.py` uses **ABC base class** and concrete subclasses; GUI works polymorphically via base type.
- **Abstraction (9/24) & Encapsulation (9/29)**: GUI never touches raw containers; only calls `Inventory` methods.
- **Coding Labs (9/22, 10/1, 10/27, 11/5, 12/3)**: See `docs/MILESTONES.md` mapping lab deliverables onto this project.
- **OOP Patterns I (10/15)**: **Strategy** for sorting.
- **OOP Patterns II (10/20)**: **Observer** (Inventory listeners) + **Command** (Undo/Redo via stacks).
- **Unit Testing & Debugging (10/22)**: Deterministic model; error dialogs; (tests can be added similarly to previous version).
- **GUI Programming I–II (10/29, 11/3)**: Tkinter menus, Treeview, status bar, shortcuts (Enter/Del, Ctrl+Z/Ctrl+Y).
- **Version Control & Git (11/10)**: See `docs/GIT.md` for workflow suggestions.
- **Intro to DS&A (11/12)**: Dict (amortized O(1) updates), Timsort O(n log n), Linear vs Binary search complexities in `docs/ALGORITHMS.md`.

## Features
- Add/Update/Remove items with validation
- Sort: Name↑/↓, Qty↑/↓ (Strategy)
- Search (model): linear + binary
- Save/Load: CSV / JSON with cleansing
- Undo/Redo (Command) · Auto-refresh (Observer)
- Keyboard shortcuts; status hints
