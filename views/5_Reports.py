"""Reports & Analytics: revenue, profit, rankings, valuation and categories."""

import streamlit as st

from modules import reports, ui
from modules.config import COLOR_AMBER, COLOR_PRIMARY, COLOR_RED, COLOR_VIOLET
from modules.utils import money_whole, number_text

ui.page_header("Reports & Analytics", "Understand how the business is doing.", "📈")
ui.show_flash()

stock_info = reports.inventory_summary()
sales_info = reports.sales_summary()

tab_sales, tab_inventory, tab_categories = st.tabs(["💰 Sales performance", "📦 Inventory valuation", "🏷️ Categories"])

# ------------------------------------------------------- sales performance
with tab_sales:
    ui.kpi_grid(
        [
            ("💰", "Total revenue", money_whole(sales_info["revenue"]), "After discounts", "green"),
            ("📈", "Estimated profit", money_whole(sales_info["profit"]), "Revenue minus product cost", "violet"),
            ("📊", "Profit margin", number_text(sales_info["margin_percent"]) + " %", "Profit as a share of revenue", "blue"),
            ("🧾", "Sales completed", str(sales_info["sales_count"]), f"{sales_info['units_sold']} units sold", "gray"),
        ]
    )
    ui.kpi_grid(
        [
            ("🧮", "Average sale", money_whole(sales_info["average_sale"]), "Revenue per receipt", "gray"),
            ("📦", "Units sold", str(sales_info["units_sold"]), "Across all sales", "blue"),
            ("🏭", "Cost of goods sold", money_whole(sales_info["revenue"] - sales_info["profit"]), "Purchase cost of items sold", "gray"),
            ("🏷️", "Discounts given", money_whole(sales_info["discounts"]), "Total value of all discounts", "amber"),
        ]
    )

    left, right = st.columns(2)
    with left:
        ui.section("Best-selling products", "units sold")
        with st.container(border=True):
            best = {}
            for name, units in reports.best_sellers(5):
                best[name] = units
            ui.bar_chart(best, COLOR_VIOLET, horizontal=True, value_title="Units sold", empty_message="Complete a sale to see this chart.")
        ui.show_table(reports.best_seller_rows(5), "No sales yet.")
    with right:
        ui.section("Revenue by day")
        with st.container(border=True):
            ui.bar_chart(reports.revenue_by_day(), COLOR_PRIMARY, value_title="Revenue", money=True, empty_message="Complete a sale to see this chart.")
        ui.section("Item sales by category", "before discounts")
        with st.container(border=True):
            ui.bar_chart(reports.revenue_by_category(), COLOR_AMBER, value_title="Sales", money=True, empty_message="Complete a sale to see this chart.")

# ------------------------------------------------------ inventory valuation
with tab_inventory:
    ui.kpi_grid(
        [
            ("🏷️", "Stock value (cost)", money_whole(stock_info["cost_value"]), "What the stock cost you", "blue"),
            ("💼", "Stock value (retail)", money_whole(stock_info["retail_value"]), "What the stock sells for", "green"),
            ("📈", "Potential profit", money_whole(stock_info["potential_profit"]), "Retail minus cost value", "violet"),
            ("📦", "Units in stock", str(stock_info["total_units"]), f"{stock_info['total_products']} products", "gray"),
        ]
    )

    left, right = st.columns(2)
    with left:
        ui.section("Lowest-stock products")
        ui.show_table(reports.lowest_stock_rows(5), "No products yet.")
    with right:
        ui.section("Units left", "lowest first")
        with st.container(border=True):
            lowest = {}
            for product_id, quantity in reports.lowest_stock(5):
                lowest[product_id] = quantity
            ui.bar_chart(lowest, COLOR_RED, horizontal=True, value_title="Units", empty_message="Add products to see this chart.")

# --------------------------------------------------------------- categories
with tab_categories:
    ui.section("Category-wise inventory overview")
    ui.show_table(reports.category_rows(), "No products yet.")

    left, right = st.columns(2)
    with left:
        ui.section("Units in stock")
        with st.container(border=True):
            ui.bar_chart(reports.units_by_category(), COLOR_PRIMARY, value_title="Units", empty_message="Add products to see this chart.")
    with right:
        ui.section("Stock value at cost")
        with st.container(border=True):
            ui.donut_chart(reports.value_by_category(), "Value at cost", money=True, empty_message="Add products to see this chart.")
