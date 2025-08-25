
from inventory_app.model import Inventory
def run():
    inv = Inventory()
    inv.add_or_update("Apple", 5)
    inv.add_or_update("banana", 2)
    inv.add_or_update("Milk", 1)
    assert inv.find_binary("Apple").qty == 5
    inv.remove("Milk")
    assert inv.find_linear("Milk") is None
    assert inv.undo() and inv.find_linear("Milk") is not None
    assert inv.redo() and inv.find_linear("Milk") is None
    print("OK")
if __name__ == "__main__":
    run()
