"""Dashboard: the key numbers of the business at a glance."""

import streamlit as st

from modules import inventory, reports, sales, ui
from modules.config import COLOR_GREEN, COLOR_PRIMARY, COLOR_VIOLET, RECENT_SALES_COUNT
from modules.utils import money_whole, number_text

ui.page_header("Dashboard", "A live overview of your stock and sales.", "📊")
ui.show_flash()

stock_info = reports.inventory_summary()
sales_info = reports.sales_summary()

if stock_info["total_products"] == 0:
    ui.empty_state(
        "📦",
        "Your inventory is empty",
        "Add products on the Products page, or load demo data to explore the app.",
    )
    ui.load_sample_button("dashboard_sample_button")

# ---- key numbers ----
ui.kpi_grid(
    [
        ("💰", "Total sales revenue", money_whole(sales_info["revenue"]), f"{sales_info['sales_count']} sales completed", "green"),
        ("📈", "Estimated profit", money_whole(sales_info["profit"]), number_text(sales_info["margin_percent"]) + "% profit margin", "violet"),
        ("🏷️", "Inventory value", money_whole(stock_info["cost_value"]), "Stock valued at purchase price", "blue"),
        ("📦", "Units in stock", str(stock_info["total_units"]), f"Across {stock_info['total_products']} products", "gray"),
    ]
)
ui.kpi_grid(
    [
        ("🗂️", "Total products", str(stock_info["total_products"]), "In the catalogue", "blue"),
        ("🧾", "Average sale", money_whole(sales_info["average_sale"]), "Revenue per receipt", "gray"),
        ("🟠", "Low stock", str(stock_info["low_count"]), "At or below the minimum level", "amber"),
        ("🔴", "Out of stock", str(stock_info["out_count"]), "Restock these first", "red"),
    ]
)

# ---- charts ----
left, right = st.columns([3, 2])
with left:
    ui.section("Revenue and profit", "latest sales")
    with st.container(border=True):
        ui.grouped_bar_chart(
            reports.latest_sales_chart_data(8),
            [COLOR_PRIMARY, COLOR_GREEN],
            empty_message="Complete a sale to see this chart.",
        )
with right:
    ui.section("Stock value by category")
    with st.container(border=True):
        ui.donut_chart(reports.value_by_category(), "Value at cost", money=True, empty_message="Add products to see this chart.")

left, right = st.columns(2)
with left:
    ui.section("Best-selling products", "units sold")
    with st.container(border=True):
        best = {}
        for name, units in reports.best_sellers(5):
            best[name] = units
        ui.bar_chart(best, COLOR_VIOLET, horizontal=True, value_title="Units sold", empty_message="Complete a sale to see this chart.")
with right:
    ui.section("Needs attention", "low and out-of-stock")
    ui.attention_list(inventory.out_of_stock_products() + inventory.low_stock_products())

ui.section("Recent sales")
ui.show_table(sales.sales_rows(sales.recent_sales(RECENT_SALES_COUNT)), "Completed sales will appear here.")
