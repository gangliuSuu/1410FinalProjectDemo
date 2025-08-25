
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from .model import Inventory
from .strategies import STRATEGIES, NAME_TO_STRATEGY, DEFAULT_STRATEGY
from .storage import save_csv, load_csv, save_json, load_json
from . import __version__

class InventoryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Grocery Inventory Manager — v{__version__}")
        self.geometry("760x520"); self.minsize(740,480)

        # Model
        self.inv = Inventory()
        self.inv.add_listener(self.on_inventory_changed)
        self.current_strategy = DEFAULT_STRATEGY

        # ---- Menus ----
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=False)
        filemenu.add_command(label="New", command=self.action_new)
        filemenu.add_command(label="Open CSV…", command=self.action_open_csv)
        filemenu.add_command(label="Open JSON…", command=self.action_open_json)
        filemenu.add_separator()
        filemenu.add_command(label="Save as CSV…", command=self.action_save_csv)
        filemenu.add_command(label="Save as JSON…", command=self.action_save_json)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.destroy)
        menubar.add_cascade(label="File", menu=filemenu)

        sortmenu = tk.Menu(menubar, tearoff=False)
        for s in STRATEGIES:
            sortmenu.add_radiobutton(label=s.name, command=lambda n=s.name: self.change_strategy(n))
        menubar.add_cascade(label="Sort", menu=sortmenu)

        editmenu = tk.Menu(menubar, tearoff=False)
        editmenu.add_command(label="Undo    Ctrl+Z", command=self.action_undo)
        editmenu.add_command(label="Redo    Ctrl+Y", command=self.action_redo)
        menubar.add_cascade(label="Edit", menu=editmenu)

        self.config(menu=menubar)

        # ---- Toolbar / Form ----
        frm = ttk.Frame(self, padding=(10,8)); frm.pack(fill="x")
        ttk.Label(frm, text="Item Name:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        self.name_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.name_var, width=28).grid(row=0, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(frm, text="Quantity:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        self.qty_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.qty_var, width=12).grid(row=1, column=1, sticky="w", padx=4, pady=4)

        ttk.Button(frm, text="Add / Update", command=self.add_or_update).grid(row=0, column=2, padx=6, pady=4)
        ttk.Button(frm, text="Remove", command=self.remove_item).grid(row=1, column=2, padx=6, pady=4)

        ttk.Separator(self).pack(fill="x", pady=6)

        # ---- Table ----
        table = ttk.Frame(self, padding=(10,0)); table.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table, columns=("name","qty"), show="headings", height=16)
        self.tree.heading("name", text="Name")
        self.tree.heading("qty", text="Qty")
        self.tree.column("name", width=480, anchor="w")
        self.tree.column("qty", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, side="left")
        sb = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set); sb.pack(fill="y", side="right")

        # ---- Status ----
        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(self, textvariable=self.status_var, anchor="w").pack(fill="x", padx=10, pady=6)

        # default sort + key bindings
        self.change_strategy(self.current_strategy.name)
        self.bind_all("<Control-z>", lambda e: self.action_undo())
        self.bind_all("<Control-y>", lambda e: self.action_redo())
        self.bind("<Return>", lambda e: self.add_or_update())
        self.bind("<Delete>", lambda e: self.remove_item())

    # ---------- Observer callback ----------
    def on_inventory_changed(self):
        # whenever model mutates, refresh view
        self.refresh_table()
        self.update_status_can_undo_redo()

    def update_status_can_undo_redo(self):
        flags = []
        if self.inv.can_undo(): flags.append("Undo available")
        if self.inv.can_redo(): flags.append("Redo available")
        if flags:
            self.status_var.set(" | ".join(flags))
        else:
            self.status_var.set("Ready.")

    # ---------- Actions ----------
    def change_strategy(self, name: str):
        self.current_strategy = NAME_TO_STRATEGY[name]
        self.refresh_table()
        self.status_var.set(f"Sorting: {name}")

    def add_or_update(self):
        name = self.name_var.get().strip()
        qty_str = self.qty_var.get().strip()
        if not name:
            messagebox.showerror("Validation", "Item name cannot be empty."); return
        if not qty_str.isdigit():
            messagebox.showerror("Validation", "Quantity must be a non-negative integer."); return
        qty = int(qty_str)
        try:
            self.inv.add_or_update(name, qty)
            self.status_var.set(f"Saved '{name}' = {qty}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def remove_item(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Validation", "Enter an item name to remove."); return
        if self.inv.remove(name):
            self.status_var.set(f"Removed '{name}'.")
        else:
            messagebox.showinfo("Info", f"Item '{name}' not found.")

    def refresh_table(self):
        for i in self.tree.get_children(): 
            self.tree.delete(i)
        items = self.current_strategy.sort(self.inv.list_items())
        for it in items:
            self.tree.insert("", "end", values=(it.name, it.qty))

    # ---------- File I/O ----------
    def action_new(self):
        if messagebox.askyesno("Confirm", "Clear current inventory?"):
            self.inv = Inventory()
            self.inv.add_listener(self.on_inventory_changed)
            self.refresh_table()
            self.status_var.set("New inventory created.")

    def action_open_csv(self):
        p = filedialog.askopenfilename(title="Open CSV", filetypes=[("CSV","*.csv")])
        if not p: return
        try:
            items = load_csv(p)
            self.inv = Inventory()
            self.inv.add_listener(self.on_inventory_changed)
            for it in items:
                self.inv.add_or_update(it.name, it.qty)
            self.status_var.set(f"Loaded {len(items)} items from CSV.")
        except Exception as e:
            messagebox.showerror("Open CSV failed", str(e))

    def action_open_json(self):
        p = filedialog.askopenfilename(title="Open JSON", filetypes=[("JSON","*.json")])
        if not p: return
        try:
            items = load_json(p)
            self.inv = Inventory()
            self.inv.add_listener(self.on_inventory_changed)
            for it in items:
                self.inv.add_or_update(it.name, it.qty)
            self.status_var.set(f"Loaded {len(items)} items from JSON.")
        except Exception as e:
            messagebox.showerror("Open JSON failed", str(e))

    def action_save_csv(self):
        p = filedialog.asksaveasfilename(title="Save CSV", defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if not p: return
        try:
            save_csv(p, self.inv.list_items())
            self.status_var.set("Saved to CSV.")
        except Exception as e:
            messagebox.showerror("Save CSV failed", str(e))

    def action_save_json(self):
        p = filedialog.asksaveasfilename(title="Save JSON", defaultextension=".json", filetypes=[("JSON","*.json")])
        if not p: return
        try:
            save_json(p, self.inv.list_items())
            self.status_var.set("Saved to JSON.")
        except Exception as e:
            messagebox.showerror("Save JSON failed", str(e))

    # ---------- Undo / Redo ----------
    def action_undo(self):
        if not self.inv.undo():
            self.status_var.set("Nothing to undo.")
    def action_redo(self):
        if not self.inv.redo():
            self.status_var.set("Nothing to redo.")

def main():
    app = InventoryApp()
    app.mainloop()

if __name__ == "__main__":
    main()
