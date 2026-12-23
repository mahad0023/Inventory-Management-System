"""Products: browse, search, add, edit and delete products."""

import streamlit as st

from modules import products, reports, store, ui
from modules.config import CURRENCY
from modules.utils import clean_text, money_whole

ui.page_header("Products", "Manage your product catalogue.", "🗂️")
ui.show_flash()

stock_info = reports.inventory_summary()
used_categories = reports.category_overview()
ui.kpi_grid(
    [
        ("🗂️", "Products", str(stock_info["total_products"]), "In the catalogue", "blue"),
        ("🏷️", "Categories in use", str(len(used_categories)), f"{len(store.categories)} categories exist", "violet"),
        ("💼", "Stock value at retail", money_whole(stock_info["retail_value"]), "If all stock sold at full price", "green"),
    ]
)

tab_list, tab_add, tab_edit = st.tabs(["📋 All products", "➕ Add product", "✏️ Edit or delete"])

# ------------------------------------------------------------ all products
with tab_list:
    search_column, category_column = st.columns([2, 1])
    query = search_column.text_input("Search by name or ID", placeholder="e.g. rice or P003", icon=":material/search:")
    category_filter = category_column.selectbox("Category", ["All"] + products.all_categories())

    found = products.search_products(query, category_filter)
    st.caption(f"Showing {len(found)} of {len(store.products)} products")
    ui.show_table(products.product_rows(found), "No products match your search. Add one on the next tab.")

# ------------------------------------------------------------- add product
with tab_add:
    version = ui.form_version("add_product")
    with st.form(f"add_product_form_{version}", border=False):
        name = st.text_input("Product name *", placeholder="e.g. Basmati Rice 5kg", key=f"add_name_{version}")

        category_column, new_category_column = st.columns(2)
        category = category_column.selectbox("Category", products.all_categories(), key=f"add_category_{version}")
        new_category = new_category_column.text_input(
            "...or create a new category",
            help="If you type a name here, it is used instead of the category on the left.",
            key=f"add_new_category_{version}",
        )

        purchase_column, selling_column = st.columns(2)
        purchase_price = purchase_column.number_input(
            f"Purchase price ({CURRENCY})", min_value=0.0, step=1.0, format="%.2f", key=f"add_purchase_{version}"
        )
        selling_price = selling_column.number_input(
            f"Selling price ({CURRENCY})", min_value=0.0, step=1.0, format="%.2f", key=f"add_selling_{version}"
        )

        quantity_column, minimum_column = st.columns(2)
        quantity = quantity_column.number_input(
            "Opening quantity", min_value=0, value=0, step=1, key=f"add_quantity_{version}"
        )
        min_stock = minimum_column.number_input(
            "Minimum stock level", min_value=0, value=5, step=1,
            help="You get a low-stock alert when the quantity falls to this level.",
            key=f"add_min_{version}",
        )

        add_clicked = st.form_submit_button("Add product", type="primary", icon=":material/add:")

    if add_clicked:
        chosen_category = category
        if clean_text(new_category) != "":
            chosen_category = new_category
        success, message = products.add_product(name, chosen_category, purchase_price, selling_price, quantity, min_stock)
        if success:
            ui.next_form_version("add_product")
        ui.report_result(success, message)

# ---------------------------------------------------------- edit or delete
with tab_edit:
    if len(store.products) == 0:
        ui.empty_state("🗂️", "There are no products yet", "Add your first product on the Add product tab.")
    else:
        product_ids = list(store.products.keys())
        chosen_id = st.selectbox("Choose a product", product_ids, format_func=products.product_label, key="edit_choice")
        product = store.products[chosen_id]

        with st.form("edit_product_form", border=False):
            edit_name = st.text_input("Product name", value=product["name"], key=f"edit_name_{chosen_id}")

            category_names = products.all_categories()
            category_index = category_names.index(product["category"])
            category_column, new_category_column = st.columns(2)
            edit_category = category_column.selectbox(
                "Category", category_names, index=category_index, key=f"edit_category_{chosen_id}"
            )
            edit_new_category = new_category_column.text_input(
                "...or create a new category", key=f"edit_new_category_{chosen_id}"
            )

            purchase_column, selling_column = st.columns(2)
            edit_purchase = purchase_column.number_input(
                f"Purchase price ({CURRENCY})", min_value=0.0, step=1.0, format="%.2f",
                value=float(product["purchase_price"]), key=f"edit_purchase_{chosen_id}",
            )
            edit_selling = selling_column.number_input(
                f"Selling price ({CURRENCY})", min_value=0.0, step=1.0, format="%.2f",
                value=float(product["selling_price"]), key=f"edit_selling_{chosen_id}",
            )
            edit_min = st.number_input(
                "Minimum stock level", min_value=0, step=1, value=int(product["min_stock"]),
                key=f"edit_min_{chosen_id}",
            )
            st.caption(
                f"Current stock: {product['quantity']} units. Change the quantity on the Inventory page "
                "so that every change is recorded."
            )
            save_clicked = st.form_submit_button("Save changes", type="primary", icon=":material/save:")

        if save_clicked:
            chosen_category = edit_category
            if clean_text(edit_new_category) != "":
                chosen_category = edit_new_category
            success, message = products.update_product(
                chosen_id, edit_name, chosen_category, edit_purchase, edit_selling, edit_min
            )
            ui.report_result(success, message)

        ui.section("Delete this product")
        with st.container(border=True):
            st.caption("The product is removed from the catalogue. Past sales and stock history are kept.")
            confirmed = st.checkbox(f"Yes, delete {product['name']}", key=f"confirm_delete_{chosen_id}")
            if st.button("Delete product", disabled=not confirmed, key=f"delete_{chosen_id}", icon=":material/delete:"):
                success, message = products.delete_product(chosen_id)
                ui.report_result(success, message)
