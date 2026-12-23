"""Stock levels and the stock movement history.

Every change to a product's quantity goes through change_stock(), so
stock can never become negative and every change is recorded.
"""

from modules import store
from modules.utils import make_id, money_label, now_text

# Name of the table column that shows the little stock-level bar.
LEVEL_COLUMN = "Stock level"

# Colour of the pill for each stock status.
STATUS_TONES = {"In stock": "green", "Low stock": "amber", "Out of stock": "red"}

# Text shown for each stock status.
STATUS_BADGES = {
    "In stock": "🟢 In stock",
    "Low stock": "🟠 Low stock",
    "Out of stock": "🔴 Out of stock",
}


def get_product_or_error(product_id):
    """Return the product dictionary or raise a ValueError."""
    if product_id not in store.products:
        raise ValueError(f"Product {product_id} no longer exists.")
    return store.products[product_id]


def check_whole_number(value, label):
    """Raise a ValueError unless value is a whole number above zero."""
    if not isinstance(value, int):
        raise ValueError(f"{label} must be a whole number.")
    if value <= 0:
        raise ValueError(f"{label} must be greater than zero.")


def get_status(product):
    """Return 'Out of stock', 'Low stock' or 'In stock'."""
    if product["quantity"] == 0:
        return "Out of stock"
    if product["quantity"] <= product["min_stock"]:
        return "Low stock"
    return "In stock"


def status_badge(product):
    """The status with a coloured circle, for tables."""
    return STATUS_BADGES[get_status(product)]


def stock_level_percent(product):
    """How full the shelf is: 0-100, where 100 means twice the minimum level or more."""
    target = product["min_stock"] * 2
    if target <= 0:
        target = 1
    percent = product["quantity"] * 100 // target
    if percent > 100:
        percent = 100
    return percent


def stock_label(product_id):
    """Text for drop-down lists: 'P001 - Basmati Rice (in stock: 40)'."""
    product = store.products.get(product_id)
    if product is None:
        return product_id
    return f"{product_id} - {product['name']} (in stock: {product['quantity']})"


def record_movement(product, movement_type, change, note):
    """Add one line to the stock history (call AFTER the quantity changed)."""
    number = store.next_number("movement")
    store.stock_history.append(
        {
            "movement_id": make_id("M", number, 4),
            "time": now_text(),
            "product_id": product["product_id"],
            "product_name": product["name"],
            "type": movement_type,
            "change": change,
            "balance": product["quantity"],
            "note": note,
        }
    )


def change_stock(product_id, change, movement_type, note=""):
    """Add (positive change) or remove (negative change) units.

    Raises ValueError if the product is missing or if the result
    would be negative. Returns the new quantity.
    """
    product = get_product_or_error(product_id)
    new_quantity = product["quantity"] + change
    if new_quantity < 0:
        raise ValueError(
            f"Not enough stock for {product['name']}. "
            f"Available: {product['quantity']}, requested: {-change}."
        )
    product["quantity"] = new_quantity
    record_movement(product, movement_type, change, note)
    return new_quantity


def add_stock(product_id, quantity, note=""):
    """Receive new stock. Returns (success, message)."""
    try:
        check_whole_number(quantity, "Quantity")
        product = get_product_or_error(product_id)
        new_quantity = change_stock(product_id, quantity, "Stock added", note)
    except ValueError as error:
        return False, str(error)
    return True, f"Added {quantity} units to {product['name']}. New stock: {new_quantity}."


def reduce_stock(product_id, quantity, reason, note=""):
    """Remove stock (damage, expiry, ...). Returns (success, message)."""
    try:
        check_whole_number(quantity, "Quantity")
        product = get_product_or_error(product_id)
        full_note = reason
        if note != "":
            full_note = reason + ": " + note
        new_quantity = change_stock(product_id, -quantity, "Stock reduced", full_note)
    except ValueError as error:
        return False, str(error)
    return True, f"Removed {quantity} units from {product['name']}. New stock: {new_quantity}."


def products_with_status(status):
    """A list of the products that have the given status."""
    matches = []
    for product in store.products.values():
        if get_status(product) == status:
            matches.append(product)
    return matches


def low_stock_products():
    return products_with_status("Low stock")


def out_of_stock_products():
    return products_with_status("Out of stock")


def stock_rows(product_list):
    """Rows for the stock-levels table."""
    rows = []
    for product in product_list:
        rows.append(
            {
                "ID": product["product_id"],
                "Product": product["name"],
                "Category": product["category"],
                "In stock": product["quantity"],
                "Minimum level": product["min_stock"],
                LEVEL_COLUMN: stock_level_percent(product),
                "Status": status_badge(product),
                money_label("Stock value"): product["quantity"] * product["purchase_price"],
            }
        )
    return rows


def movement_rows(product_id="All", movement_type="All"):
    """Rows for the history table, newest first, with optional filters."""
    rows = []
    for movement in store.stock_history[::-1]:
        if product_id != "All" and movement["product_id"] != product_id:
            continue
        if movement_type != "All" and movement["type"] != movement_type:
            continue
        rows.append(
            {
                "Time": movement["time"],
                "Product ID": movement["product_id"],
                "Product": movement["product_name"],
                "Type": movement["type"],
                "Change": movement["change"],
                "Balance after": movement["balance"],
                "Note": movement["note"],
            }
        )
    return rows


def movement_types():
    """The different movement types that exist in the history (a set, then a sorted list)."""
    found = set()
    for movement in store.stock_history:
        found.add(movement["type"])
    return sorted(found)
