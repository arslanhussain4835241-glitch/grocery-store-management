# ==========================================================
#   GROCERY STORE MANAGEMENT SYSTEM (SQLite Version)
# ==========================================================

import os
import sqlite3

# ---------- Store settings ----------
# Store the database file in the same folder as this script
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "store.db")

# Starter products inserted only the first time the database is created
starter_products = {
    "milk":             {"price": 250, "quantity": 50,  "unit": "litre"},
    "bread":            {"price": 120, "quantity": 40,  "unit": "packet"},
    "eggs":             {"price": 350, "quantity": 60,  "unit": "dozen"},
    "sugar":            {"price": 180, "quantity": 100, "unit": "kg"},
    "rice":             {"price": 320, "quantity": 80,  "unit": "kg"},
    "flour":            {"price": 150, "quantity": 70,  "unit": "kg"},
    "cooking oil":      {"price": 550, "quantity": 30,  "unit": "litre"},
    "tea":              {"price": 600, "quantity": 25,  "unit": "packet"},
    "salt":             {"price": 60,  "quantity": 90,  "unit": "kg"},
    "lentils":          {"price": 280, "quantity": 45,  "unit": "kg"},
    "butter":           {"price": 450, "quantity": 20,  "unit": "packet"},
    "yogurt":           {"price": 200, "quantity": 35,  "unit": "kg"},
    "chicken":          {"price": 650, "quantity": 15,  "unit": "kg"},
    "onions":           {"price": 120, "quantity": 60,  "unit": "kg"},
    "potatoes":         {"price": 90,  "quantity": 75,  "unit": "kg"},
    "tomatoes":         {"price": 140, "quantity": 55,  "unit": "kg"},
    "biscuits":         {"price": 100, "quantity": 100, "unit": "packet"},
    "juice":            {"price": 220, "quantity": 40,  "unit": "bottle"},
    "soap":             {"price": 130, "quantity": 50,  "unit": "piece"},
    "red chili powder": {"price": 400, "quantity": 20,  "unit": "packet"},
}

# Units that can only be sold as whole numbers (no decimals allowed)
whole_units = ["dozen", "packet", "piece", "bottle"]

# Database connection (created in setup_database)
conn = None
cursor = None


# ---------- Database setup & helpers ----------
def setup_database():
    """Connect to SQLite, create the products table, and seed starter data if empty."""
    global conn, cursor
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            name TEXT PRIMARY KEY,
            price INTEGER NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        for name in starter_products:
            item = starter_products[name]
            cursor.execute(
                "INSERT INTO products (name, price, quantity, unit) VALUES (?, ?, ?, ?)",
                (name, item["price"], item["quantity"], item["unit"]),
            )
        conn.commit()


def get_product(name):
    """Fetch one product from the database as a dict, or return None if not found."""
    cursor.execute(
        "SELECT name, price, quantity, unit FROM products WHERE name = ?",
        (name,),
    )
    row = cursor.fetchone()
    if row is None:
        return None
    return {
        "name": row[0],
        "price": row[1],
        "quantity": clean_number(row[2]),
        "unit": row[3],
    }


def close_database():
    """Close the SQLite connection safely."""
    if conn is not None:
        conn.close()


# ---------- Input & formatting helper functions ----------
def get_product_name(message):
    """Ask for a product name and return it in lowercase without extra spaces."""
    return input(message).strip().lower()


def get_existing_product(message, not_found_message="Product not found."):
    """Ask for a product name. Return its dict if it exists, otherwise print a message and return None."""
    name = get_product_name(message)
    item = get_product(name)
    if item is not None:
        return item
    print(not_found_message)
    return None


def get_positive_number(message):
    """Keep asking until the user enters a whole number greater than zero."""
    while True:
        text = input(message).strip()
        if text.isascii() and text.isdigit():
            number = int(text)
            if number > 0:
                return number
            else:
                print("Error: Value must be greater than zero. Try again.")
        else:
            print("Error: Please enter a valid positive whole number.")


def clean_number(number):
    """Round to 2 decimals and show whole values without '.0' (e.g. 3.0 becomes 3)."""
    number = round(number, 2)
    if number == int(number):
        return int(number)
    return number


def is_whole_unit(unit):
    """Return True if this unit cannot be sold in decimals (dozen, packet, piece...)."""
    return unit in whole_units


def is_decimal(number):
    """Return True if the number has a decimal part (like 1.5)."""
    return number != int(number)


def get_valid_quantity(message, unit):
    """Keep asking until a valid positive quantity for this unit is entered."""
    while True:
        text = input(message).strip()
        digits_only = text.replace(".", "", 1)
        if digits_only.isascii() and digits_only.isdigit():
            raw_number = float(text)
            if is_whole_unit(unit) and is_decimal(raw_number):
                print("Error: Products sold per", unit, "must have a whole number quantity.")
            else:
                number = clean_number(raw_number)
                if number > 0:
                    return number
                else:
                    print("Error: Quantity must be greater than zero (at least 0.01). Try again.")
        else:
            print("Error: Please enter a valid positive number (e.g. 1, 0.5, 2.75).")


def ask_yes_or_no(message):
    """Ask a yes/no question. Returns True for yes and False for no."""
    while True:
        answer = input(message).strip().lower()
        if answer == "yes" or answer == "y":
            return True
        elif answer == "no" or answer == "n":
            return False
        else:
            print("Please type yes or no.")


# ---------- Main feature functions ----------
def display_products():
    """Show all products from the database in a table."""
    cursor.execute("SELECT name, price, quantity, unit FROM products ORDER BY rowid")
    rows = cursor.fetchall()

    print("\n" + "=" * 70)
    print("                          ALL PRODUCTS")
    print("=" * 70)
    print("No.  Product Name        Price                  Available")
    print("-" * 70)
    number = 1
    for row in rows:
        name = row[0]
        price = row[1]
        quantity = clean_number(row[2])
        unit = row[3]
        price_text = "Rs. " + str(price) + " per " + unit
        stock_text = str(quantity) + " " + unit
        print(str(number).ljust(5) + name.ljust(20) + price_text.ljust(23) + stock_text)
        number = number + 1
    print("=" * 70)
    print("Total products:", len(rows))


def add_product():
    """Add a new product to the database if it does not already exist."""
    print("\n--- Add New Product ---")
    name = get_product_name("Enter new product name: ")
    if name == "":
        print("Product name cannot be empty.")
    elif get_product(name) is not None:
        print("Product already exists. Duplicate products are not allowed.")
    else:
        price = get_positive_number("Enter price (Rs.): ")
        unit = input("Enter measurement unit (e.g. kg, litre, packet, dozen, piece): ").strip().lower()
        while unit == "":
            print("Error: Unit cannot be empty.")
            unit = input("Enter measurement unit (e.g. kg, litre, packet, dozen, piece): ").strip().lower()
        quantity = get_valid_quantity("Enter initial quantity: ", unit)

        cursor.execute(
            "INSERT INTO products (name, price, quantity, unit) VALUES (?, ?, ?, ?)",
            (name, price, quantity, unit),
        )
        conn.commit()
        print("Success:", name, "has been added to the store.")


def remove_product():
    """Remove a product from the database after confirmation."""
    print("\n--- Remove Product ---")
    item = get_existing_product("Enter product name to remove: ")
    if item is not None:
        name = item["name"]
        if ask_yes_or_no("Are you sure you want to remove " + name + "? (yes/no): "):
            cursor.execute("DELETE FROM products WHERE name = ?", (name,))
            conn.commit()
            print("Success:", name, "has been removed.")
        else:
            print("Removal cancelled.")


def search_product():
    """Search for a product in the database and show its details."""
    print("\n--- Search Product ---")
    item = get_existing_product("Enter product name to search: ", "Product is unavailable.")
    if item is not None:
        print("Product found!")
        print("Name              :", item["name"])
        print("Price             : Rs.", item["price"], "per", item["unit"])
        print("Available quantity:", item["quantity"], item["unit"])


def update_price():
    """Change the price of an existing product in the database."""
    print("\n--- Update Product Price ---")
    item = get_existing_product("Enter product name: ")
    if item is not None:
        name = item["name"]
        print("Current price: Rs.", item["price"], "per", item["unit"])
        new_price = get_positive_number("Enter new price (Rs.): ")
        cursor.execute(
            "UPDATE products SET price = ? WHERE name = ?",
            (new_price, name),
        )
        conn.commit()
        print("Success: Price of", name, "is now Rs.", new_price)


def receive_stock():
    """Add newly arrived stock to an existing product in the database."""
    print("\n--- Receive New Stock ---")
    item = get_existing_product("Enter product name: ")
    if item is not None:
        name = item["name"]
        unit = item["unit"]
        previous = item["quantity"]
        print("Previous stock:", previous, unit)
        received = get_valid_quantity("Enter quantity received (" + unit + "): ", unit)
        updated = clean_number(previous + received)
        cursor.execute(
            "UPDATE products SET quantity = ? WHERE name = ?",
            (updated, name),
        )
        conn.commit()
        print("New stock received:", received, unit)
        print("Updated stock:", updated, unit)


def print_bill(bill, grand_total):
    """Display the final bill. 'bill' is a list of purchased items."""
    print("\n" + "=" * 60)
    print("                      FINAL BILL")
    print("=" * 60)
    print("Product".ljust(20) + "Quantity".ljust(14) + "Unit Price".ljust(14) + "Total")
    print("-" * 60)
    for entry in bill:
        quantity_text = str(entry["quantity"]) + " " + entry["unit"]
        print(
            entry["name"].ljust(20)
            + quantity_text.ljust(14)
            + ("Rs. " + str(entry["price"])).ljust(14)
            + "Rs. " + str(entry["total"])
        )
    print("-" * 60)
    print("GRAND TOTAL: Rs.", clean_number(grand_total))
    print("=" * 60)
    print("        Thank you for shopping with us!")


def purchase_products():
    """Let a customer buy one or more products, update stock, and print the bill."""
    print("\n--- Purchase Products ---")

    bill = []
    grand_total = 0

    buying = True
    while buying:
        name = get_product_name("\nEnter product name: ")
        item = get_product(name)

        if item is None:
            print("Product not available in our store.")
        elif item["quantity"] == 0:
            print("Out of Stock.")
        else:
            unit = item["unit"]
            print(
                "Price: Rs.", item["price"], "per", unit,
                "| Available:", item["quantity"], unit,
            )
            wanted = get_valid_quantity("How much do you want (" + unit + ")? ", unit)

            if wanted > item["quantity"]:
                print("Insufficient Stock.")
            else:
                product_total = clean_number(item["price"] * wanted)
                grand_total = clean_number(grand_total + product_total)

                bill.append({
                    "name": name,
                    "quantity": wanted,
                    "unit": unit,
                    "price": item["price"],
                    "total": product_total,
                })

                updated_quantity = clean_number(item["quantity"] - wanted)
                cursor.execute(
                    "UPDATE products SET quantity = ? WHERE name = ?",
                    (updated_quantity, name),
                )
                conn.commit()
                print("Added to bill:", wanted, unit, "of", name, "= Rs.", product_total)

        buying = ask_yes_or_no("Do you want to purchase another product? (yes/no): ")

    if len(bill) == 0:
        print("\nNo products were purchased.")
    else:
        print_bill(bill, grand_total)


# ---------- Main program ----------
def show_menu():
    print("\n" + "=" * 40)
    print("   GROCERY STORE MANAGEMENT SYSTEM")
    print("=" * 40)
    print("1. Display All Products")
    print("2. Add New Product")
    print("3. Remove Product")
    print("4. Search Product")
    print("5. Update Product Price")
    print("6. Receive New Stock")
    print("7. Purchase Products")
    print("8. Exit")
    print("=" * 40)


def main():
    setup_database()
    running = True
    while running:
        show_menu()
        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            display_products()
        elif choice == "2":
            add_product()
        elif choice == "3":
            remove_product()
        elif choice == "4":
            search_product()
        elif choice == "5":
            update_price()
        elif choice == "6":
            receive_stock()
        elif choice == "7":
            purchase_products()
        elif choice == "8":
            close_database()
            print("\nThank you for using the Grocery Store Management System. Goodbye!")
            running = False
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
