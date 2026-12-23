"""Settings shared by the whole application.

Change a value here and it changes everywhere.
"""

APP_NAME = "ShopStock"
APP_TAGLINE = "Inventory & Sales Manager"

# Your logo: replace this file with your own picture (see modules/branding.py).
LOGO_FILE = "assets/logo.png"

# Currency label shown in tables, cards and receipts.
CURRENCY = "Rs."

# A tuple, because these starting values never change.
DEFAULT_CATEGORIES = ("Groceries", "Electronics", "Stationery", "Clothing", "Household")

# Reasons offered when stock is reduced manually.
REDUCE_REASONS = (
    "Damaged",
    "Expired",
    "Lost or stolen",
    "Returned to supplier",
    "Stock correction",
    "Other",
)

# Discount choices on the Sales page.
DISCOUNT_NONE = "No discount"
DISCOUNT_PERCENT = "Percentage (%)"
DISCOUNT_AMOUNT = "Fixed amount"

# How many rows "recent" lists show.
RECENT_SALES_COUNT = 5

# Chart colours (the same palette on every page).
COLOR_PRIMARY = "#4F46E5"
COLOR_GREEN = "#10B981"
COLOR_AMBER = "#F59E0B"
COLOR_RED = "#EF4444"
COLOR_VIOLET = "#8B5CF6"
COLOR_SKY = "#0EA5E9"

# Colours used in order by the pie/donut chart.
CHART_PALETTE = (COLOR_PRIMARY, COLOR_GREEN, COLOR_AMBER, COLOR_VIOLET, COLOR_SKY, COLOR_RED)
