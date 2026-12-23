# 📦 ShopStock - Inventory Management System

A web-based inventory and sales manager for a small shop, built with
**Python** and **Streamlit**. It uses only the Python concepts from the
course notes: functions, dictionaries, lists, tuples, sets, loops,
conditions, error handling and modules.

> **Important - data is stored in memory only.**
> Products, stock, sales and history are kept in normal Python
> dictionaries and lists. **They are erased when you stop and restart the
> app.** (Saving to a file or database is intentionally not part of this
> first version.)

## Features

| Page | What you can do |
|---|---|
| **Dashboard** | Total products, inventory value, revenue, profit, units in stock, low/out-of-stock alerts, charts, recent sales |
| **Products** | Add, view, search (name or ID), edit and delete products; categories |
| **Inventory** | Stock levels, add stock, reduce stock (never below zero), low/out-of-stock alerts, full movement history |
| **Sales** | Build a bill, quantities, discount (% or fixed), live total and profit, stock check, printable receipt, sales history |
| **Reports** | Revenue, profit, margin, best sellers, lowest stock, inventory valuation, category overview, charts |

### Design

* Dark navy sidebar with the brand and live stock-status chips
* Gradient page headers, KPI cards that never cut off numbers, colour-coded status pills
* Stock-level progress bars, rounded interactive charts (hover for values) and a donut chart
* A paper-style **receipt**, downloadable as `.txt` or as a printable `.html` page
  (open it in a browser and press Ctrl+P to print or save as PDF)
* Responsive: KPI cards reflow on tablets and phones

The colours and fonts live in `.streamlit/config.toml`; the finishing touches
(cards, pills, receipt) are CSS in one file, `modules/style.py`.

The sidebar also has a **Data tools** box (see "Random demo data" below) and
*Reset all data*.

## Requirements

* **Python 3.11 or newer** (tested with 3.12)
* **Streamlit** (see `requirements.txt`). Streamlit automatically installs
  its own helpers (pandas, numpy, altair, ...). You do not list them. The
  charts use Altair, which comes with Streamlit.

## Setup (VS Code)

1. Open the `Inventory_Management_System` folder in VS Code
   (**File > Open Folder...**).
2. Open the terminal: **Terminal > New Terminal**.
3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

   (On macOS/Linux use `python3 -m venv .venv`.)
4. Activate it:

   * Windows PowerShell: `.venv\Scripts\Activate.ps1`
     (if blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first)
   * Windows Command Prompt: `.venv\Scripts\activate.bat`
   * macOS / Linux: `source .venv/bin/activate`

   You should see `(.venv)` at the start of the terminal line.
5. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```
6. In VS Code press **Ctrl+Shift+P**, choose **Python: Select Interpreter**
   and pick the one inside `.venv`.

## Run

```bash
streamlit run app.py
```

Your browser opens at <http://localhost:8501>. Stop the app with
**Ctrl+C** in the terminal.

## Project structure

```text
Inventory_Management_System/
├── app.py                  # entry point: page setup + sidebar navigation
├── requirements.txt
├── README.md
├── assets/
│   └── logo.png            # YOUR LOGO: replace this file (see "Your logo" below)
├── .streamlit/
│   └── config.toml         # colour theme (light content, dark sidebar)
├── modules/
│   ├── __init__.py
│   ├── config.py           # app name, currency, colours, constants
│   ├── store.py            # the in-memory "database"
│   ├── utils.py            # small helpers (money format, IDs, ranking)
│   ├── inventory.py        # stock changes + movement history
│   ├── products.py         # add / edit / delete / search products
│   ├── sales.py            # cart, discounts, profit, receipts
│   ├── reports.py          # totals, rankings, chart data
│   ├── sample_data.py      # random demo data
│   ├── branding.py         # finds your logo file
│   ├── style.py            # all custom CSS (cards, pills, receipt, sidebar)
│   └── ui.py               # shared Streamlit helpers (cards, charts, tables)
├── views/                  # the five pages
│   ├── 1_Dashboard.py
│   ├── 2_Products.py
│   ├── 3_Inventory.py
│   ├── 4_Sales.py
│   └── 5_Reports.py
└── tests/                  # python tests/test_logic.py  and  python tests/test_ui.py
```

How the pieces connect (no circular imports):

```text
config -> store, utils, style
store  -> inventory -> products
                    -> sales -> ui
store  -> reports
products + sales -> sample_data -> ui
pages use: ui, products, inventory, sales, reports
```

## How to use it

1. Click **Load demo data** (Dashboard or sidebar) to see a filled-in shop,
   or start from an empty app.
2. **Products > Add product**: fill in the form. Typing a new category
   creates it automatically.
3. **Inventory**: receive deliveries (*Add stock*) or record damage and
   losses (*Reduce stock*). Every change appears in *Movement history*.
4. **Sales > New sale**: pick a product, set the quantity, press *Add to
   cart*, choose a discount, and press *Complete sale*. Stock is reduced
   automatically and a receipt appears (download it as `.txt`).
5. **Reports** and **Dashboard** update immediately.

## Your logo

1. Put your logo in the `assets` folder as **`logo.png`**, replacing the
   placeholder that is already there.
2. Refresh the app. Your logo now appears at the top of the sidebar and as the
   icon in the browser tab.

Tips: a PNG with a **transparent background** works best. A wide logo of about
600 x 160 pixels or a square one both fit. The sidebar is dark, so light-coloured
logos look best. If you delete the file, the app shows the text name instead.
To use another file name or format (`.jpg`, `.svg`, `.webp`), change
`LOGO_FILE` in `modules/config.py`. The logo is not printed on receipts.

## Random demo data

Press **Load demo data** (Dashboard or sidebar) on an empty shop. You get a
different random shop every time: 14 products picked from a pool of 42, with
random prices, margins and stock levels (some low, some out of stock), and 10
random sales (different customers, discounts and dates over the last 14 days).

Once the shop has data, the sidebar button becomes **Add random demo data**:
it adds 6 more new random products and 4 more random sales whenever you press it.
Products are never added twice. After the first load, new sales are dated "now"
so the history stays in time order.

## Tests

```bash
python tests/test_logic.py   # products, stock, sales, reports and 30 random shops
python tests/test_ui.py      # clicks through the real pages (headless)
```

## Changing the currency

Open `modules/config.py` and change `CURRENCY = "Rs."` to anything you like,
for example `"$"`.

## Good to know (limitations)

* The pages folder is called `views` (not `pages`) on purpose: Streamlit treats
  a folder named `pages` specially, and opening a page's direct web address
  right after starting the server would skip `app.py` and show an unstyled page.
* Data is **not saved** between runs (in-memory by design).
* The data is shared by everyone who opens the app while it is running
  (it is one shop, one set of data). There are no user accounts.
* The selling price cannot be lower than the purchase price.
* Prices are stored as normal decimal numbers and rounded to 2 places.
* Past sales keep the prices they were sold at, even if you later edit or
  delete the product.
* "Estimated profit" = sale total (after discount) minus the purchase cost
  of the items sold.
* Charts are interactive (hover for values) but intentionally simple.
* Text typed by users is escaped (`html.escape`) before it is shown inside the
  custom HTML cards, so names like `<b>` cannot break the page.
