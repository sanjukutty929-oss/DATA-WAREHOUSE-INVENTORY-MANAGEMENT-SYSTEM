import sqlite3


# Custom Exception
class InsufficientStockError(Exception):
    pass


# Database Class
class InventoryDatabase:

    def __init__(self):
        self.connection = sqlite3.connect("warehouse.db")
        self.cursor = self.connection.cursor()

        # Create table if it does not exist
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                item_id INTEGER PRIMARY KEY,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL
            )
        """)

        self.connection.commit()

    def add_product(self, item_id, item_name, quantity, price):
        try:
            self.cursor.execute("""
                INSERT INTO inventory
                (item_id, item_name, quantity, price)
                VALUES (?, ?, ?, ?)
            """, (item_id, item_name, quantity, price))

            self.connection.commit()

        except sqlite3.IntegrityError:
            print("Error: Item ID already exists.")

    def find_product(self, item_id):
        self.cursor.execute("""
            SELECT item_id, item_name, quantity, price
            FROM inventory
            WHERE item_id = ?
        """, (item_id,))

        return self.cursor.fetchone()

    def add_stock(self, item_id, amount):

        product = self.find_product(item_id)

        if product is None:
            print("Error: Product not found.")
            return

        if amount <= 0:
            raise ValueError("Quantity must be greater than zero.")

        new_quantity = product[2] + amount

        self.cursor.execute("""
            UPDATE inventory
            SET quantity = ?
            WHERE item_id = ?
        """, (new_quantity, item_id))

        self.connection.commit()

        print("Stock added successfully.")

    def remove_stock(self, item_id, amount):

        product = self.find_product(item_id)

        if product is None:
            print("Error: Product not found.")
            return

        if amount <= 0:
            raise ValueError("Quantity must be greater than zero.")

        if amount > product[2]:
            raise InsufficientStockError(
                "Insufficient stock available."
            )

        new_quantity = product[2] - amount

        self.cursor.execute("""
            UPDATE inventory
            SET quantity = ?
            WHERE item_id = ?
        """, (new_quantity, item_id))

        self.connection.commit()

        print("Stock removed successfully.")

    def display_product(self, item_id):

        product = self.find_product(item_id)

        if product is None:
            print("Error: Product not found.")
            return

        item_id, name, quantity, price = product
        total_value = quantity * price

        print("\nProduct Details")
        print("----------------")
        print(f"Item ID           : {item_id}")
        print(f"Item Name         : {name}")
        print(f"Available Quantity: {quantity}")
        print(f"Price Per Item    : {price:g}")
        print(f"Total Value       : {total_value:g}")

    def display_all_products(self):

        self.cursor.execute("""
            SELECT item_id, item_name, quantity, price
            FROM inventory
        """)

        products = self.cursor.fetchall()

        if not products:
            print("\nInventory is empty.")
            return

        print("\n========== WAREHOUSE INVENTORY ==========")

        total_warehouse_value = 0

        for item_id, name, quantity, price in products:

            total_value = quantity * price
            total_warehouse_value += total_value

            print(f"\nItem ID           : {item_id}")
            print(f"Item Name         : {name}")
            print(f"Available Quantity: {quantity}")
            print(f"Price Per Item    : {price:g}")
            print(f"Inventory Value   : {total_value:g}")
            print("-----------------------------------------")

        print(f"Total Warehouse Value: {total_warehouse_value:g}")

    def close_database(self):
        self.connection.close()


# Inventory Item Class
class InventoryItem:

    def __init__(self, item_id, item_name, quantity, price):
        self.__item_id = item_id
        self.__item_name = item_name
        self.__quantity = quantity
        self.__price = price

    def validate(self):

        if self.__item_id <= 0:
            raise ValueError("Item ID must be positive.")

        if self.__quantity < 0:
            raise ValueError("Quantity cannot be negative.")

        if self.__price < 0:
            raise ValueError("Price cannot be negative.")


# Main Program
database = InventoryDatabase()

while True:

    print("\n======================================")
    print("   WAREHOUSE INVENTORY MANAGEMENT")
    print("======================================")
    print("1. Add New Product")
    print("2. Add Stock")
    print("3. Remove Stock")
    print("4. Check Product")
    print("5. Display All Products")
    print("6. Exit")
    print("======================================")

    try:

        choice = int(input("Enter your choice: "))

        # Add new product
        if choice == 1:

            item_id = int(input("Enter Item ID: "))
            item_name = input("Enter Item Name: ")
            quantity = int(input("Enter Quantity: "))
            price = float(input("Enter Price: "))

            item = InventoryItem(
                item_id,
                item_name,
                quantity,
                price
            )

            item.validate()

            database.add_product(
                item_id,
                item_name,
                quantity,
                price
            )

            print("Product added successfully.")

        # Add stock
        elif choice == 2:

            item_id = int(input("Enter Item ID: "))
            amount = int(input("Enter Quantity to Add: "))

            database.add_stock(item_id, amount)

        # Remove stock
        elif choice == 3:

            item_id = int(input("Enter Item ID: "))
            amount = int(input("Enter Quantity to Remove: "))

            database.remove_stock(item_id, amount)

        # Check product
        elif choice == 4:

            item_id = int(input("Enter Item ID: "))

            database.display_product(item_id)

        # Display all products
        elif choice == 5:

            database.display_all_products()

        # Exit
        elif choice == 6:

            database.close_database()

            print("\nDatabase closed successfully.")
            print("Thank you for using the system.")
            break

        else:
            print("Error: Invalid choice.")

    except InsufficientStockError as e:
        print(f"\nError: {e}")

    except ValueError as e:
        print(f"\nError: {e}")

    except sqlite3.Error as e:
        print(f"\nDatabase Error: {e}")

    except Exception as e:
        print(f"\nUnexpected Error: {e}")
