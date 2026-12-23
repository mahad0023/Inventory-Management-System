"""Random demo data so you can explore the app straight away.

Every time you load it, you get a different shop: different products,
prices, stock levels, customers and sales. Everything is created with the
same functions the pages use (add_product and complete_sale), so the
demo data follows every rule.

The first time (while the app has no sales yet) the sales are spread over
the last two weeks, so the "Revenue by day" chart has something to show.
"""

import random
from datetime import datetime, timedelta

from modules import products, sales, store
from modules.config import DISCOUNT_AMOUNT, DISCOUNT_NONE, DISCOUNT_PERCENT

DAYS_BACK = 14

# (name, category, typical purchase price)
PRODUCT_POOL = [
    ("Basmati Rice 5kg", "Groceries", 1450),
    ("Cooking Oil 1L", "Groceries", 520),
    ("Sugar 1kg", "Groceries", 135),
    ("Green Tea (100 bags)", "Groceries", 280),
    ("Wheat Flour 10kg", "Groceries", 980),
    ("Black Tea 450g", "Groceries", 540),
    ("Lentils 1kg", "Groceries", 260),
    ("Milk Powder 900g", "Groceries", 1250),
    ("Salt 800g", "Groceries", 45),
    ("Spaghetti 500g", "Groceries", 120),
    ("Honey 500g", "Groceries", 780),
    ("Instant Noodles (pack of 5)", "Groceries", 175),
    ("Wireless Mouse", "Electronics", 900),
    ("USB Cable", "Electronics", 150),
    ("Power Bank 10000mAh", "Electronics", 2200),
    ("Earphones", "Electronics", 650),
    ("Phone Charger 20W", "Electronics", 780),
    ("LED Desk Lamp", "Electronics", 1100),
    ("HDMI Cable 2m", "Electronics", 320),
    ("Memory Card 64GB", "Electronics", 950),
    ("A4 Notebook", "Stationery", 90),
    ("Gel Pens (pack of 10)", "Stationery", 110),
    ("Stapler", "Stationery", 240),
    ("Highlighter Set", "Stationery", 190),
    ("Marker Pack", "Stationery", 260),
    ("Sticky Notes", "Stationery", 75),
    ("Geometry Box", "Stationery", 180),
    ("Printer Paper (500 sheets)", "Stationery", 1150),
    ("Cotton T-Shirt", "Clothing", 650),
    ("Denim Jeans", "Clothing", 1900),
    ("Hoodie", "Clothing", 1700),
    ("Socks (3-pack)", "Clothing", 260),
    ("Baseball Cap", "Clothing", 450),
    ("Winter Scarf", "Clothing", 520),
    ("Dish Soap 500ml", "Household", 160),
    ("LED Bulb 12W", "Household", 190),
    ("Laundry Detergent 1kg", "Household", 480),
    ("Trash Bags (30 pcs)", "Household", 210),
    ("Sponge Pack", "Household", 95),
    ("Hand Soap 250ml", "Household", 140),
    ("Kitchen Towels (2 pack)", "Household", 230),
    ("Storage Box 20L", "Household", 690),
]

CUSTOMERS = [
    "Ayesha Khan", "Bilal Traders", "Sara Ahmed", "Omar Retail", "Daniel Brooks",
    "Priya Nair", "Hamza Stores", "Lina Haddad", "Marcus Reed", "Aisha Siddiqui",
]


def shuffled(items):
    """A shuffled copy of a list (each item is swapped with a random earlier one)."""
    mixed = list(items)
    for position in range(len(mixed) - 1, 0, -1):
        other = random.randint(0, position)
        mixed[position], mixed[other] = mixed[other], mixed[position]
    return mixed


def random_prices(typical_cost):
    """A purchase price near the typical one and a selling price with a 15-45% margin."""
    cost = typical_cost * random.randint(90, 110) // 100
    margin = random.randint(15, 45)
    selling = cost * (100 + margin) // 100 // 5 * 5
    if selling <= cost:
        selling = cost + 5
    return float(cost), float(selling)


def random_stock(min_stock):
    """Mostly healthy stock, but some products are low or even out of stock."""
    roll = random.randint(1, 100)
    if roll <= 10:
        return 0
    if roll <= 30:
        return random.randint(1, min_stock)
    return random.randint(min_stock + 1, min_stock + 90)


def random_time_text():
    """A random moment in the last two weeks (never in the future), as text."""
    now = datetime.now()
    moment = now - timedelta(days=random.randint(0, DAYS_BACK))
    moment = moment.replace(hour=random.randint(9, 20), minute=random.randint(0, 59), second=0, microsecond=0)
    if moment > now:
        moment = moment - timedelta(days=1)
    return moment.strftime("%Y-%m-%d %H:%M")


def random_sale_plan(backdate):
    """(time, customer, discount type, discount value) for one random sale."""
    when = ""
    if backdate:
        when = random_time_text()
    customer = ""
    if random.randint(1, 100) <= 50:
        customer = random.choice(CUSTOMERS)
    roll = random.randint(1, 100)
    if roll <= 60:
        return (when, customer, DISCOUNT_NONE, 0)
    if roll <= 85:
        return (when, customer, DISCOUNT_PERCENT, random.choice([5, 10, 15]))
    return (when, customer, DISCOUNT_AMOUNT, random.choice([50, 100, 200]))


def make_random_sale(plan):
    """Sell a few random in-stock products. Returns True if a sale was made."""
    when, customer, discount_type, discount_value = plan
    in_stock = []
    for product_id, product in store.products.items():
        if product["quantity"] > 0:
            in_stock.append(product_id)
    if len(in_stock) == 0:
        return False

    cart = {}
    how_many = random.randint(1, min(4, len(in_stock)))
    for product_id in shuffled(in_stock)[:how_many]:
        cart[product_id] = random.randint(1, min(store.products[product_id]["quantity"], 6))

    try:
        sale = sales.complete_sale(cart, customer, discount_type, discount_value)
    except ValueError:
        # A fixed discount can be bigger than a small bill: sell without a discount.
        sale = sales.complete_sale(cart, customer, DISCOUNT_NONE, 0)

    if when != "":
        sale["time"] = when
        for movement in store.stock_history[-len(sale["lines"]):]:
            movement["time"] = when
    return True


def add_random_data(product_count=12, sale_count=8, seed=None):
    """Add random products and sales. Returns (success, message).

    Works at any time. Products that already exist are not added twice.
    `seed` makes the result repeatable (used by the tests).
    """
    if seed is not None:
        random.seed(seed)

    available = []
    for name, category, typical_cost in PRODUCT_POOL:
        if products.find_by_name(name) is None:
            available.append((name, category, typical_cost))
    if len(available) == 0:
        return False, "All the demo products are already in your shop."

    # Dates are only spread over the past when there are no sales yet,
    # so the sales history stays in time order.
    backdate = len(store.sales) == 0
    first_new_movement = len(store.stock_history)

    added = 0
    for name, category, typical_cost in shuffled(available)[:product_count]:
        cost, selling = random_prices(typical_cost)
        min_stock = random.randint(5, 20)
        success, message = products.add_product(name, category, cost, selling, random_stock(min_stock), min_stock)
        if success:
            added = added + 1

    if backdate:
        opening_time = (datetime.now() - timedelta(days=DAYS_BACK + 1)).replace(hour=8, minute=0).strftime("%Y-%m-%d %H:%M")
        for movement in store.stock_history[first_new_movement:]:
            movement["time"] = opening_time

    plans = []
    for number in range(sale_count):
        plans.append(random_sale_plan(backdate))
    made = 0
    for plan in sorted(plans):   # oldest first, so stock and history stay in order
        if make_random_sale(plan):
            made = made + 1

    message = f"Added {added} random products and {made} random sales."
    if backdate and made > 0:
        message = message + f" The sales are spread over the last {DAYS_BACK} days."
    return True, message


def load_sample_data():
    """Fill an empty app with random demo data. Returns (success, message)."""
    if len(store.products) > 0 or len(store.sales) > 0:
        return False, "Demo data can only be loaded while the app is empty."
    return add_random_data(14, 10)
