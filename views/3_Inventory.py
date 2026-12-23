"""Inventory: stock levels, adding and reducing stock, and the movement history."""

import streamlit as st

from modules import inventory, products, reports, store, ui
from modules.config import REDUCE_REASONS
from modules.utils import clean_text, money_whole

ui.page_header("Inventory", "Track stock levels and every stock movement.", "📦")
ui.show_flash()

stock_info = reports.inventory_summary()
out_of_stock = inventory.out_of_stock_products()
low_stock = inventory.low_stock_products()

ui.kpi_grid(
    [
        ("📦", "Units in stock", str(stock_info["total_units"]), f"{stock_info['total_products']} products", "blue"),
        ("💼", "Stock value at cost", money_whole(stock_info["cost_value"]), "What the stock cost you", "gray"),
        ("🟠", "Low stock", str(stock_info["low_count"]), "At or below the minimum", "amber"),
        ("🔴", "Out of stock", str(stock_info["out_count"]), "Nothing left to sell", "red"),
    ]
)

# ---- alerts ----
if len(out_of_stock) + len(low_stock) > 0:
    ui.section("Needs attention", "restock these products")
    ui.attention_list(out_of_stock + low_stock)

tab_levels, tab_add, tab_reduce, tab_history = st.tabs(
    ["📊 Stock levels", "➕ Add stock", "➖ Reduce stock", "🕘 Movement history"]
)

# ------------------------------------------------------------ stock levels
with tab_levels:
    status_filter = st.radio("Show", ["All", "In stock", "Low stock", "Out of stock"], horizontal=True)
    if status_filter == "All":
        shown = products.list_products()
    else:
        shown = inventory.products_with_status(status_filter)
    ui.show_table(inventory.stock_rows(shown), "No products to show here. Add products on the Products page.")

product_ids = list(store.products.keys())

# --------------------------------------------------------------- add stock
with tab_add:
    if len(product_ids) == 0:
        ui.empty_state("➕", "Add a product first", "Stock can only be added to existing products.")
    else:
        version = ui.form_version("add_stock")
        with st.form(f"add_stock_form_{version}", border=False):
            add_id = st.selectbox("Product", product_ids, format_func=inventory.stock_label, key=f"addstock_product_{version}")
            add_quantity = st.number_input("Quantity received", min_value=1, value=1, step=1, key=f"addstock_qty_{version}")
            add_note = st.text_input("Note (optional)", placeholder="e.g. Delivery from supplier", key=f"addstock_note_{version}")
            add_clicked = st.form_submit_button("Add stock", type="primary", icon=":material/add_box:")
        if add_clicked:
            success, message = inventory.add_stock(add_id, add_quantity, clean_text(add_note))
            if success:
                ui.next_form_version("add_stock")
            ui.report_result(success, message)

# ------------------------------------------------------------ reduce stock
with tab_reduce:
    if len(product_ids) == 0:
        ui.empty_state("➖", "Add a product first", "Stock can only be reduced for existing products.")
    else:
        version = ui.form_version("reduce_stock")
        with st.form(f"reduce_stock_form_{version}", border=False):
            reduce_id = st.selectbox("Product", product_ids, format_func=inventory.stock_label, key=f"reduce_product_{version}")
            reduce_quantity = st.number_input("Quantity to remove", min_value=1, value=1, step=1, key=f"reduce_qty_{version}")
            reason = st.selectbox("Reason", REDUCE_REASONS, key=f"reduce_reason_{version}")
            reduce_note = st.text_input("Note (optional)", key=f"reduce_note_{version}")
            reduce_clicked = st.form_submit_button("Reduce stock", type="primary", icon=":material/indeterminate_check_box:")
        st.caption("Stock can never go below zero. Sales reduce stock automatically.")
        if reduce_clicked:
            success, message = inventory.reduce_stock(reduce_id, reduce_quantity, reason, clean_text(reduce_note))
            if success:
                ui.next_form_version("reduce_stock")
            ui.report_result(success, message)


# -------------------------------------------------------- movement history
def history_label(value):
    """Drop-down text for the history filter."""
    if value == "All":
        return "All products"
    return products.product_label(value)


with tab_history:
    filter_product, filter_type = st.columns(2)
    history_product = filter_product.selectbox("Product", ["All"] + product_ids, format_func=history_label)
    history_type = filter_type.selectbox("Movement type", ["All"] + inventory.movement_types())
    ui.show_table(
        inventory.movement_rows(history_product, history_type),
        "No stock movements yet. They appear when you add products, change stock or make sales.",
    )
