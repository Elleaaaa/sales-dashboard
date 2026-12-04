"""Single source of truth for Plotly styling and the traffic-light palette."""
from __future__ import annotations

import plotly.graph_objects as go

from dashboard.domain.constants import GREEN, RED, YELLOW

SURFACE = "#111827"
GRID = "#263449"
TEXT = "#E5E7EB"
MUTED = "#CBD5E1"

TRAFFIC_COLORS = {GREEN: GREEN, YELLOW: YELLOW, RED: RED}

BASE_LAYOUT = dict(
    paper_bgcolor=SURFACE,
    plot_bgcolor=SURFACE,
    font=dict(color=TEXT),
    margin=dict(l=20, r=35, t=45, b=20),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED)),
    xaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
    yaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
)


def style(fig: go.Figure, height: int = 400) -> go.Figure:
    """Apply the dashboard theme to a figure and return it."""
    fig.update_layout(height=height, **BASE_LAYOUT)
    return fig


def traffic_light(values, thresholds: tuple[float, float]) -> list[str]:
    """Map values to green/amber/red using two thresholds (low, high)."""
    low, high = thresholds
    return [GREEN if v >= high else YELLOW if v >= low else RED for v in values]


def quantile_thresholds(series, lower: float = 0.33, upper: float = 0.67) -> tuple[float, float]:
    """Threshold pair used by the traffic-light bars."""
    return float(series.quantile(lower)), float(series.quantile(upper))
