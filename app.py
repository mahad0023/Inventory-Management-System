"""ShopStock - Inventory Management System.

Start the app with:   streamlit run app.py

This file sets up the page, the styling, the sidebar navigation and the
sidebar status box. The five pages live in the `views` folder.
"""

import streamlit as st

from modules import branding, inventory, store, ui
from modules.config import APP_NAME

# Must be the first Streamlit command, and only called here.
logo = branding.logo_path()
page_icon = "📦"
if logo is not None:
    page_icon = logo
st.set_page_config(page_title=APP_NAME, page_icon=page_icon, layout="wide")
ui.apply_style()
if logo is not None:
    st.logo(logo, size="large")

dashboard_page = st.Page("views/1_Dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True)
products_page = st.Page("views/2_Products.py", title="Products", icon=":material/category:")
inventory_page = st.Page("views/3_Inventory.py", title="Inventory", icon=":material/inventory_2:")
sales_page = st.Page("views/4_Sales.py", title="Sales", icon=":material/point_of_sale:")
reports_page = st.Page("views/5_Reports.py", title="Reports", icon=":material/bar_chart:")

navigation = st.navigation([dashboard_page, products_page, inventory_page, sales_page, reports_page])

# ---- sidebar (shown under the navigation links on every page) ----
ui.sidebar_status(
    len(inventory.out_of_stock_products()),
    len(inventory.low_stock_products()),
    len(store.products) > 0,
)
ui.data_tools()

# Run the page the user selected.
navigation.run()
