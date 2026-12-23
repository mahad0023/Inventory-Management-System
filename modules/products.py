"""Product management: add, edit, delete and search products.

Every function that changes data returns (success, message) so the
pages can show a clear green or red message.
"""

from modules import inventory, store
from modules.utils import clean_text, combine_messages, make_id, money_label


def list_products():
    """All products as a list (in the order they were added)."""
    return list(store.products.values())


def all_categories():
    """Category names in alphabetical order."""
    return sorted(store.categories)


def product_label(product_id):
    """Text for drop-down lists: 'P001 - Basmati Rice'."""
    product = store.products.get(product_id)
    if product is None:
        return product_id
    return product_id + " - " + product["name"]


def find_by_name(name):
    """Return the product with this name (ignoring capitals), or None."""
    wanted = name.lower()
    for product in store.products.values():
        if product["name"].lower() == wanted:
            return product
    return None


def name_in_use(name, ignore_id=""):
    """True if another product already has this name."""
    existing = find_by_name(name)
    if existing is None:
        return False
    return existing["product_id"] != ignore_id


def check_details(name, category, purchase_price, selling_price, quantity, min_stock):
    """Return a list of problems (an empty list means everything is fine)."""
    problems = []
    if name == "":
        problems.append("Product name is required.")
    if category == "":
        problems.append("Category is required.")
    if purchase_price < 0:
        problems.append("Purchase price cannot be negative.")
    if selling_price <= 0:
        problems.append("Selling price must be greater than zero.")
    if selling_price < purchase_price:
        problems.append("Selling price cannot be lower than the purchase price.")
    if quantity < 0:
        problems.append("Quantity cannot be negative.")
    if min_stock < 0:
        problems.append("Minimum stock level cannot be negative.")
    return problems


def add_product(name, category, purchase_price, selling_price, quantity, min_stock):
    """Create a new product. Returns (success, message)."""
    name = clean_text(name)
    category = clean_text(category).title()

    problems = check_details(name, category, purchase_price, selling_price, quantity, min_stock)
    if name != "" and name_in_use(name):
        problems.append(f"A product named '{name}' already exists.")
    if len(problems) > 0:
        return False, combine_messages(problems)

    product_id = make_id("P", store.next_number("product"))
    product = {
        "product_id": product_id,
        "name": name,
        "category": category,
        "purchase_price": float(purchase_price),
        "selling_price": float(selling_price),
        "quantity": 0,
        "min_stock": int(min_stock),
    }
    store.products[product_id] = product
    store.categories.add(category)

    if quantity > 0:
        product["quantity"] = int(quantity)
        inventory.record_movement(product, "Opening stock", int(quantity), "Stock when the product was added")
    return True, f"Product {product_id} ({name}) was added."


def update_product(product_id, name, category, purchase_price, selling_price, min_stock):
    """Change a product's details (stock is changed on the Inventory page)."""
    if product_id not in store.products:
        return False, "That product no longer exists."
    product = store.products[product_id]

    name = clean_text(name)
    category = clean_text(category).title()

    problems = check_details(name, category, purchase_price, selling_price, 0, min_stock)
    if name != "" and name_in_use(name, product_id):
        problems.append(f"Another product is already named '{name}'.")
    if len(problems) > 0:
        return False, combine_messages(problems)

    product["name"] = name
    product["category"] = category
    product["purchase_price"] = float(purchase_price)
    product["selling_price"] = float(selling_price)
    product["min_stock"] = int(min_stock)
    store.categories.add(category)
    return True, f"Product {product_id} ({name}) was updated."


def delete_product(product_id):
    """Remove a product. Past sales and stock history are kept."""
    if product_id not in store.products:
        return False, "That product no longer exists."
    product = store.products[product_id]
    name = product["name"]

    # Record the removal so the stock history still adds up.
    removed_units = product["quantity"]
    product["quantity"] = 0
    inventory.record_movement(product, "Product deleted", -removed_units, "Product removed from the catalogue")

    store.products.pop(product_id)
    return True, f"Product {product_id} ({name}) was deleted."


def search_products(query, category="All"):
    """Products whose name or ID contains the text, optionally in one category."""
    query = clean_text(query).lower()
    results = []
    for product in store.products.values():
        if category != "All" and product["category"] != category:
            continue
        in_name = query in product["name"].lower()
        in_id = query in product["product_id"].lower()
        if query == "" or in_name or in_id:
            results.append(product)
    return results


def product_rows(product_list):
    """Rows for the products table."""
    rows = []
    for product in product_list:
        profit_per_unit = product["selling_price"] - product["purchase_price"]
        rows.append(
            {
                "ID": product["product_id"],
                "Name": product["name"],
                "Category": product["category"],
                money_label("Purchase price"): product["purchase_price"],
                money_label("Selling price"): product["selling_price"],
                money_label("Profit per unit"): profit_per_unit,
                "Quantity": product["quantity"],
                "Min. level": product["min_stock"],
                "Status": inventory.status_badge(product),
            }
        )
    return rows
