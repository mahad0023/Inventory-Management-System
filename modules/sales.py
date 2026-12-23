"""Selling products: the cart, discounts, profit, receipts and history.

The cart is a plain dictionary:  {product_id: quantity}
Functions raise ValueError for anything invalid, and the pages
catch it with try / except and show the message.
"""

from html import escape

from modules import inventory, store
from modules.style import RECEIPT_CSS
from modules.config import (
    APP_NAME,
    CURRENCY,
    DISCOUNT_AMOUNT,
    DISCOUNT_PERCENT,
)
from modules.utils import (
    center_text,
    clean_text,
    format_money,
    make_id,
    money_label,
    now_text,
    number_text,
    pad_left,
    pad_right,
    round_money,
)

RECEIPT_WIDTH = 46


def add_to_cart(cart, product_id, quantity):
    """Put units of a product in the cart (never more than the stock)."""
    inventory.check_whole_number(quantity, "Quantity")
    product = inventory.get_product_or_error(product_id)
    already_in_cart = cart.get(product_id, 0)
    if already_in_cart + quantity > product["quantity"]:
        raise ValueError(
            f"Only {product['quantity']} units of {product['name']} are in stock "
            f"({already_in_cart} already in the cart)."
        )
    cart[product_id] = already_in_cart + quantity


def remove_from_cart(cart, product_id):
    """Take a product out of the cart (does nothing if it is not there)."""
    if product_id in cart:
        cart.pop(product_id)


def calculate_discount(subtotal, discount_type, discount_value):
    """Return the discount in money. Raises ValueError for bad discounts."""
    if discount_type == DISCOUNT_PERCENT:
        if discount_value < 0 or discount_value > 100:
            raise ValueError("A percentage discount must be between 0 and 100.")
        return round_money(subtotal * discount_value / 100)
    if discount_type == DISCOUNT_AMOUNT:
        if discount_value < 0:
            raise ValueError("A discount cannot be negative.")
        if discount_value > subtotal:
            raise ValueError("The discount cannot be bigger than the subtotal.")
        return round_money(discount_value)
    return 0.0


def discount_text(discount_type, discount_value):
    """A short description such as '10% off' for the receipt."""
    if discount_type == DISCOUNT_PERCENT and discount_value > 0:
        if discount_value == int(discount_value):
            return f"{int(discount_value)}% off"
        return f"{number_text(discount_value)}% off"
    if discount_type == DISCOUNT_AMOUNT and discount_value > 0:
        return f"{format_money(discount_value)} off"
    return "None"


def build_bill(cart, discount_type, discount_value):
    """Work out lines, subtotal, discount, total and profit.

    Nothing is changed in the inventory here, so this is safe to call
    again and again for a live preview. Raises ValueError if the cart
    is empty or asks for more stock than exists.
    """
    if len(cart) == 0:
        raise ValueError("The cart is empty.")

    lines = []
    subtotal = 0.0
    total_cost = 0.0
    total_units = 0
    for product_id, quantity in cart.items():
        product = inventory.get_product_or_error(product_id)
        if quantity > product["quantity"]:
            raise ValueError(
                f"Only {product['quantity']} units of {product['name']} are in stock."
            )
        line_total = round_money(product["selling_price"] * quantity)
        line_cost = round_money(product["purchase_price"] * quantity)
        lines.append(
            {
                "product_id": product_id,
                "name": product["name"],
                "category": product["category"],
                "quantity": quantity,
                "unit_price": product["selling_price"],
                "unit_cost": product["purchase_price"],
                "line_total": line_total,
                "line_cost": line_cost,
            }
        )
        subtotal = subtotal + line_total
        total_cost = total_cost + line_cost
        total_units = total_units + quantity

    subtotal = round_money(subtotal)
    discount_amount = calculate_discount(subtotal, discount_type, discount_value)
    total = round_money(subtotal - discount_amount)
    profit = round_money(total - total_cost)
    return {
        "lines": lines,
        "units": total_units,
        "subtotal": subtotal,
        "discount_label": discount_text(discount_type, discount_value),
        "discount_amount": discount_amount,
        "total": total,
        "cost": round_money(total_cost),
        "profit": profit,
    }


def complete_sale(cart, customer, discount_type, discount_value):
    """Finish the sale: check everything, reduce stock, save the sale.

    Returns the finished sale dictionary. Raises ValueError (and changes
    nothing) if anything is wrong.
    """
    sale = build_bill(cart, discount_type, discount_value)  # all checks happen here

    receipt_id = make_id("INV-", store.next_number("sale"), 4)
    for line in sale["lines"]:
        inventory.change_stock(line["product_id"], -line["quantity"], "Sale", "Receipt " + receipt_id)

    customer = clean_text(customer)
    if customer == "":
        customer = "Walk-in customer"
    sale["receipt_id"] = receipt_id
    sale["time"] = now_text()
    sale["customer"] = customer
    store.sales.append(sale)
    return sale


def find_sale(receipt_id):
    """Return the sale with this receipt number, or None."""
    for sale in store.sales:
        if sale["receipt_id"] == receipt_id:
            return sale
    return None


def recent_sales(how_many):
    """The latest sales, newest first."""
    return store.sales[-how_many:][::-1]


def cart_rows(cart):
    """Rows that show the cart as a table."""
    rows = []
    for product_id, quantity in cart.items():
        product = store.products.get(product_id)
        if product is None:
            continue
        rows.append(
            {
                "Product": product["name"],
                "Quantity": quantity,
                money_label("Unit price"): product["selling_price"],
                money_label("Total"): round_money(product["selling_price"] * quantity),
            }
        )
    return rows


def receipt_lines(sale):
    """Rows for the item table of a finished sale."""
    rows = []
    for line in sale["lines"]:
        rows.append(
            {
                "Product": line["name"],
                "Quantity": line["quantity"],
                money_label("Unit price"): line["unit_price"],
                money_label("Total"): line["line_total"],
            }
        )
    return rows


def sales_rows(sale_list):
    """Rows for the sales-history table."""
    rows = []
    for sale in sale_list:
        rows.append(
            {
                "Receipt": sale["receipt_id"],
                "Date & time": sale["time"],
                "Customer": sale["customer"],
                "Units": sale["units"],
                money_label("Subtotal"): sale["subtotal"],
                money_label("Discount"): sale["discount_amount"],
                money_label("Total"): sale["total"],
                money_label("Profit"): sale["profit"],
            }
        )
    return rows


def summary_line(label, amount):
    """One right-aligned money line for the text receipt."""
    return pad_right(label, 30) + pad_left(number_text(amount), 16)


def receipt_text(sale):
    """A printable plain-text receipt (profit is NOT shown to customers)."""
    double_line = "=" * RECEIPT_WIDTH
    single_line = "-" * RECEIPT_WIDTH

    text = double_line + "\n"
    text = text + center_text(APP_NAME.upper(), RECEIPT_WIDTH) + "\n"
    text = text + center_text("SALES RECEIPT", RECEIPT_WIDTH) + "\n"
    text = text + double_line + "\n"
    text = text + "Receipt  : " + sale["receipt_id"] + "\n"
    text = text + "Date     : " + sale["time"] + "\n"
    text = text + "Customer : " + sale["customer"] + "\n"
    text = text + single_line + "\n"
    text = text + pad_right("Item", 20) + pad_left("Qty", 4) + pad_left("Price", 10) + pad_left("Total", 12) + "\n"
    text = text + single_line + "\n"
    for line in sale["lines"]:
        text = text + pad_right(line["name"], 20)
        text = text + pad_left(str(line["quantity"]), 4)
        text = text + pad_left(number_text(line["unit_price"]), 10)
        text = text + pad_left(number_text(line["line_total"]), 12) + "\n"
    text = text + single_line + "\n"
    text = text + summary_line("Subtotal", sale["subtotal"]) + "\n"
    text = text + summary_line("Discount (" + sale["discount_label"] + ")", sale["discount_amount"]) + "\n"
    text = text + summary_line("TOTAL", sale["total"]) + "\n"
    text = text + double_line + "\n"
    text = text + center_text("All amounts are in " + CURRENCY, RECEIPT_WIDTH) + "\n"
    text = text + center_text("Thank you for shopping with us!", RECEIPT_WIDTH) + "\n"
    return text


def receipt_html(sale):
    """The receipt as a small piece of HTML (shown on screen and in the download)."""
    item_rows = ""
    for line in sale["lines"]:
        item_rows = item_rows + "<tr><td>" + escape(line["name"]) + "</td>"
        item_rows = item_rows + '<td class="r">' + str(line["quantity"]) + " x " + number_text(line["unit_price"]) + "</td>"
        item_rows = item_rows + '<td class="r">' + number_text(line["line_total"]) + "</td></tr>"

    html_text = '<div class="ss-receipt">'
    html_text = html_text + '<div class="ss-r-brand">' + escape(APP_NAME.upper()) + "</div>"
    html_text = html_text + '<div class="ss-r-sub">Sales receipt</div>'
    html_text = html_text + '<div class="ss-r-meta">'
    html_text = html_text + "<div><span>Receipt</span><b>" + escape(sale["receipt_id"]) + "</b></div>"
    html_text = html_text + "<div><span>Date</span><b>" + escape(sale["time"]) + "</b></div>"
    html_text = html_text + "<div><span>Customer</span><b>" + escape(sale["customer"]) + "</b></div>"
    html_text = html_text + "</div>"
    html_text = html_text + "<table><tr><th>Item</th><th class=\"r\">Qty x Price</th><th class=\"r\">Total</th></tr>"
    html_text = html_text + item_rows + "</table>"
    html_text = html_text + '<div class="ss-r-totals">'
    html_text = html_text + "<div><span>Subtotal</span><span>" + number_text(sale["subtotal"]) + "</span></div>"
    html_text = html_text + "<div><span>Discount (" + escape(sale["discount_label"]) + ")</span><span>- " + number_text(sale["discount_amount"]) + "</span></div>"
    html_text = html_text + '<div class="ss-r-grand"><span>TOTAL (' + escape(CURRENCY) + ")</span><span>" + number_text(sale["total"]) + "</span></div>"
    html_text = html_text + "</div>"
    html_text = html_text + '<div class="ss-r-thanks">Thank you for shopping with us!</div>'
    html_text = html_text + "</div>"
    return html_text


def receipt_page(sale):
    """A complete, printable web page for the receipt (the .html download)."""
    page = "<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
    page = page + "<title>Receipt " + escape(sale["receipt_id"]) + "</title><style>"
    page = page + "body{background:#F1F5F9;margin:0;padding:24px;font-family:system-ui,sans-serif;}"
    page = page + RECEIPT_CSS
    page = page + "@media print{body{background:#fff;padding:0;} .ss-receipt{box-shadow:none;border:none;}}"
    page = page + "</style></head><body>" + receipt_html(sale) + "</body></html>"
    return page
