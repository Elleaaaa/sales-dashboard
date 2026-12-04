"""Static, data-free configuration shared by every layer."""
from __future__ import annotations

# Columns without which the dashboard cannot be built at all.
REQUIRED_COLUMNS = [
    "Order Time",
    "Product",
    "Total Sales (Rp)",
]

# Columns that enrich the dashboard but must not block the upload.
OPTIONAL_COLUMNS = [
    "Transaction No",
    "Paid Time",
    "time",
    "Outlet",
    "Order Type",
    "Sisa Tagihan (Rp.)",
    "Payment Method",
    "Payment",
    "Order",
]

ALL_COLUMNS = [
    "Transaction No",
    "Order Time",
    "Paid Time",
    "time",
    "Outlet",
    "Product",
    "Order Type",
    "Sisa Tagihan (Rp.)",
    "Total Sales (Rp)",
    "Payment Method",
    "Payment",
    "Order",
]

TEXT_COLUMNS = [
    "Transaction No",
    "Outlet",
    "Product",
    "Order Type",
    "Payment Method",
    "Payment",
    "Order",
]

CURRENCY_COLUMNS = ["Total Sales (Rp)", "Sisa Tagihan (Rp.)"]
DATETIME_COLUMNS = ["Order Time", "Paid Time"]

# Reference sheet names, matched case- and space-insensitively.
CATEGORY_SHEET = "category"
BOM_SHEET = "bom"

# Chart palette.
GREEN = "#159447"
YELLOW = "#D9900B"
RED = "#C62828"
COLORS = [GREEN, YELLOW, RED, "#16A085", "#B9770E", "#922B21"]

# BOM materials and their display units.
MATERIALS = ["Beans", "Milk", "Syrup", "Creamer", "Powder", "Tea"]

MATERIAL_UNITS = {
    "Beans": "g",
    "Milk": "ml",
    "Syrup": "ml",
    "Creamer": "g",
    "Powder": "g",
    "Tea": "ml",
}

# Accepted spellings for each material header in the BOM sheet.
BOM_COLUMNS = {
    "Beans": ["BEANS (gr)", "Beans (gr)", "Beans"],
    "Milk": ["MILK (ml)", "Milk (ml)", "Milk"],
    "Syrup": ["SYRUP (ml)", "Syrup (ml)", "Syrup"],
    "Creamer": ["CREAMER (gr)", "Creamer (gr)", "Creamer"],
    "Powder": ["POWDER (gr)", "Powder (gr)", "Powder"],
    "Tea": ["TEA (ml)", "Tea (ml)", "Tea"],
}

SIZE_ORDER = ["S", "M", "L", "XL", "Other"]
RECIPE_SIZES = ["M", "L", "XL"]
SIZE_SORT = {"S": 0, "M": 1, "L": 2, "XL": 3, "OTHER": 4}
WEEKDAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

# Recipe used when the workbook has no usable BOM sheet.
DEFAULT_BOM = {
    "ESPRESSO": {"M": {"Beans": 18}},
    "AMERICANO": {
        "M": {"Beans": 18},
        "L": {"Beans": 27},
        "XL": {"Beans": 36},
    },
    "CAPPUCINO": {
        "M": {"Beans": 18, "Milk": 100, "Creamer": 12},
        "L": {"Beans": 27, "Milk": 150, "Creamer": 12},
        "XL": {"Beans": 36, "Milk": 200, "Creamer": 12},
    },
    "LATTE": {
        "M": {"Beans": 18, "Milk": 100, "Creamer": 12},
        "L": {"Beans": 27, "Milk": 150, "Creamer": 12},
        "XL": {"Beans": 36, "Milk": 200, "Creamer": 12},
    },
    "FLAVORS LATTE": {
        "M": {"Beans": 9, "Milk": 100, "Syrup": 10, "Creamer": 12, "Powder": 25},
        "L": {"Beans": 18, "Milk": 150, "Syrup": 20, "Creamer": 12, "Powder": 25},
        "XL": {"Beans": 27, "Milk": 200, "Syrup": 30, "Creamer": 12, "Powder": 25},
    },
    "AMERICANO BASED": {
        "M": {"Beans": 18, "Syrup": 10},
        "L": {"Beans": 27, "Syrup": 20},
        "XL": {"Beans": 36, "Syrup": 30},
    },
    "MILK BASED": {
        "M": {"Milk": 100, "Syrup": 10, "Creamer": 12, "Powder": 25},
        "L": {"Milk": 150, "Syrup": 20, "Creamer": 12, "Powder": 25},
        "XL": {"Milk": 200, "Syrup": 30, "Creamer": 12, "Powder": 25},
    },
    "MATCHA": {
        "M": {"Milk": 100, "Syrup": 10, "Creamer": 12, "Powder": 25},
        "L": {"Milk": 150, "Syrup": 20, "Creamer": 12, "Powder": 25},
        "XL": {"Milk": 200, "Syrup": 30, "Creamer": 12, "Powder": 25},
    },
    "TEA": {
        "L": {"Syrup": 20, "Tea": 265},
        "XL": {"Syrup": 30, "Tea": 325},
    },
}
