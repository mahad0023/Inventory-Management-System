"""Business numbers: totals, rankings and chart data.

These functions only READ the data in modules/store.py. They never
change anything, so the pages can call them as often as they like.
"""

from modules import inventory, store
from modules.utils import money_label, ranked_items, round_money


def inventory_summary():
    """Totals about the products and stock."""
    total_units = 0
    cost_value = 0.0
    retail_value = 0.0
    for product in store.products.values():
        total_units = total_units + product["quantity"]
        cost_value = cost_value + product["quantity"] * product["purchase_price"]
        retail_value = retail_value + product["quantity"] * product["selling_price"]
    return {
        "total_products": len(store.products),
        "total_units": total_units,
        "cost_value": round_money(cost_value),
        "retail_value": round_money(retail_value),
        "potential_profit": round_money(retail_value - cost_value),
        "low_count": len(inventory.low_stock_products()),
        "out_count": len(inventory.out_of_stock_products()),
    }


def sales_summary():
    """Totals about all completed sales."""
    revenue = 0.0
    profit = 0.0
    discounts = 0.0
    units = 0
    for sale in store.sales:
        revenue = revenue + sale["total"]
        profit = profit + sale["profit"]
        discounts = discounts + sale["discount_amount"]
        units = units + sale["units"]

    count = len(store.sales)
    average_sale = 0.0
    margin_percent = 0.0
    if count > 0:
        average_sale = revenue / count
    if revenue > 0:
        margin_percent = profit * 100 / revenue
    return {
        "sales_count": count,
        "revenue": round_money(revenue),
        "profit": round_money(profit),
        "discounts": round_money(discounts),
        "units_sold": units,
        "average_sale": round_money(average_sale),
        "margin_percent": round_money(margin_percent),
    }


def units_sold_by_product():
    """{product name: units sold} built by counting every sale line."""
    totals = {}
    for sale in store.sales:
        for line in sale["lines"]:
            totals[line["name"]] = totals.get(line["name"], 0) + line["quantity"]
    return totals


def best_sellers(how_many=5):
    """The top products by units sold: a list of (name, units)."""
    return ranked_items(units_sold_by_product(), how_many)


def best_seller_rows(how_many=5):
    """Rows for the best-sellers table."""
    rows = []
    rank = 1
    for name, units in best_sellers(how_many):
        rows.append({"Rank": rank, "Product": name, "Units sold": units})
        rank = rank + 1
    return rows


def lowest_stock(how_many=5):
    """The products with the least stock: a list of (product_id, quantity)."""
    quantities = {}
    for product_id, product in store.products.items():
        quantities[product_id] = product["quantity"]
    return ranked_items(quantities, how_many, highest_first=False)


def lowest_stock_rows(how_many=5):
    """Rows for the lowest-stock table."""
    rows = []
    for product_id, quantity in lowest_stock(how_many):
        product = store.products[product_id]
        rows.append(
            {
                "ID": product_id,
                "Product": product["name"],
                "Category": product["category"],
                "In stock": quantity,
                "Minimum level": product["min_stock"],
                "Status": inventory.status_badge(product),
            }
        )
    return rows


def category_overview():
    """{category: {...totals...}} for every category that has products."""
    overview = {}
    for product in store.products.values():
        category = product["category"]
        if category not in overview:
            overview[category] = {"products": 0, "units": 0, "cost_value": 0.0, "retail_value": 0.0}
        overview[category]["products"] = overview[category]["products"] + 1
        overview[category]["units"] = overview[category]["units"] + product["quantity"]
        overview[category]["cost_value"] = overview[category]["cost_value"] + product["quantity"] * product["purchase_price"]
        overview[category]["retail_value"] = overview[category]["retail_value"] + product["quantity"] * product["selling_price"]
    return overview


def category_rows():
    """Rows for the category-overview table."""
    rows = []
    for category, info in category_overview().items():
        rows.append(
            {
                "Category": category,
                "Products": info["products"],
                "Units in stock": info["units"],
                money_label("Stock value (cost)"): round_money(info["cost_value"]),
                money_label("Stock value (retail)"): round_money(info["retail_value"]),
            }
        )
    return rows


def units_by_category():
    """{category: units in stock}, ready for a chart."""
    totals = {}
    for category, info in category_overview().items():
        totals[category] = info["units"]
    return totals


def value_by_category():
    """{category: stock value at cost}, ready for a chart."""
    totals = {}
    for category, info in category_overview().items():
        totals[category] = round_money(info["cost_value"])
    return totals


def revenue_by_day():
    """{date: revenue}. The date is the first 10 characters of the sale time."""
    totals = {}
    for sale in store.sales:
        day = sale["time"][:10]
        totals[day] = round_money(totals.get(day, 0) + sale["total"])
    return totals


def revenue_by_category():
    """{category: item sales before discounts}."""
    totals = {}
    for sale in store.sales:
        for line in sale["lines"]:
            totals[line["category"]] = round_money(totals.get(line["category"], 0) + line["line_total"])
    return totals


def latest_sales_chart_data(how_many=10):
    """{'Revenue': {receipt: total}, 'Profit': {receipt: profit}} for the latest sales."""
    revenue = {}
    profit = {}
    for sale in store.sales[-how_many:]:
        revenue[sale["receipt_id"]] = sale["total"]
        profit[sale["receipt_id"]] = sale["profit"]
    return {"Revenue": revenue, "Profit": profit}
