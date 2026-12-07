"""Plotly figures shared by the pages (no Streamlit code).

Week 11 rules: one accent color (blue, the same #1F5A99 as the Assignment 7 report) for the thing
the reader should look at, grays for everything else, bars from zero and sorted, labels in $B/$M.
"""
import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from wildcat.metrics import money

ACCENT = "#1F5A99"      # net flows / the selected year / the selected client
GRAY = "#B0B0B0"        # market change / context
INK = "#595959"         # balances (start and end of the bridge)
FONT = dict(family="Segoe UI, Arial, sans-serif", size=13, color="#262730")


def _trim(label: str) -> str:
    """$1.50B -> $1.5B, $500.0M -> $500M (tick labels only)."""
    return re.sub(r"\.?0+([BMK])$", lambda m: m.group(1), label) if "." in label else label


def money_axis(fig: go.Figure, lo: float, hi: float, axis: str = "y", n: int = 5) -> go.Figure:
    """Ticks labelled like the cards ($12.73B, $500.0M) instead of Plotly's SI '12G'."""
    lo, hi = min(lo, 0.0), max(hi, 0.0)
    raw = (hi - lo) / n if hi > lo else 1.0
    mag = 10 ** np.floor(np.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    ticks = np.arange(np.floor(lo / step) * step, hi + step, step)
    labels = [_trim(money(t)) for t in ticks]
    upd = fig.update_yaxes if axis == "y" else fig.update_xaxes
    upd(tickmode="array", tickvals=ticks, ticktext=labels)
    return fig


def _layout(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    fig.update_layout(title=dict(text=title, x=0, xanchor="left", font=dict(size=16)),
                      height=height, margin=dict(l=10, r=20, t=60, b=10), font=FONT,
                      plot_bgcolor="white", paper_bgcolor="white", showlegend=True,
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1))
    fig.update_xaxes(showgrid=False, zeroline=True, zerolinecolor="#D0D0D0")
    fig.update_yaxes(showgrid=True, gridcolor="#EEEEEE", zeroline=True, zerolinecolor="#D0D0D0")
    return fig


def bridge(g: dict, year: int, title: str) -> go.Figure:
    """Waterfall from last year's ending AUM to this year's: net flows (accent) and market change (gray)."""
    start, flows, market, end = g["ending_aum_ly"], g["net_flows"], g["market_change"], g["ending_aum"]
    steps = [
        (f"Dec {year - 1} AUM", 0.0, start, INK),
        ("Net flows", start if flows >= 0 else start + flows, abs(flows), ACCENT),
        ("Market change", (start + flows) if market >= 0 else start + flows + market, abs(market), GRAY),
        (f"Dec {year} AUM", 0.0, end, INK),
    ]
    labels = [money(start), ("+" if flows >= 0 else "") + money(flows),
              ("+" if market >= 0 else "") + money(market), money(end)]
    fig = go.Figure(go.Bar(
        x=[s[0] for s in steps], y=[s[2] for s in steps], base=[s[1] for s in steps],
        marker_color=[s[3] for s in steps], text=labels, textposition="outside",
        cliponaxis=False, hoverinfo="x+text", showlegend=False))
    fig.update_yaxes(rangemode="tozero")
    money_axis(fig, 0.0, max(start, end, start + flows + max(market, 0)) * 1.08)
    return _layout(fig, title)


def split_bars(rows: pd.DataFrame, by: str, title: str) -> go.Figure:
    """Horizontal stacked bars: net flows (accent) + market change (gray) per segment, sorted by total change."""
    d = rows.assign(total=rows["net_flows"] + rows["market_change"]).sort_values("total")
    d[by] = [f"<b>{m}</b><br>{money(f)} new money" for m, f in zip(d[by], d["net_flows"])]
    fig = go.Figure()
    fig.add_bar(y=d[by], x=d["net_flows"], orientation="h", name="Net flows", marker_color=ACCENT,
                hovertemplate="%{y}<extra>net flows</extra>")
    fig.add_bar(y=d[by], x=d["market_change"], orientation="h", name="Market change", marker_color=GRAY,
                text=[money(v) for v in d["market_change"]], textposition="auto", textfont_color="#262730")
    fig.update_layout(barmode="relative")
    neg = d[["net_flows", "market_change"]].clip(upper=0).sum(axis=1).min()
    pos = d[["net_flows", "market_change"]].clip(lower=0).sum(axis=1).max()
    money_axis(fig, neg, pos, axis="x", n=4)
    return _layout(fig, title, height=300 if len(d) <= 3 else 380)


def aum_line(series: pd.Series, year: int, title: str, ly: pd.Series | None = None) -> go.Figure:
    """Monthly AUM line: the selected year in the accent, other months (or last year, dashed) in gray."""
    fig = go.Figure()
    if ly is not None:   # year-over-year view: this year vs last year by month number
        fig.add_scatter(x=ly.index.month, y=ly.values, name=f"{year - 1}", mode="lines",
                        line=dict(color=GRAY, dash="dash", width=2))
        fig.add_scatter(x=series.index.month, y=series.values, name=f"{year}", mode="lines+markers",
                        line=dict(color=ACCENT, width=3))
        fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)),
                         ticktext=["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    else:                # full history, the selected year highlighted
        fig.add_scatter(x=series.index, y=series.values, name="All years", mode="lines",
                        line=dict(color=GRAY, width=2))
        cur = series[series.index.year == year]
        fig.add_scatter(x=cur.index, y=cur.values, name=str(year), mode="lines+markers",
                        line=dict(color=ACCENT, width=3))
    vals = series.values if ly is None else np.concatenate([series.values, ly.values])
    fig.update_yaxes(rangemode="tozero")
    money_axis(fig, 0.0, float(vals.max()) * 1.05 if len(vals) else 1.0)
    return _layout(fig, title, height=340)


def return_vs_benchmark(rows: pd.DataFrame, title: str) -> go.Figure:
    """Client YTD return (accent) vs its benchmark (gray dashed) by month."""
    fig = go.Figure()
    fig.add_scatter(x=rows["month"], y=rows["benchmark_return_ytd"], name=rows["benchmark"].iloc[-1],
                    mode="lines", line=dict(color=GRAY, dash="dash", width=2))
    fig.add_scatter(x=rows["month"], y=rows["return_ytd"], name="Client return (YTD)",
                    mode="lines+markers", line=dict(color=ACCENT, width=3))
    fig.update_yaxes(tickformat=".0%")
    return _layout(fig, title, height=340)
