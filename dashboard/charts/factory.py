"""Reusable figure builders.

Each function takes a tidy DataFrame and returns a styled ``go.Figure``.
Adding a chart type means adding one function here, not touching the tabs.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.charts.theme import (
    TRAFFIC_COLORS,
    quantile_thresholds,
    style,
    traffic_light,
)
from dashboard.domain.constants import COLORS, GREEN, RED, YELLOW

SALES = "Total Sales (Rp)"


def empty_figure(message: str = "No data available for this selection.") -> go.Figure:
    """Placeholder figure so layout never collapses when a slice is empty."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        showarrow=False,
        font=dict(color="#9CA3AF", size=14),
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style(fig, height=320)


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = GREEN, height: int = 400) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = px.line(df, x=x, y=y, title=title, markers=True, color_discrete_sequence=[color])
    fig.update_traces(line=dict(width=3))
    return style(fig, height)


def area_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = GREEN, height: int = 400) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = px.area(df, x=x, y=y, title=title, color_discrete_sequence=[color])
    return style(fig, height)


def donut_chart(df: pd.DataFrame, names: str, values: str, title: str, height: int = 400) -> go.Figure:
    if df.empty or float(df[values].sum()) <= 0:
        return empty_figure("No positive values to distribute.")
    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        hole=0.55,
        color_discrete_sequence=COLORS,
    )
    return style(fig, height)


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
    height: int = 400,
    show_text: bool = False,
    horizontal: bool = False,
) -> go.Figure:
    """Vertical (default) or horizontal bar chart."""
    if df.empty:
        return empty_figure()

    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        text=y if show_text else None,
        orientation="h" if horizontal else "v",
        color=color,
        color_discrete_sequence=COLORS if color else [GREEN],
    )

    if show_text:
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)

    return style(fig, height)


def grouped_bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str,
    title: str,
    category_order: dict | None = None,
    height: int = 500,
    tick_angle: int = 0,
) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        barmode="group",
        title=title,
        category_orders=category_order or {},
        color_discrete_sequence=COLORS,
    )
    fig.update_layout(
        xaxis_title=x,
        yaxis_title=y,
        xaxis_tickangle=tick_angle,
        legend_title=color,
    )
    return style(fig, height)


def ranked_bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    ascending: bool = False,
    height: int = 520,
) -> go.Figure:
    """Horizontal ranking bar coloured by percentile (green/amber/red)."""
    if df.empty:
        return empty_figure()

    chart = df.copy()
    rank = chart[x].rank(method="average", ascending=False, pct=True)
    chart["_color"] = [
        GREEN if r <= 1 / 3 else YELLOW if r <= 2 / 3 else RED for r in rank
    ]
    chart = chart.sort_values(x, ascending=ascending)
    order = chart[y].tolist()[::-1]

    fig = px.bar(
        chart,
        x=x,
        y=y,
        orientation="h",
        title=title,
        text=x,
        color="_color",
        color_discrete_map=TRAFFIC_COLORS,
        category_orders={y: order},
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig.update_layout(
        yaxis=dict(categoryorder="array", categoryarray=order),
        xaxis_title=x,
        yaxis_title="",
        showlegend=False,
    )
    return style(fig, height)


def traffic_light_bar(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    height: int = 450,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
) -> go.Figure:
    """Bar chart whose bars are coloured by their own quantile band."""
    if df.empty or df[y].max() == 0:
        return empty_figure()

    chart = df.copy()
    low, high = quantile_thresholds(chart[y])
    chart["_color"] = traffic_light(chart[y], (low, high))

    fig = px.bar(
        chart,
        x=x,
        y=y,
        title=title,
        color="_color",
        color_discrete_map=TRAFFIC_COLORS,
    )
    fig.update_layout(
        xaxis_title=xaxis_title or x,
        yaxis_title=yaxis_title or y,
        showlegend=False,
    )
    return style(fig, height)


def hourly_bar(df: pd.DataFrame, y: str, title: str, yaxis_title: str) -> go.Figure:
    """Hourly bars with a linear hour axis from 0 to 23."""
    fig = traffic_light_bar(df, "Hour", y, title, yaxis_title=yaxis_title)
    fig.update_layout(xaxis=dict(tickmode="linear", dtick=1, title="Hour of Day"))
    return fig


def material_bar(df: pd.DataFrame, title: str) -> go.Figure:
    if df.empty:
        return empty_figure("No material consumption for the selected period.")
    fig = px.bar(
        df,
        x="Material",
        y="Total Used",
        color="Material",
        text="Total Used",
        title=title,
        color_discrete_sequence=COLORS,
    )
    fig.update_traces(texttemplate="%{text:,.2f}", textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, yaxis_title="Quantity (see unit labels)")
    return style(fig, height=420)
