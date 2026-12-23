"""Streamlit helpers shared by every page.

Keeping them here means all pages look and behave the same way, and
no page needs to repeat this code.

Text that comes from users (product names, customer names, ...) always
goes through safe() before it is placed inside HTML.
"""

from html import escape

import altair as alt
import streamlit as st

from modules import branding, inventory, sales, sample_data, store, style
from modules.config import APP_NAME, APP_TAGLINE, CHART_PALETTE, CURRENCY
from modules.utils import format_money, now_text


def safe(text):
    """Make any text safe to place inside HTML."""
    return escape(str(text))


def apply_style():
    """Add the app's CSS (called once from app.py)."""
    st.html("<style>" + style.build_css(APP_NAME, branding.logo_path() is None) + "</style>")


# ---------------------------------------------------------------- headers
def page_header(title, subtitle, icon=""):
    """The coloured banner at the top of every page."""
    today = now_text()[:10]
    banner = '<div class="ss-hero"><div>'
    banner = banner + '<div class="ss-hero-title">' + safe(icon + " " + title) + "</div>"
    banner = banner + '<div class="ss-hero-sub">' + safe(subtitle) + "</div></div>"
    banner = banner + '<div class="ss-hero-chip">📅 ' + safe(today) + "</div></div>"
    st.html(banner)


def section(title, subtitle=""):
    """A small heading above a group of content."""
    text = '<div class="ss-section"><span class="ss-section-title">' + safe(title) + "</span>"
    if subtitle != "":
        text = text + '<span class="ss-section-sub">' + safe(subtitle) + "</span>"
    st.html(text + "</div>")


# --------------------------------------------------------------- messages
def flash(success, message):
    """Remember a message, then reload the page so it shows on fresh data."""
    st.session_state["flash"] = (success, message)
    st.rerun()


def show_flash():
    """Show (and then forget) the message saved by flash()."""
    if "flash" in st.session_state:
        success, message = st.session_state["flash"]
        del st.session_state["flash"]
        if success:
            st.success(message, icon="✅")
        else:
            st.error(message, icon="🚫")


def report_result(success, message):
    """Success: flash a green message and reload. Failure: show a red message now."""
    if success:
        flash(True, message)
    else:
        st.error(message, icon="🚫")


# ---------------------------------------------------------- form helpers
def form_version(name):
    """A number that changes after every successful submit.

    Forms use it inside their widget keys, so a successful submit
    produces a fresh, empty form while a failed one keeps its values.
    """
    key = "form_version_" + name
    if key not in st.session_state:
        st.session_state[key] = 0
    return st.session_state[key]


def next_form_version(name):
    key = "form_version_" + name
    st.session_state[key] = form_version(name) + 1


def get_cart():
    """The shopping cart of the current browser session: {product_id: quantity}."""
    if "cart" not in st.session_state:
        st.session_state["cart"] = {}
    return st.session_state["cart"]


# ------------------------------------------------------------ small parts
def pill(text, tone):
    """A small coloured label. Tones: green, amber, red, blue, gray."""
    return '<span class="ss-pill ' + tone + '">' + safe(text) + "</span>"


def kpi_grid(cards):
    """A responsive row of KPI cards.

    `cards` is a list of (icon, label, value, hint, tone) tuples.
    Tones: blue, green, amber, red, violet, gray.
    """
    body = ""
    for icon, label, value, hint, tone in cards:
        body = body + '<div class="ss-kpi"><div class="ss-kpi-top">'
        body = body + '<div class="ss-kpi-label">' + safe(label) + "</div>"
        body = body + '<div class="ss-kpi-icon ' + tone + '">' + icon + "</div></div>"
        body = body + '<div class="ss-kpi-value">' + safe(value) + "</div>"
        body = body + '<div class="ss-kpi-hint">' + safe(hint) + "</div></div>"
    st.html('<div class="ss-grid">' + body + "</div>")


def empty_state(icon, title, text=""):
    """A friendly box shown when there is nothing to display yet."""
    box = '<div class="ss-empty"><div class="ss-empty-icon">' + icon + "</div>"
    box = box + '<div class="ss-empty-title">' + safe(title) + "</div>"
    if text != "":
        box = box + '<div class="ss-empty-text">' + safe(text) + "</div>"
    st.html(box + "</div>")


def attention_list(product_list):
    """A card listing low-stock and out-of-stock products with a level bar."""
    if len(product_list) == 0:
        empty_state("✅", "All stock levels look healthy", "No product is low or out of stock.")
        return

    rows = ""
    for product in product_list:
        status = inventory.get_status(product)
        tone = inventory.STATUS_TONES[status]
        percent = inventory.stock_level_percent(product)
        rows = rows + '<div class="ss-row"><div class="ss-row-main">'
        rows = rows + '<div class="ss-row-title">' + safe(product["name"]) + "</div>"
        rows = rows + '<div class="ss-row-sub">' + safe(product["product_id"]) + " · " + safe(product["category"]) + "</div></div>"
        rows = rows + '<div class="ss-row-meter"><div class="ss-bar"><span class="' + tone + '" style="width:' + str(percent) + '%"></span></div>'
        rows = rows + '<div class="ss-row-sub">' + str(product["quantity"]) + " in stock · min " + str(product["min_stock"]) + "</div></div>"
        rows = rows + pill(status, tone) + "</div>"
    st.html('<div class="ss-card">' + rows + "</div>")


def bill_summary(bill):
    """The totals box on the Sales page."""
    box = '<div class="ss-bill">'
    box = box + '<div class="ss-bill-row"><span>Subtotal</span><span>' + safe(format_money(bill["subtotal"])) + "</span></div>"
    box = box + '<div class="ss-bill-row"><span>Discount (' + safe(bill["discount_label"]) + ")</span><span>- " + safe(format_money(bill["discount_amount"])) + "</span></div>"
    box = box + '<div class="ss-bill-total"><span>Total to pay</span><span>' + safe(format_money(bill["total"])) + "</span></div>"
    box = box + '<div class="ss-bill-note">Estimated profit on this sale: <b>' + safe(format_money(bill["profit"])) + "</b> (not shown on the receipt)</div>"
    st.html(box + "</div>")


# ---------------------------------------------------------------- tables
def show_table(rows, empty_message="Nothing to show yet."):
    """Show a list of dictionaries as a table.

    Columns whose title ends with '(Rs.)' are shown with 2 decimals, and
    the stock-level column is shown as a progress bar.
    """
    if len(rows) == 0:
        empty_state("🗂️", "Nothing to show yet", empty_message)
        return

    suffix = "(" + CURRENCY + ")"
    column_config = {}
    for label in rows[0]:
        if label[-len(suffix):] == suffix:
            column_config[label] = st.column_config.NumberColumn(format="%.2f")
        if label == inventory.LEVEL_COLUMN:
            column_config[label] = st.column_config.ProgressColumn(label, min_value=0, max_value=100, format="%d%%")

    # Make the table exactly tall enough for its rows (up to a limit).
    height = 36 * (len(rows) + 1) + 3
    if height > 520:
        height = 520
    st.dataframe(rows, hide_index=True, column_config=column_config, height=height)


# ---------------------------------------------------------------- charts
def finish_chart(chart, height):
    """Apply the shared look to an Altair chart and draw it."""
    chart = chart.properties(height=height)
    chart = chart.configure_view(stroke=None)
    chart = chart.configure_axis(
        labelColor="#64748B", gridColor="#E2E8F0", domain=False, tickColor="#E2E8F0", labelFontSize=12
    )
    chart = chart.configure_legend(labelColor="#475569", labelFontSize=12)
    st.altair_chart(chart, width="stretch")


def chart_rows(data):
    """{'Rice': 5} -> ([{'label': 'Rice', 'value': 5}], ['Rice']) (rows and the label order)."""
    rows = []
    order = []
    for label, value in data.items():
        rows.append({"label": str(label), "value": value})
        order.append(str(label))
    return rows, order


def bar_chart(data, color, horizontal=False, value_title="Value", money=False, empty_message="No data to chart yet."):
    """A bar chart of {label: value} with rounded bars and hover tooltips."""
    rows, order = chart_rows(data)
    if len(rows) == 0:
        empty_state("📊", "No data yet", empty_message)
        return

    number_format = ",.0f"
    if money:
        number_format = ",.2f"
    tooltip = [
        alt.Tooltip("label:N", title="Item"),
        alt.Tooltip("value:Q", title=value_title, format=number_format),
    ]
    base = alt.Chart(alt.Data(values=rows))
    if horizontal:
        chart = base.mark_bar(color=color, cornerRadiusEnd=6, size=22).encode(
            y=alt.Y("label:N", sort=order, title=None, axis=alt.Axis(labelLimit=260, ticks=False)),
            x=alt.X("value:Q", title=None, axis=alt.Axis(format=",.0f")),
            tooltip=tooltip,
        )
        finish_chart(chart, 44 * len(rows) + 20)
    else:
        label_angle = 0
        if len(rows) > 6:
            label_angle = -35
        chart = base.mark_bar(color=color, cornerRadiusEnd=6, size=38).encode(
            x=alt.X("label:N", sort=order, title=None, axis=alt.Axis(labelAngle=label_angle, labelLimit=140, ticks=False)),
            y=alt.Y("value:Q", title=None, axis=alt.Axis(format=",.0f")),
            tooltip=tooltip,
        )
        finish_chart(chart, 290)


def grouped_bar_chart(series, colors, money=True, empty_message="No data to chart yet."):
    """Bars side by side. `series` looks like {'Revenue': {'INV-1': 500}, 'Profit': {'INV-1': 90}}."""
    rows = []
    order = []
    names = []
    for name, values in series.items():
        names.append(name)
        for label, value in values.items():
            rows.append({"label": str(label), "series": name, "value": value})
            if str(label) not in order:
                order.append(str(label))
    if len(rows) == 0:
        empty_state("📊", "No data yet", empty_message)
        return

    number_format = ",.0f"
    if money:
        number_format = ",.2f"
    chart = alt.Chart(alt.Data(values=rows)).mark_bar(cornerRadiusEnd=5).encode(
        x=alt.X("label:N", sort=order, title=None, axis=alt.Axis(labelAngle=0, ticks=False)),
        xOffset=alt.XOffset("series:N"),
        y=alt.Y("value:Q", title=None, axis=alt.Axis(format=",.0f")),
        color=alt.Color(
            "series:N",
            scale=alt.Scale(domain=names, range=list(colors)),
            legend=alt.Legend(orient="top", title=None),
        ),
        tooltip=[
            alt.Tooltip("label:N", title="Receipt"),
            alt.Tooltip("series:N", title="Measure"),
            alt.Tooltip("value:Q", title=CURRENCY, format=number_format),
        ],
    )
    finish_chart(chart, 290)


def donut_chart(data, value_title="Value", money=False, empty_message="No data to chart yet."):
    """A donut chart of {label: value}."""
    rows, order = chart_rows(data)
    total = 0
    for row in rows:
        total = total + row["value"]
    if len(rows) == 0 or total == 0:
        empty_state("🍩", "No data yet", empty_message)
        return

    number_format = ",.0f"
    if money:
        number_format = ",.2f"
    chart = alt.Chart(alt.Data(values=rows)).mark_arc(innerRadius=62, outerRadius=105, cornerRadius=4, padAngle=0.02).encode(
        theta=alt.Theta("value:Q"),
        color=alt.Color(
            "label:N",
            sort=order,
            scale=alt.Scale(domain=order, range=list(CHART_PALETTE)),
            legend=alt.Legend(orient="bottom", title=None, columns=3),
        ),
        tooltip=[
            alt.Tooltip("label:N", title="Category"),
            alt.Tooltip("value:Q", title=value_title, format=number_format),
        ],
    )
    finish_chart(chart, 290)


# --------------------------------------------------------------- receipt
def receipt_view(sale, key_prefix):
    """The paper-style receipt with two download buttons.

    `key_prefix` keeps the buttons unique when the same receipt
    is shown in two places on one page.
    """
    st.html(sales.receipt_html(sale))
    text_column, page_column, _spacer = st.columns([1, 1.15, 1.6])
    text_column.download_button(
        "Download as text (.txt)",
        data=sales.receipt_text(sale),
        file_name=sale["receipt_id"] + ".txt",
        mime="text/plain",
        icon=":material/description:",
        key=key_prefix + "_download_txt_" + sale["receipt_id"],
    )
    page_column.download_button(
        "Download printable page (.html)",
        data=sales.receipt_page(sale),
        file_name=sale["receipt_id"] + ".html",
        mime="text/html",
        icon=":material/print:",
        key=key_prefix + "_download_html_" + sale["receipt_id"],
    )
    st.caption("Open the .html file in your browser and press Ctrl+P to print it or save it as a PDF.")


# --------------------------------------------------------------- sidebar
def sidebar_status(out_count, low_count, has_products):
    """Compact stock-status chips for the sidebar."""
    text = '<div class="ss-side-tag">' + safe(APP_TAGLINE) + "</div>"
    text = text + '<div class="ss-side-title">Stock status</div>'
    if not has_products:
        text = text + '<div class="ss-side-pill amber">📭 No products yet</div>'
    if out_count > 0:
        text = text + '<div class="ss-side-pill red">🔴 ' + str(out_count) + " out of stock</div>"
    if low_count > 0:
        text = text + '<div class="ss-side-pill amber">🟠 ' + str(low_count) + " running low</div>"
    if has_products and out_count == 0 and low_count == 0:
        text = text + '<div class="ss-side-pill green">🟢 All stock healthy</div>'
    st.sidebar.html(text)


# ------------------------------------------------------------ data tools
def load_sample_button(key):
    """A button that fills the empty app with demo data."""
    if st.button("Load demo data", key=key, icon=":material/science:", type="primary"):
        success, message = sample_data.load_sample_data()
        flash(success, message)


def add_random_button(key):
    """A button that adds more random products and sales to a shop that already has data."""
    if st.button("Add random demo data", key=key, icon=":material/casino:"):
        success, message = sample_data.add_random_data(6, 4)
        flash(success, message)


def reset_everything():
    """Delete all data (runs as a button callback)."""
    store.reset_all()
    st.session_state["cart"] = {}
    if "last_receipt" in st.session_state:
        del st.session_state["last_receipt"]
    st.session_state["confirm_reset"] = False
    st.session_state["flash"] = (True, "All data was deleted.")


def data_tools():
    """Sidebar box with the demo-data and reset buttons."""
    with st.sidebar.expander("Data tools"):
        st.caption("Data is kept in memory only. It is erased when the app restarts.")
        if len(store.products) == 0 and len(store.sales) == 0:
            load_sample_button("sidebar_sample_button")
        else:
            add_random_button("sidebar_random_button")
            st.caption("Adds 6 new random products and 4 random sales.")
        confirmed = st.checkbox("I want to delete all data", key="confirm_reset")
        st.button(
            "Reset all data",
            key="reset_button",
            disabled=not confirmed,
            on_click=reset_everything,
            icon=":material/delete:",
        )
