# Cafe Sales Dashboard

Streamlit app that turns a café sales workbook into an interactive dashboard:
KPIs, sales trends, product/size/category analysis, outlet performance,
transaction export and a Bill-of-Materials consumption estimate.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pip install -r requirements-dev.txt
pytest -q
```

`sample_sales.xlsx` is a ready-made workbook with `Data`, `Category` and `BOM`
sheets for a first run.

## Architecture

Dependencies point inwards. `domain` never imports Streamlit or Plotly, so all
business rules are testable in plain pandas.

```
app.py                          composition root: page config, upload, KPIs, tabs
dashboard/
  exceptions.py                 typed errors (DashboardError hierarchy)
  domain/                       pure pandas logic, no I/O, no UI
    constants.py                column names, palette, materials, default BOM
    normalizers.py              column/product/category/size normalisation
    formatting.py               currency and quantity display helpers
    currency.py                 mixed-format rupiah parsing
    cleaning.py                 schema validation, typing, derived time columns
    products.py                 product explosion, size/category assignment
    bom.py                      BOM sheet parsing and consumption estimation
    analytics.py                aggregations behind every KPI and chart
  io/
    loading.py                  file reading (xlsx/xls/csv/txt), sheet discovery
  services/
    pipeline.py                 cached orchestration -> DashboardData/DashboardView
    state.py                    session-state helpers and chart keys
  charts/
    theme.py                    Plotly layout, palette, traffic-light thresholds
    factory.py                  reusable figure builders (line, bar, donut, ...)
  ui/
    theme.py                    page config + stylesheet injection
    styles.css                  all CSS (no inline styles in Python)
    layout.py                   sidebar, sticky header, date filter, welcome
    components.py               chart/table/download/metric widgets
    tabs/                       one module per tab, each exposing render(view)
      overview.py sales.py products.py time_analysis.py stores.py
      transactions.py bom_tab.py
tests/                          pytest suite for the domain, io and analytics
```

## Module responsibilities

| Module | Responsibility | Depends on |
| --- | --- | --- |
| `domain/constants.py` | Single place for column lists, palette, materials, default recipes | - |
| `domain/normalizers.py` | Canonical comparison keys for columns, products, categories, sizes | pandas |
| `domain/currency.py` | Parse `Rp 1.234.567`, `1,234,567.89`, `1.234,56`, dashes | pandas |
| `domain/cleaning.py` | Validate schema, coerce types, add Date/Hour/Day/Month/Year/Weekday | constants, currency, normalizers |
| `domain/products.py` | Explode comma-separated products, derive Size/Base Product/Category | constants, normalizers |
| `domain/bom.py` | Parse grouped BOM header, resolve recipes, estimate usage, status flags | constants, normalizers |
| `domain/analytics.py` | KPIs and every aggregation the charts need | constants |
| `io/loading.py` | Read uploads, find Category/BOM sheets, sniff CSV delimiters | constants, exceptions |
| `services/pipeline.py` | Orchestrate the pipeline, cache by content hash, expose `scoped()` view | domain, io |
| `services/state.py` | Session state, stable chart keys, date-filter reset | streamlit |
| `charts/factory.py` | DataFrame -> styled Plotly figure; empty-state placeholders | plotly, domain constants |
| `charts/theme.py` | Dark layout, palette, quantile thresholds | plotly |
| `ui/layout.py` | Sidebar uploader, sticky header, global date filter, welcome screen | constants, state |
| `ui/components.py` | `render_chart`, `dataframe`, `download_csv`, `kpi_row`, `section` | streamlit |
| `ui/tabs/*` | Presentation per tab; no business logic, no data access | charts, analytics, components |
| `app.py` | Wiring only | everything above |

Adding a chart: add an aggregation in `domain/analytics.py` (if new) and a
builder in `charts/factory.py`, then call it from the relevant tab. Adding a
tab: create `ui/tabs/<name>.py` with `render(view)` and register it in
`ui/tabs/__init__.py`. Neither change touches the others.

## Data contract

Required columns (the app stops with a clear message if they are missing):

- `Order Time`, `Product`, `Total Sales (Rp)`

Optional columns (missing ones are created empty, so the dashboard still
renders): `Transaction No`, `Paid Time`, `time`, `Outlet`, `Order Type`,
`Sisa Tagihan (Rp.)`, `Payment Method`, `Payment`, `Order`.

Reference sheets, matched by name case- and space-insensitively:

- `Category`: `Product`, `Category`
- `BOM`: row 1 ingredient groups (merged cells fine), row 2 sizes `M`/`L`/`XL`,
  then one row per category

## Behaviour changes from the original single-file app

| # | Issue in the original | Now |
| --- | --- | --- |
| 1 | `DEFAULT_BOM.copy()` was a shallow copy; mutating a recipe leaked into the default | deep copy via `copy.deepcopy`; regression test added |
| 2 | `st.metric` number format `"%,.2f"` is invalid and crashed the BOM tab | `"%.2f"` |
| 3 | All 12 columns were mandatory, so a workbook without `time`/`Order` was rejected | 3 required, 9 optional |
| 4 | `Payment`/`Order` were filled with `""` then `parse_currency` was never applied to them | typed up front, no silent coercion |
| 5 | Date filter stayed on the previous file's range after a new upload | reset when the file content changes |
| 6 | BOM parse failures fell back to defaults silently | fallback still happens, but a visible warning explains why |
| 7 | `%` in `dayfirst` parsing dropped mixed-format timestamps | strict pass, then `format="mixed"` retry |
| 8 | Chart counter lived in a module global, so keys drifted between runs | session-scoped, reset per run |
| 9 | Whole workbook re-parsed on every widget interaction | `st.cache_data` keyed by SHA-256 of the file |
| 10 | `ranking_chart` mixed plotting with `st.info`/`st.plotly_chart` | charts return figures; tabs render them |
| 11 | Unreadable file produced a raw traceback | typed errors + one friendly message, details logged |
| 12 | Filters assumed non-empty results | explicit empty-selection path |
| 13 | 1000+ lines of CSS and markup inline in Python | `ui/styles.css` + `ui/theme.py` |

## Notes on caching and session state

- `load_dashboard_data` is cached on the file hash, so re-runs from the date
  filter or a selectbox never re-read the Excel file.
- The date range is recomputed into a `DashboardView` per run; only the product
  explosion and BOM estimate are repeated, and they are vectorised.
- Chart keys come from `state.next_chart_key()`, which resets at the start of
  each run, so keys are unique within a run and stable across runs.
