import json
import os
from datetime import datetime

DATA_FILE = "inventory.json"


class Product:
    """Represents a single product in the store's inventory."""

    def __init__(self, sku, name, price, quantity):
        self.sku = sku
        self.name = name
        self.price = price
        self.quantity = quantity

    def to_dict(self):
        return {
            "sku": self.sku,
            "name": self.name,
            "price": self.price,
            "quantity": self.quantity,
        }

    @staticmethod
    def from_dict(data):
        return Product(data["sku"], data["name"], data["price"], data["quantity"])

    def __str__(self):
        return f"[{self.sku}] {self.name} - ${self.price:.2f} - Stock: {self.quantity}"


class Inventory:
    """Holds all products and handles saving/loading and sales."""

    def __init__(self):
        self.products = {}
        self.sales_log = []
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data.get("products", []):
                    product = Product.from_dict(item)
                    self.products[product.sku] = product
                self.sales_log = data.get("sales_log", [])

    def save(self):
        data = {
            "products": [p.to_dict() for p in self.products.values()],
            "sales_log": self.sales_log,
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_product(self, sku, name, price, quantity):
        if sku in self.products:
            print("A product with that SKU already exists. Use restock instead.")
            return
        self.products[sku] = Product(sku, name, price, quantity)
        self.save()
        print(f"Product '{name}' added.")

    def restock(self, sku, quantity):
        if sku not in self.products:
            print("Product not found.")
            return
        self.products[sku].quantity += quantity
        self.save()
        print(f"Stock updated. New quantity: {self.products[sku].quantity}")

    def sell_product(self, sku, quantity):
        if sku not in self.products:
            print("Product not found.")
            return
        product = self.products[sku]
        if quantity > product.quantity:
            print(f"Not enough stock. Only {product.quantity} available.")
            return

        product.quantity -= quantity
        total = product.price * quantity

        sale_record = {
            "sku": sku,
            "name": product.name,
            "quantity": quantity,
            "unit_price": product.price,
            "total": total,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.sales_log.append(sale_record)
        self.save()

        print(f"Sale registered: {quantity} x {product.name} = ${total:.2f}")

    def list_products(self):
        if not self.products:
            print("No products in inventory.")
            return
        print("\n--- Current Inventory ---")
        for product in self.products.values():
            print(product)

    def low_stock_report(self, threshold=5):
        low_stock = [p for p in self.products.values() if p.quantity <= threshold]
        if not low_stock:
            print(f"No products at or below {threshold} units.")
            return
        print(f"\n--- Low Stock (<= {threshold}) ---")
        for product in low_stock:
            print(product)

    def sales_report(self):
        if not self.sales_log:
            print("No sales recorded yet.")
            return
        total_revenue = sum(sale["total"] for sale in self.sales_log)
        print("\n--- Sales Report ---")
        for sale in self.sales_log:
            print(f"{sale['timestamp']} | {sale['quantity']} x {sale['name']} = ${sale['total']:.2f}")
        print(f"\nTotal revenue: ${total_revenue:.2f}")
        print(f"Total transactions: {len(self.sales_log)}")


def print_menu():
    print("\n===== Inventory & Sales Tracker =====")
    print("1. Add new product")
    print("2. Restock product")
    print("3. Register a sale")
    print("4. View inventory")
    print("5. Low stock report")
    print("6. Sales report")
    print("0. Exit")


def main():
    inventory = Inventory()

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            sku = input("SKU: ").strip()
            name = input("Product name: ").strip()
            try:
                price = float(input("Price: "))
                quantity = int(input("Initial quantity: "))
            except ValueError:
                print("Invalid price or quantity.")
                continue
            inventory.add_product(sku, name, price, quantity)

        elif choice == "2":
            sku = input("SKU to restock: ").strip()
            try:
                quantity = int(input("Quantity to add: "))
            except ValueError:
                print("Invalid quantity.")
                continue
            inventory.restock(sku, quantity)

        elif choice == "3":
            sku = input("SKU sold: ").strip()
            try:
                quantity = int(input("Quantity sold: "))
            except ValueError:
                print("Invalid quantity.")
                continue
            inventory.sell_product(sku, quantity)

        elif choice == "4":
            inventory.list_products()

        elif choice == "5":
            inventory.low_stock_report()

        elif choice == "6":
            inventory.sales_report()

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
