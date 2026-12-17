"""
HISAB BOOK - Beginner-friendly Python + Tkinter project
Storage: local JSON file (NOT a database)
Run: python hisab_book.py

This is a single-computer classroom prototype. It includes:
- Registration/login
- Shop profile
- Product/category and stock management
- Billing for temporary/permanent customers
- Customer khata and payment history
- Pending-payment reminders
- Daily report and estimated profit
- Stack-based undo for stock adjustments
- Queue-based pending reminder processing
"""

import json
import os
import hashlib
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "hisab_book_data.json"


def today():
    return date.today().isoformat()


def money(value):
    return f"Rs. {float(value):,.2f}"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "users": {},
            "shop": {},
            "products": [],
            "customers": [],
            "bills": [],
            "payments": [],
            "expenses": []
        }
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for key, default in {
            "users": {}, "shop": {}, "products": [],
            "customers": [], "bills": [], "payments": [],
            "expenses": []
        }.items():
            data.setdefault(key, default)
        return data
    except (json.JSONDecodeError, OSError):
        messagebox.showerror(
            "Data file problem",
            "The data file could not be read. A new empty file will be created."
        )
        return {
            "users": {}, "shop": {}, "products": [],
            "customers": [], "bills": [], "payments": [],
            "expenses": []
        }


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


class HisabBook:
    def __init__(self, root):
        self.root = root
        self.root.title("Hisab Book - Shop Management System")
        self.root.geometry("1100x720")
        self.root.minsize(950, 620)
        self.root.configure(bg="#F3F5F6")
        self.data = load_data()
        self.username = None
        self.cart = []
        self.stock_history = []  # STACK: last stock change can be undone
        self.reminder_queue = []  # QUEUE: pending reminders processed FIFO
        self.product_search_term = ""
        self.style()
        self.login_screen()

    def style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TNotebook", background="#F3F5F6", borderwidth=0)
        style.configure(
            "TNotebook.Tab", padding=(14, 9),
            font=("Arial", 10, "bold"),
            background="#E8ECEF", foreground="#475467"
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#FFFFFF"), ("active", "#E2E8EA")],
            foreground=[("selected", "#34495E")]
        )
        style.configure(
            "Treeview", rowheight=30, font=("Arial", 10),
            background="#FFFFFF", fieldbackground="#FFFFFF",
            foreground="#344054"
        )
        style.configure(
            "Treeview.Heading", font=("Arial", 10, "bold"),
            background="#E8ECEF", foreground="#34495E",
            padding=(6, 7)
        )
        style.map("Treeview", background=[("selected", "#DCE7E4")],
                  foreground=[("selected", "#263A38")])
        style.configure("TButton", padding=7, font=("Arial", 10))
        style.configure("Title.TLabel", font=("Arial", 20, "bold"), foreground="#34495E")
        style.configure("Sub.TLabel", font=("Arial", 11), foreground="#667085")

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def login_screen(self):
        self.clear()
        outer = tk.Frame(self.root, bg="#F3F5F6")
        outer.pack(expand=True, fill="both")
        card = tk.Frame(outer, bg="white", padx=35, pady=30,
                        highlightbackground="#D9E0E5", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text="HISAB BOOK", font=("Arial", 25, "bold"),
                 fg="#607F7B", bg="white").pack(pady=(0, 5))
        tk.Label(card, text="Smart Billing, Inventory & Customer Khata System",
                 font=("Arial", 10), fg="#667085", bg="white").pack(pady=(0, 20))

        tk.Label(card, text="Username", bg="white", anchor="w").pack(fill="x")
        self.login_user = tk.Entry(card, width=34, font=("Arial", 11))
        self.login_user.pack(pady=(4, 12), ipady=5)
        tk.Label(card, text="Password", bg="white", anchor="w").pack(fill="x")
        self.login_pass = tk.Entry(card, width=34, show="*", font=("Arial", 11))
        self.login_pass.pack(pady=(4, 16), ipady=5)

        tk.Button(card, text="LOGIN", bg="#607F7B", fg="white",
                  activebackground="#4F6D69", font=("Arial", 11, "bold"),
                  width=28, command=self.login).pack(pady=5)
        tk.Button(card, text="Create New Account", bg="#E8EFED", fg="#607F7B",
                  font=("Arial", 10, "bold"), width=28,
                  command=self.register).pack(pady=5)
        tk.Label(card, text="Prototype storage: hisab_book_data.json",
                 bg="white", fg="#89939D", font=("Arial", 8)).pack(pady=(14, 0))

    def password_hash(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get()
        if not username or not password:
            messagebox.showwarning("Missing details", "Enter a username and password first.")
            return
        if username in self.data["users"]:
            messagebox.showerror("Account exists", "This username is already registered.")
            return
        self.data["users"][username] = self.password_hash(password)
        self.data["shop"][username] = {"name": "", "owner": "", "phone": "", "location": ""}
        save_data(self.data)
        messagebox.showinfo("Registered", "Account created. Now click LOGIN.")

    def login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get()
        if username not in self.data["users"] or self.data["users"][username] != self.password_hash(password):
            messagebox.showerror("Login failed", "Incorrect username or password, or account not registered.")
            return
        self.username = username
        self.main_screen()

    def main_screen(self):
        self.clear()
        header = tk.Frame(self.root, bg="#34495E", height=66)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="HISAB BOOK", bg="#34495E", fg="white",
                 font=("Arial", 19, "bold")).pack(side="left", padx=22, pady=15)
        shop = self.shop().get("name") or "My Shop"
        tk.Label(header, text=f"{shop}  |  User: {self.username}",
                 bg="#34495E", fg="#E4EAEE", font=("Arial", 10)).pack(side="left", padx=15)
        tk.Button(header, text="Logout", command=self.logout,
                  bg="#E8EFED", fg="#34495E").pack(side="right", padx=18, pady=14)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=12)
        self.dashboard_tab = ttk.Frame(self.tabs)
        self.shop_tab = ttk.Frame(self.tabs)
        self.products_tab = ttk.Frame(self.tabs)
        self.billing_tab = ttk.Frame(self.tabs)
        self.customers_tab = ttk.Frame(self.tabs)
        self.temporary_tab = ttk.Frame(self.tabs)
        self.pending_tab = ttk.Frame(self.tabs)
        self.reports_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.shop_tab, text="Shop Profile")
        self.tabs.add(self.products_tab, text="Products & Stock")
        self.tabs.add(self.billing_tab, text="Billing")
        self.tabs.add(self.customers_tab, text="Customers & Khata")
        self.tabs.add(self.temporary_tab, text="Temporary Sales")
        self.tabs.add(self.pending_tab, text="Pending Payments")
        self.tabs.add(self.reports_tab, text="Daily Report")
        self.build_shop_tab()
        self.build_products_tab()
        self.build_billing_tab()
        self.build_customers_tab()
        self.build_temporary_tab()
        self.build_pending_tab()
        self.build_reports_tab()
        self.refresh_all()
        self.tabs.select(self.dashboard_tab)
        self.build_dashboard()
        self.tabs.bind("<<NotebookTabChanged>>", self.tab_changed)

    def shop(self):
        return self.data["shop"].setdefault(
            self.username, {"name": "", "owner": "", "phone": "", "location": ""}
        )

    def logout(self):
        save_data(self.data)
        self.username = None
        self.login_screen()

    def tab_changed(self, event=None):
        selected = self.tabs.select()
        if selected == str(self.dashboard_tab):
            self.build_dashboard()
        elif selected == str(self.pending_tab):
            self.refresh_pending()
        elif selected == str(self.reports_tab):
            self.refresh_report()

    def page_title(self, parent, title, subtitle=""):
        tk.Label(parent, text=title, font=("Arial", 18, "bold"),
                 fg="#34495E").pack(anchor="w", padx=15, pady=(14, 2))
        if subtitle:
            tk.Label(parent, text=subtitle, fg="#667085",
                     font=("Arial", 9)).pack(anchor="w", padx=15, pady=(0, 10))

    def build_dashboard(self):
        for w in self.dashboard_tab.winfo_children():
            w.destroy()
        self.page_title(self.dashboard_tab, "Shop Dashboard",
                        "Today's overview of sales, cash received, pending balances and stock.")
        today_bills = [b for b in self.data["bills"] if b["date"] == today()]
        sales = sum(b["total"] for b in today_bills)
        received = sum(p["amount"] for p in self.data["payments"] if p["date"] == today())
        pending = sum(b["pending"] for b in today_bills)
        low = [p for p in self.data["products"] if p["qty"] <= p["min_qty"]]
        cards = tk.Frame(self.dashboard_tab, bg="#F3F5F6")
        cards.pack(fill="x", padx=15, pady=12)
        values = [
            ("Today's Sales", money(sales), "#E8EFED"),
            ("Cash Received", money(received), "#EAF0F5"),
            ("Pending Amount", money(pending), "#F3EEE5"),
            ("Low Stock Items", str(len(low)), "#F2EAEA")
        ]
        for title, value, color in values:
            box = tk.Frame(cards, bg=color, padx=18, pady=17)
            box.pack(side="left", expand=True, fill="x", padx=6)
            tk.Label(box, text=title, bg=color, fg="#475467",
                     font=("Arial", 10)).pack(anchor="w")
            tk.Label(box, text=value, bg=color, fg="#34495E",
                     font=("Arial", 17, "bold")).pack(anchor="w", pady=(6, 0))
        tk.Label(self.dashboard_tab, text="Quick reminders",
                 font=("Arial", 14, "bold"), fg="#34495E").pack(anchor="w", padx=22, pady=(20, 8))
        reminders = []
        for c in self.data["customers"]:
            balance = self.customer_balance(c["id"])
            if balance > 0:
                reminders.append(f"Pending from {c['name']}: {money(balance)}")
        for p in low:
            reminders.append(f"Low stock: {p['name']} ({p['qty']} remaining)")
        if not reminders:
            reminders = ["No pending customer payments or low-stock warnings."]
        for item in reminders[:10]:
            tk.Label(self.dashboard_tab, text="• " + item, fg="#475467",
                     font=("Arial", 10)).pack(anchor="w", padx=25, pady=3)
        tk.Label(self.dashboard_tab,
                 text="Note: Data is saved locally in a JSON file on this computer.",
                 fg="#89939D", font=("Arial", 9)).pack(anchor="w", padx=22, pady=22)

    def build_shop_tab(self):
        self.page_title(self.shop_tab, "Shop Profile", "Enter your shop information.")
        form = tk.Frame(self.shop_tab)
        form.pack(anchor="w", padx=20, pady=10)
        self.shop_entries = {}
        fields = [("Shop name", "name"), ("Owner name", "owner"),
                  ("Phone number", "phone"), ("Location", "location")]
        for i, (label, key) in enumerate(fields):
            tk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=8)
            e = tk.Entry(form, width=42)
            e.grid(row=i, column=1, padx=12, pady=8, ipady=4)
            e.insert(0, self.shop().get(key, ""))
            self.shop_entries[key] = e
        tk.Button(form, text="Save Shop Profile", bg="#607F7B", fg="white",
                  command=self.save_shop).grid(row=4, column=1, sticky="e", pady=12)

    def save_shop(self):
        for key, entry in self.shop_entries.items():
            self.shop()[key] = entry.get().strip()
        save_data(self.data)
        messagebox.showinfo("Saved", "Shop profile saved.")
        self.main_header_refresh()

    def main_header_refresh(self):
        # Rebuild header text by refreshing dashboard information.
        self.build_dashboard()

    def build_products_tab(self):
        self.page_title(self.products_tab, "Products & Stock",
                        "Select a product to edit or delete it. Search matches product names and categories.")
        form = tk.Frame(self.products_tab)
        form.pack(fill="x", padx=15, pady=5)
        self.p_entries = {}
        fields = [("Product name / brand", "name"), ("Category", "category"),
                  ("Purchase price", "cost"), ("Selling price", "price"),
                  ("Opening quantity", "qty"), ("Minimum stock alert", "min_qty")]
        for i, (label, key) in enumerate(fields):
            row, col = divmod(i, 3)
            tk.Label(form, text=label).grid(row=row*2, column=col, sticky="w", padx=6)
            e = tk.Entry(form, width=24)
            e.grid(row=row*2+1, column=col, padx=6, pady=(2, 8), ipady=3)
            self.p_entries[key] = e
        actions = tk.Frame(form); actions.grid(row=4, column=0, columnspan=3, sticky="w")
        tk.Button(actions, text="Add Product", bg="#607F7B", fg="white", command=self.add_product).pack(side="left", padx=4)
        tk.Button(actions, text="Update Selected", command=self.update_product).pack(side="left", padx=4)
        tk.Button(actions, text="Delete Selected", fg="#985F5F", command=self.delete_product).pack(side="left", padx=4)
        tk.Button(actions, text="Clear Form", command=self.clear_product_form).pack(side="left", padx=4)
        tk.Button(actions, text="Add Stock to Selected", command=self.add_stock).pack(side="left", padx=4)
        tk.Button(actions, text="Undo Last Stock Change", command=self.undo_stock).pack(side="left", padx=4)
        search = tk.Frame(self.products_tab); search.pack(fill="x", padx=18, pady=4)
        tk.Label(search, text="Search name / brand / category:").pack(side="left")
        self.product_search = tk.Entry(search, width=35)
        self.product_search.pack(side="left", padx=8)
        self.product_search.bind("<KeyRelease>", self.filter_products)
        tk.Button(search, text="Clear Search", command=self.clear_product_search).pack(side="left")
        tk.Button(search, text="Sort by Price", command=self.sort_products).pack(side="right")
        self.product_tree = self.make_tree(self.products_tab,
            ("name", "category", "cost", "price", "qty", "min_qty"),
            ("Product / Brand", "Category", "Purchase Rs.", "Selling Rs.", "Stock", "Min. Stock"))
        self.product_tree.bind("<<TreeviewSelect>>", self.load_selected_product)

    def add_product(self):
        try:
            name = self.p_entries["name"].get().strip()
            category = self.p_entries["category"].get().strip()
            cost = float(self.p_entries["cost"].get())
            price = float(self.p_entries["price"].get())
            qty = int(self.p_entries["qty"].get())
            min_qty = int(self.p_entries["min_qty"].get())
            if not name or not category or min(cost, price, qty, min_qty) < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Enter a name/category and valid non-negative numbers.")
            return
        if any(p["name"].lower() == name.lower() for p in self.data["products"]):
            messagebox.showerror("Duplicate", "A product with this name already exists.")
            return
        self.data["products"].append({
            "id": self.next_id(self.data["products"]), "name": name,
            "category": category, "cost": cost, "price": price,
            "qty": qty, "min_qty": min_qty
        })
        save_data(self.data)
        for e in self.p_entries.values():
            e.delete(0, "end")
        self.refresh_all()
        messagebox.showinfo("Added", "Product added successfully.")

    def clear_product_form(self):
        for entry in self.p_entries.values(): entry.delete(0, "end")
        self.product_tree.selection_remove(self.product_tree.selection())

    def load_selected_product(self, event=None):
        product = self.selected_product(silent=True)
        if not product: return
        values = {"name": product["name"], "category": product["category"],
                  "cost": product["cost"], "price": product["price"],
                  "qty": product["qty"], "min_qty": product["min_qty"]}
        for key, value in values.items():
            self.p_entries[key].delete(0, "end"); self.p_entries[key].insert(0, str(value))

    def update_product(self):
        product = self.selected_product()
        if not product: return
        try:
            name=self.p_entries["name"].get().strip(); category=self.p_entries["category"].get().strip()
            cost=float(self.p_entries["cost"].get()); price=float(self.p_entries["price"].get())
            qty=int(self.p_entries["qty"].get()); min_qty=int(self.p_entries["min_qty"].get())
            if not name or not category or min(cost,price,qty,min_qty)<0: raise ValueError
        except ValueError:
            messagebox.showerror("Invalid details", "Enter a product name, category and valid non-negative numbers."); return
        if any(x["id"] != product["id"] and x["name"].casefold()==name.casefold() for x in self.data["products"]):
            messagebox.showerror("Duplicate", "Another product already uses this name."); return
        product.update(name=name, category=category, cost=cost, price=price, qty=qty, min_qty=min_qty)
        save_data(self.data); self.refresh_all(); messagebox.showinfo("Updated", "Product details updated.")

    def delete_product(self):
        product = self.selected_product()
        if not product: return
        if not messagebox.askyesno("Delete product", f"Delete {product['name']} from current stock? Past bills will remain unchanged."): return
        self.data["products"] = [x for x in self.data["products"] if x["id"] != product["id"]]
        save_data(self.data); self.clear_product_form(); self.refresh_all()

    def filter_products(self, event=None):
        term = self.product_search.get().strip().casefold()
        for item in self.product_tree.get_children(): self.product_tree.delete(item)
        for product in self.data["products"]:
            if not term or term in product["name"].casefold() or term in product["category"].casefold():
                self.product_tree.insert("", "end", iid=str(product["id"]),
                    values=(product["name"], product["category"], money(product["cost"]), money(product["price"]), product["qty"], product["min_qty"]))

    def clear_product_search(self):
        self.product_search.delete(0, "end"); self.filter_products()

    def selected_product(self, silent=False):
        selected = self.product_tree.selection()
        if not selected:
            if not silent: messagebox.showwarning("Select product", "Select a product from the table first.")
            return None
        return next((p for p in self.data["products"] if str(p["id"]) == selected[0]), None)

    def add_stock(self):
        p = self.selected_product()
        if not p:
            return
        from tkinter.simpledialog import askinteger
        amount = askinteger("Add stock", f"How many units should be added to {p['name']}?", minvalue=1)
        if amount is None:
            return
        self.stock_history.append((p["id"], p["qty"], p["qty"] + amount))
        p["qty"] += amount
        save_data(self.data)
        self.refresh_all()

    def undo_stock(self):
        if not self.stock_history:
            messagebox.showinfo("Undo", "There is no stock adjustment to undo in this session.")
            return
        pid, old_qty, new_qty = self.stock_history[-1]
        p = next((x for x in self.data["products"] if x["id"] == pid), None)
        if p and p["qty"] == new_qty:
            self.stock_history.pop()
            p["qty"] = old_qty
            save_data(self.data)
            self.refresh_all()
            messagebox.showinfo("Undo", "Last stock addition was undone.")
        else:
            messagebox.showwarning("Undo not possible", "This product's stock has changed since that adjustment. The undo record was kept unchanged.")

    def sort_products(self):
        # SORTING: order products by selling price.
        self.data["products"].sort(key=lambda p: p["price"])
        self.refresh_products()

    def search_product(self):
        from tkinter.simpledialog import askstring
        term = askstring("Search products", "Enter product name, brand or category:")
        if term is None: return
        matches = [p for p in self.data["products"] if term.casefold() in p["name"].casefold() or term.casefold() in p["category"].casefold()]
        if not matches:
            messagebox.showinfo("Search", "No matching products found."); return
        details = [f"{p['name']} | {p['category']} | Stock: {p['qty']} | Price: {money(p['price'])}" for p in matches]
        messagebox.showinfo(f"{len(matches)} matching product(s)", "\n".join(details))

    def build_billing_tab(self):
        self.page_title(self.billing_tab, "Billing Calculator",
                        "Select products, add quantities, choose customer type and confirm the bill.")
        top = tk.Frame(self.billing_tab)
        top.pack(fill="x", padx=15, pady=6)
        tk.Label(top, text="Product").grid(row=0, column=0, padx=5)
        self.bill_product = ttk.Combobox(top, width=25, state="normal")
        self.bill_product.bind("<KeyRelease>", self.filter_bill_products)
        self.bill_product.grid(row=0, column=1, padx=5)
        tk.Label(top, text="Quantity").grid(row=0, column=2, padx=5)
        self.bill_qty = tk.Entry(top, width=8)
        self.bill_qty.grid(row=0, column=3, padx=5)
        tk.Button(top, text="Add Item", command=self.add_cart_item,
                  bg="#607F7B", fg="white").grid(row=0, column=4, padx=8)
        tk.Label(top, text="Customer type").grid(row=1, column=0, pady=10)
        self.customer_type = ttk.Combobox(top, values=["Temporary", "Permanent"],
                                          state="readonly", width=22)
        self.customer_type.set("Temporary")
        self.customer_type.grid(row=1, column=1)
        tk.Label(top, text="Permanent customer").grid(row=1, column=2)
        self.bill_customer = ttk.Combobox(top, state="readonly", width=22)
        self.bill_customer.grid(row=1, column=3, columnspan=2, sticky="w")
        self.customer_type.bind("<<ComboboxSelected>>", self.customer_type_changed)
        tk.Label(top, text="Temporary customer name").grid(row=2, column=0, pady=5, sticky="w")
        self.temporary_name_entry = tk.Entry(top, width=25)
        self.temporary_name_entry.grid(row=2, column=1, sticky="w")

        self.cart_tree = self.make_tree(self.billing_tab,
            ("product", "qty", "price", "amount"),
            ("Product", "Quantity", "Unit Price", "Amount"))
        self.cart_tree.pack(fill="both", expand=True, padx=15, pady=8)
        bottom = tk.Frame(self.billing_tab)
        bottom.pack(fill="x", padx=15, pady=8)
        self.cart_total_label = tk.Label(bottom, text="Bill Total: Rs. 0.00",
                                         font=("Arial", 15, "bold"), fg="#607F7B")
        self.cart_total_label.pack(side="left")
        tk.Button(bottom, text="Remove Selected", command=self.remove_cart_item).pack(side="right", padx=5)
        tk.Button(bottom, text="Clear Bill", command=self.clear_cart).pack(side="right", padx=5)
        tk.Button(bottom, text="Confirm Bill", bg="#607F7B", fg="white",
                  command=self.confirm_bill).pack(side="right", padx=5)

    def customer_type_changed(self, event=None):
        is_perm = self.customer_type.get() == "Permanent"
        self.bill_customer.configure(state="readonly" if is_perm else "disabled")
        self.refresh_customer_choices()

    def filter_bill_products(self, event=None):
        term = self.bill_product.get().casefold()
        matches = [p for p in self.data["products"] if term in p["name"].casefold() or term in p["category"].casefold()]
        self.bill_product["values"] = [p["name"] for p in matches]

    def add_cart_item(self):
        name = self.bill_product.get()
        try:
            qty = int(self.bill_qty.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Quantity", "Enter a positive whole-number quantity.")
            return
        p = next((p for p in self.data["products"] if p["name"] == name), None)
        if not p:
            messagebox.showwarning("Product", "Please select a product.")
            return
        already = sum(x["qty"] for x in self.cart if x["product_id"] == p["id"])
        if qty + already > p["qty"]:
            messagebox.showerror("Insufficient stock", f"Available stock: {p['qty'] - already}")
            return
        self.cart.append({"product_id": p["id"], "name": p["name"],
                          "qty": qty, "price": p["price"], "cost": p["cost"],
                          "amount": qty * p["price"]})
        self.bill_qty.delete(0, "end")
        self.refresh_cart()

    def refresh_cart(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        for i, item in enumerate(self.cart):
            self.cart_tree.insert("", "end", iid=str(i),
                values=(item["name"], item["qty"], money(item["price"]), money(item["amount"])))
        total = sum(x["amount"] for x in self.cart)
        self.cart_total_label.config(text=f"Bill Total: {money(total)}")

    def remove_cart_item(self):
        selected = self.cart_tree.selection()
        if not selected:
            return
        self.cart.pop(int(selected[0]))
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    def confirm_bill(self):
        if not self.cart:
            messagebox.showwarning("Empty bill", "Add at least one product.")
            return
        ctype = self.customer_type.get()
        customer_id = None
        customer_name = self.temporary_name_entry.get().strip() or "Walk-in Customer"
        if ctype == "Permanent":
            customer_name = self.bill_customer.get()
            customer = next((c for c in self.data["customers"] if c["name"] == customer_name), None)
            if not customer:
                messagebox.showwarning("Customer", "Select a permanent customer.")
                return
            customer_id = customer["id"]
        total = sum(x["amount"] for x in self.cart)
        paid = 0.0
        if ctype == "Temporary":
            paid = total
        else:
            from tkinter.simpledialog import askfloat
            paid_input = askfloat("Payment received",
                f"Bill total: {money(total)}\nEnter amount received:",
                minvalue=0, maxvalue=total)
            if paid_input is None:
                return
            paid = paid_input
        # Validate all stock before changing any quantities.
        for item in self.cart:
            product = next(p for p in self.data["products"] if p["id"] == item["product_id"])
            if product["qty"] < item["qty"]:
                messagebox.showerror("Stock changed", f"Not enough stock for {product['name']}.")
                return
        bill = {
            "id": self.next_id(self.data["bills"]), "date": today(),
            "time": datetime.now().strftime("%H:%M:%S"),
            "customer_type": ctype, "customer_id": customer_id,
            "customer_name": customer_name, "items": self.cart.copy(),
            "total": total, "paid": paid, "pending": total - paid
        }
        for item in self.cart:
            product = next(p for p in self.data["products"] if p["id"] == item["product_id"])
            product["qty"] -= item["qty"]
        self.data["bills"].append(bill)
        if paid > 0:
            self.data["payments"].append({
                "id": self.next_id(self.data["payments"]), "date": today(),
                "customer_id": customer_id, "bill_id": bill["id"], "amount": paid
            })
        save_data(self.data)
        self.cart = []
        self.temporary_name_entry.delete(0, "end")
        self.refresh_all()
        messagebox.showinfo("Bill confirmed",
            f"Bill #{bill['id']} saved.\nTotal: {money(total)}\nReceived: {money(paid)}\nPending: {money(total-paid)}")

    def build_customers_tab(self):
        self.page_title(self.customers_tab, "Permanent Customers & Khata",
                        "Create customer profiles and record payments against outstanding balances.")
        form = tk.Frame(self.customers_tab)
        form.pack(fill="x", padx=15, pady=5)
        self.c_entries = {}
        for i, (label, key) in enumerate([("Customer name", "name"),
                ("Phone number", "phone"), ("Location", "location")]):
            tk.Label(form, text=label).grid(row=0, column=i, padx=5, sticky="w")
            e = tk.Entry(form, width=25)
            e.grid(row=1, column=i, padx=5, pady=5, ipady=3)
            self.c_entries[key] = e
        tk.Button(form, text="Add Permanent Customer", bg="#607F7B", fg="white",
                  command=self.add_customer).grid(row=1, column=3, padx=8)
        self.customer_tree = self.make_tree(self.customers_tab,
            ("name", "phone", "location", "balance"),
            ("Customer", "Phone", "Location", "Pending Balance"))
        self.customer_tree.pack(fill="both", expand=True, padx=15, pady=10)
        actions = tk.Frame(self.customers_tab)
        actions.pack(fill="x", padx=15, pady=5)
        tk.Button(actions, text="Record Payment for Selected",
                  command=self.record_payment).pack(side="left")
        tk.Button(actions, text="View Customer History",
                  command=self.customer_history).pack(side="left", padx=8)

    def add_customer(self):
        name = self.c_entries["name"].get().strip()
        phone = self.c_entries["phone"].get().strip()
        location = self.c_entries["location"].get().strip()
        if not name:
            messagebox.showwarning("Name required", "Enter the customer's name.")
            return
        if any(c["name"].lower() == name.lower() for c in self.data["customers"]):
            messagebox.showerror("Duplicate", "This customer already exists.")
            return
        self.data["customers"].append({
            "id": self.next_id(self.data["customers"]),
            "name": name, "phone": phone, "location": location
        })
        save_data(self.data)
        for e in self.c_entries.values():
            e.delete(0, "end")
        self.refresh_all()

    def customer_balance(self, customer_id):
        bills = sum(b["pending"] for b in self.data["bills"] if b["customer_id"] == customer_id)
        return round(bills, 2)

    def selected_customer(self):
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showwarning("Select customer", "Select a customer first.")
            return None
        return next((c for c in self.data["customers"] if str(c["id"]) == selected[0]), None)

    def record_payment(self):
        c = self.selected_customer()
        if not c:
            return
        balance = self.customer_balance(c["id"])
        if balance <= 0:
            messagebox.showinfo("No pending balance", "This customer has no pending amount.")
            return
        from tkinter.simpledialog import askfloat
        amount = askfloat("Record payment", f"Outstanding balance: {money(balance)}\nAmount received:",
                          minvalue=0.01, maxvalue=balance)
        if amount is None:
            return
        # Apply payment to oldest unpaid bills first.
        remaining = amount
        for bill in sorted(self.data["bills"], key=lambda b: (b["date"], b["id"])):
            if bill["customer_id"] == c["id"] and bill["pending"] > 0 and remaining > 0:
                part = min(bill["pending"], remaining)
                bill["pending"] -= part
                bill["paid"] += part
                remaining -= part
        self.data["payments"].append({
            "id": self.next_id(self.data["payments"]), "date": today(),
            "customer_id": c["id"], "bill_id": None, "amount": amount
        })
        save_data(self.data)
        self.refresh_all()
        messagebox.showinfo("Payment saved", f"Received {money(amount)} from {c['name']}.")

    def customer_history(self):
        c = self.selected_customer()
        if not c:
            return
        lines = [f"Customer: {c['name']}", f"Phone: {c['phone']}",
                 f"Location: {c['location']}", f"Current pending: {money(self.customer_balance(c['id']))}", "", "Bills:"]
        for b in self.data["bills"]:
            if b["customer_id"] == c["id"]:
                lines.append(f"Bill #{b['id']} | {b['date']} | Total {money(b['total'])} | Pending {money(b['pending'])}")
        lines.append("\nPayments:")
        for p in self.data["payments"]:
            if p["customer_id"] == c["id"]:
                lines.append(f"{p['date']} | {money(p['amount'])}")
        messagebox.showinfo("Customer history", "\n".join(lines))

    def build_temporary_tab(self):
        self.page_title(self.temporary_tab, "Temporary Customer Sales",
                        "One-time sales are recorded here without creating permanent customer profiles.")
        tk.Label(self.temporary_tab, text="Customer names entered during billing are saved with each temporary sale.",
                 fg="#667085", font=("Arial", 9)).pack(anchor="w", padx=16)
        self.temporary_tree = self.make_tree(self.temporary_tab,
            ("bill", "customer", "date", "time", "total", "received"),
            ("Bill #", "Customer Name", "Date", "Time", "Bill Total", "Received"))
        self.temporary_tree.pack(fill="both", expand=True, padx=15, pady=10)

    def refresh_temporary(self):
        if not hasattr(self, "temporary_tree"): return
        for item in self.temporary_tree.get_children(): self.temporary_tree.delete(item)
        for b in self.data["bills"]:
            if b["customer_type"] == "Temporary":
                self.temporary_tree.insert("", "end", iid=str(b["id"]),
                    values=(b["id"], b.get("customer_name", "Walk-in Customer"), b["date"], b["time"], money(b["total"]), money(b["paid"])))

    def build_pending_tab(self):
        self.page_title(self.pending_tab, "Pending Payments & Reminders",
                        "Permanent customers with outstanding balances are shown here.")
        tk.Button(self.pending_tab, text="Refresh Reminder Queue",
                  command=self.refresh_pending, bg="#607F7B", fg="white").pack(anchor="w", padx=15, pady=5)
        self.pending_tree = self.make_tree(self.pending_tab,
            ("name", "phone", "location", "balance"),
            ("Customer", "Phone", "Location", "Pending Amount"))
        self.pending_tree.pack(fill="both", expand=True, padx=15, pady=10)
        self.queue_label = tk.Label(self.pending_tab, text="Queue: 0 reminders",
                                    fg="#667085", font=("Arial", 10))
        self.queue_label.pack(anchor="w", padx=18, pady=5)
        tk.Label(self.pending_tab, text="Refresh rebuilds the FIFO list from all permanent customers who still owe money.",
                 fg="#667085", font=("Arial", 9)).pack(anchor="w", padx=18, pady=2)

    def refresh_pending(self):
        if not hasattr(self, "pending_tree"):
            return
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        # QUEUE: add pending customers in order, then display FIFO reminders.
        self.reminder_queue = []
        for c in self.data["customers"]:
            bal = self.customer_balance(c["id"])
            if bal > 0:
                self.reminder_queue.append(c)
        for c in self.reminder_queue:
            self.pending_tree.insert("", "end", iid=str(c["id"]),
                values=(c["name"], c["phone"], c["location"], money(self.customer_balance(c["id"]))))
        self.queue_label.config(text=f"Queue: {len(self.reminder_queue)} pending customer reminder(s)")

    def build_reports_tab(self):
        self.page_title(self.reports_tab, "Daily Report & Profit Calculator",
                        "Choose a report view. Expenses are itemised and included in estimated profit.")
        actions = tk.Frame(self.reports_tab); actions.pack(fill="x", padx=15, pady=5)
        for label, view in [("Overview", "overview"), ("Sales & Bills", "sales"),
                            ("Payments & Pending", "payments"), ("Expenses", "expenses"),
                            ("Stock", "stock"), ("Profit", "profit")]:
            tk.Button(actions, text=label, command=lambda v=view: self.show_report(v)).pack(side="left", padx=3)
        tk.Button(actions, text="Add Expense", command=self.add_expense, bg="#607F7B", fg="white").pack(side="left", padx=8)
        tk.Button(actions, text="Refresh", command=lambda: self.show_report("overview")).pack(side="left", padx=3)
        tk.Button(actions, text="Close Shop", command=self.close_shop).pack(side="right", padx=3)
        self.report_text = tk.Text(self.reports_tab, height=22, wrap="word", font=("Consolas", 10), bg="white", fg="#344054")
        self.report_text.pack(fill="both", expand=True, padx=15, pady=10)
        self.show_report("overview")

    def refresh_report(self):
        self.show_report("overview")

    def show_report(self, view="overview"):
        if not hasattr(self, "report_text"): return
        bills=[b for b in self.data["bills"] if b.get("date")==today()]
        payments=[x for x in self.data["payments"] if x.get("date")==today()]
        expenses=[x for x in self.data["expenses"] if x.get("date")==today()]
        sales=sum(b["total"] for b in bills); received=sum(x["amount"] for x in payments)
        pending=sum(b["pending"] for b in bills)
        cost=sum(i["qty"]*i["cost"] for b in bills for i in b["items"])
        expense_total=sum(x["amount"] for x in expenses); profit=sales-cost-expense_total
        lines=[f"HISAB BOOK | {today()}", "="*66]
        if view in ("overview","sales"):
            lines += ["SALES & BILLS", f"Bills generated: {len(bills)}", f"Total sales: {money(sales)}"]
            for b in bills: lines.append(f"Bill #{b['id']} | {b.get('customer_name','Customer')} | {money(b['total'])}")
        if view in ("overview","payments"):
            lines += ["", "PAYMENTS & PENDING", f"Cash received today: {money(received)}", f"Pending from today's bills: {money(pending)}"]
            for x in payments: lines.append(f"Payment | Customer ID: {x.get('customer_id') or '-'} | {money(x['amount'])}")
        if view in ("overview","expenses"):
            lines += ["", "EXPENSE DETAILS", f"Total expenses: {money(expense_total)}"]
            lines += [f"{x.get('description','Expense')} | {money(x['amount'])}" for x in expenses] or ["No expenses entered today."]
        if view in ("overview","stock"):
            lines += ["", "CURRENT STOCK"]
            lines += [f"{p['name']} ({p['category']}): {p['qty']} remaining; low-stock limit {p['min_qty']}" for p in self.data["products"]] or ["No products registered."]
        if view in ("overview","profit"):
            lines += ["", "ESTIMATED PROFIT CALCULATION", f"Sales revenue: {money(sales)}", f"Cost of products sold: -{money(cost)}", f"Shop expenses: -{money(expense_total)}", "-"*45, f"Estimated profit: {money(profit)}", "", "Note: pending credit is included in sales, not cash received."]
        self.report_text.delete("1.0","end"); self.report_text.insert("1.0","\n".join(lines))

    def add_expense(self):
        from tkinter.simpledialog import askstring, askfloat
        description = askstring("Shop expense", "Enter expense description:")
        if not description:
            return
        amount = askfloat("Shop expense", "Enter expense amount (Rs.):", minvalue=0.01)
        if amount is None:
            return
        self.data["expenses"].append({"date": today(), "description": description, "amount": amount})
        save_data(self.data)
        self.refresh_report()
        messagebox.showinfo("Expense saved", f"{description}: {money(amount)}")

    def close_shop(self):
        save_data(self.data)
        self.refresh_report()
        messagebox.showinfo("Shop closing", "Today's records have been saved. You can close the application safely.")

    def make_tree(self, parent, columns, headings):
        wrapper = tk.Frame(parent)
        tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=10)
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=135, anchor="center")
        scroll = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        wrapper.pack(fill="both", expand=True, padx=15, pady=10)
        # The Treeview is returned for selecting rows; its wrapper is already placed.
        return tree

    def next_id(self, records):
        return max([r["id"] for r in records], default=0) + 1

    def refresh_products(self):
        if not hasattr(self, "product_tree"):
            return
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        for p in self.data["products"]:
            self.product_tree.insert("", "end", iid=str(p["id"]),
                values=(p["name"], p["category"], money(p["cost"]),
                        money(p["price"]), p["qty"], p["min_qty"]))
        if hasattr(self, "bill_product"):
            self.bill_product["values"] = [p["name"] for p in self.data["products"]]

    def refresh_customers(self):
        if not hasattr(self, "customer_tree"):
            return
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
        for c in self.data["customers"]:
            self.customer_tree.insert("", "end", iid=str(c["id"]),
                values=(c["name"], c["phone"], c["location"], money(self.customer_balance(c["id"]))))
        self.refresh_customer_choices()

    def refresh_customer_choices(self):
        if hasattr(self, "bill_customer"):
            self.bill_customer["values"] = [c["name"] for c in self.data["customers"]]

    def refresh_all(self):
        self.refresh_products()
        self.refresh_customers()
        self.refresh_temporary()
        self.refresh_pending()
        self.refresh_report()
        if hasattr(self, "dashboard_tab"):
            self.build_dashboard()


if __name__ == "__main__":
    root = tk.Tk()
    app = HisabBook(root)
    root.mainloop()
