"""The in-memory "database" of the application.

Everything lives in ordinary Python dictionaries, lists and sets.
Python imports a module only once, so every page shares these objects
while the app is running. When the app restarts, they start empty again.

IMPORTANT: other modules must change these objects in place
(append, pop, clear, ...) and never reassign them with `=`.
"""

from modules.config import DEFAULT_CATEGORIES

# product_id -> product dictionary
products = {}

# one dictionary per stock movement (oldest first)
stock_history = []

# one dictionary per completed sale (oldest first)
sales = []

# the set of category names (a set: no duplicates)
categories = set(DEFAULT_CATEGORIES)

# running numbers used to create IDs such as P001, M0001 and INV-0001
counters = {"product": 0, "movement": 0, "sale": 0}


def next_number(counter_name):
    """Increase the named counter by one and return the new value."""
    counters[counter_name] = counters[counter_name] + 1
    return counters[counter_name]


def reset_all():
    """Delete all data and go back to the starting state."""
    products.clear()
    stock_history.clear()
    sales.clear()
    categories.clear()
    categories.update(DEFAULT_CATEGORIES)
    for name in counters:
        counters[name] = 0
