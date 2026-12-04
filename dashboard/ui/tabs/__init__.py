"""One module per dashboard tab; each exposes ``render(view)``."""
from dashboard.ui.tabs import (
    bom_tab,
    overview,
    products,
    sales,
    stores,
    time_analysis,
    transactions,
)

TABS = [
    ("📊 Overview", overview),
    ("💰 Sales", sales),
    ("📦 Products", products),
    ("🕒 Time Analysis", time_analysis),
    ("🏪 Stores", stores),
    ("🧾 Transactions", transactions),
    ("🧪 BOM", bom_tab),
]
