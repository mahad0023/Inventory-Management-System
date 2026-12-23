"""Sales: build a bill, apply a discount, print a receipt, browse history."""

import streamlit as st

from modules import inventory, reports, sales, store, ui
from modules.config import CURRENCY, DISCOUNT_AMOUNT, DISCOUNT_NONE, DISCOUNT_PERCENT
from modules.utils import format_money, money_whole

ui.page_header("Sales", "Create bills, apply discounts and keep a record of every sale.", "🛒")
ui.show_flash()

sales_info = reports.sales_summary()
ui.kpi_grid(
    [
        ("💰", "Total revenue", money_whole(sales_info["revenue"]), "After discounts", "green"),
        ("📈", "Estimated profit", money_whole(sales_info["profit"]), "Revenue minus product cost", "violet"),
        ("🧾", "Sales completed", str(sales_info["sales_count"]), f"{sales_info['units_sold']} units sold", "blue"),
    ]
)

cart = ui.get_cart()
tab_new, tab_history = st.tabs(["🛒 New sale", "📜 Sales history"])

# ---------------------------------------------------------------- new sale
with tab_new:
    if "last_receipt" in st.session_state:
        # A sale was just completed: show its receipt.
        st.success("Sale completed. Stock has been updated.", icon="✅")
        finished_sale = sales.find_sale(st.session_state["last_receipt"])
        if finished_sale is not None:
            ui.receipt_view(finished_sale, "new")
        if st.button("Start a new sale", type="primary", icon=":material/add_shopping_cart:"):
            del st.session_state["last_receipt"]
            if "sale_customer" in st.session_state:
                del st.session_state["sale_customer"]
            st.rerun()
    else:
        picker_column, cart_column = st.columns([2, 3], gap="large")

        # ---- step 1: choose products ----
        with picker_column:
            ui.section("1 · Choose a product")
            with st.container(border=True):
                sellable_ids = []
                for product_id, product in store.products.items():
                    if product["quantity"] > 0:
                        sellable_ids.append(product_id)

                if len(sellable_ids) == 0:
                    st.warning("No products are in stock, so nothing can be sold.")
                else:
                    chosen_id = st.selectbox("Product", sellable_ids, format_func=inventory.stock_label, key="sale_product")
                    chosen_product = store.products[chosen_id]
                    st.caption(
                        f"Price: **{format_money(chosen_product['selling_price'])}** per unit  ·  "
                        f"Category: {chosen_product['category']}"
                    )

                    remaining = chosen_product["quantity"] - cart.get(chosen_id, 0)
                    if remaining <= 0:
                        st.info("All available units of this product are already in the cart.")
                    else:
                        quantity = st.number_input(
                            "Quantity", min_value=1, max_value=remaining, value=1, step=1,
                            key=f"sale_qty_{chosen_id}_{remaining}",
                        )
                        if st.button("Add to cart", type="primary", icon=":material/add_shopping_cart:"):
                            try:
                                sales.add_to_cart(cart, chosen_id, quantity)
                            except ValueError as error:
                                st.error(str(error), icon="🚫")
                            else:
                                st.rerun()

        # ---- steps 2 and 3: cart, discount, total ----
        with cart_column:
            ui.section("2 · Cart", f"{len(cart)} item(s)")
            if len(cart) == 0:
                ui.empty_state("🛒", "The cart is empty", "Choose a product on the left and press Add to cart.")
            else:
                ui.show_table(sales.cart_rows(cart))
                for cart_id in list(cart.keys()):
                    cart_product = store.products.get(cart_id)
                    cart_name = cart_id + " (deleted product)"
                    if cart_product is not None:
                        cart_name = cart_product["name"]
                    if st.button(f"Remove {cart_name}", key=f"remove_{cart_id}", icon=":material/close:", type="tertiary"):
                        sales.remove_from_cart(cart, cart_id)
                        st.rerun()

                ui.section("3 · Discount and customer")
                with st.container(border=True):
                    discount_type = st.radio("Discount", [DISCOUNT_NONE, DISCOUNT_PERCENT, DISCOUNT_AMOUNT], horizontal=True)
                    discount_value = 0.0
                    if discount_type == DISCOUNT_PERCENT:
                        discount_value = st.number_input(
                            "Discount (%)", min_value=0.0, max_value=100.0, step=1.0, format="%.2f", key="discount_percent"
                        )
                    elif discount_type == DISCOUNT_AMOUNT:
                        discount_value = st.number_input(
                            f"Discount amount ({CURRENCY})", min_value=0.0, step=10.0, format="%.2f", key="discount_amount"
                        )
                    customer = st.text_input("Customer name (optional)", placeholder="Walk-in customer", key="sale_customer")

                # Live bill preview. Nothing is saved until "Complete sale".
                try:
                    bill = sales.build_bill(cart, discount_type, discount_value)
                except ValueError as error:
                    bill = None
                    st.error(str(error), icon="🚫")

                if bill is not None:
                    ui.bill_summary(bill)
                    if st.button("Complete sale", type="primary", icon=":material/receipt_long:", width="stretch"):
                        try:
                            finished = sales.complete_sale(cart, customer, discount_type, discount_value)
                        except ValueError as error:
                            st.error(str(error), icon="🚫")
                        else:
                            st.session_state["last_receipt"] = finished["receipt_id"]
                            cart.clear()
                            st.rerun()

# ----------------------------------------------------------- sales history
with tab_history:
    ui.show_table(sales.sales_rows(store.sales[::-1]), "No sales yet. Completed sales appear here.")
    if len(store.sales) > 0:
        ui.section("View a receipt")
        receipt_ids = []
        for past_sale in store.sales[::-1]:
            receipt_ids.append(past_sale["receipt_id"])
        chosen_receipt = st.selectbox("Receipt", receipt_ids, label_visibility="collapsed")
        ui.receipt_view(sales.find_sale(chosen_receipt), "history")
