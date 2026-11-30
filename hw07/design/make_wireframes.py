"""HW7 Part A.2: labeled wireframes of both report pages (every visual, its fields/measures, its question).
Run from the repo root:  python hw07/design/make_wireframes.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent
EDGE, FILL, ACC, INK = "#5A5A5A", "#F4F4F4", "#1F5A99", "#222222"


def box(ax, x, y, w, h, title, body, accent=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                fc="#E8F0F8" if accent else FILL, ec=ACC if accent else EDGE, lw=1.2))
    ax.text(x + 0.8, y + h - 1.2, title, fontsize=9.5, fontweight="bold", va="top", color=INK, parse_math=False)
    ax.text(x + 0.8, y + h - 3.6, body, fontsize=7.6, va="top", color="#333333", linespacing=1.35, parse_math=False)


def page(name, fname, items):
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.set_xlim(0, 160); ax.set_ylim(0, 90); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 160, 90, fc="white", ec="#999999", lw=1.5))
    ax.text(1, 91.5, name, fontsize=13, fontweight="bold", color=INK)
    for it in items:
        box(ax, *it)
    fig.savefig(OUT / fname, dpi=110, bbox_inches="tight")
    plt.close(fig)


page("Wireframe · Page 1: Growth Drivers (16:9)", "wireframe_page1.png", [
    (2, 80, 108, 8, "T1 · Insight title (text box / card bound to [Title Page 1])",
     "e.g. 'AUM grew $2.08B in 2024 (+19.6%): markets +$2.01B, net new money +$0.08B'\nQ: what is the answer in one line?"),
    (112, 80, 22, 8, "S1 · Slicer: year", "dim_date[year]\nsingle select, saved 2024"),
    (136, 80, 22, 8, "S2 · Slicer: risk profile", "dim_client[risk_profile]\ndropdown, default all"),
    (2, 64, 38, 14, "K1 · Card: Ending AUM", "[Ending AUM], reference label [AUM YoY %]\n(vs [Ending AUM LY])\nQ: how big is the book, how fast did it grow?", True),
    (42, 64, 38, 14, "K2 · Card: Net Flows", "[Net Flows]\nQ: how much new money came in?", True),
    (82, 64, 38, 14, "K3 · Card: Market Change", "[Market Change]\nQ: how much came from everything else?"),
    (122, 64, 36, 14, "K4 · Card: Organic Growth Rate", "[Organic Growth Rate] = Net Flows / Ending AUM LY\nQ: growth rate from new money alone?"),
    (2, 12, 62, 50, "V1 · Waterfall: growth bridge",
     "Category: Bridge[Step] (sorted by Bridge[Order])\n  Dec prior-year AUM → Net flows → Market change\nValues: [Bridge Value]; Total = Dec AUM\nTitle fx: [Title Bridge]\n\nQ: where did the year's AUM change come from,\n    markets or new money?\nColors: start/total dark, net flows accent, market gray"),
    (66, 37, 92, 25, "V2 · Stacked bar: split by client tier",
     "Y: dim_client[client_tier] (sorted by total change, desc)\nX: [Net Flows] (accent) + [Market Change] (gray), axis from 0\nTitle fx: [Title Tier]; tooltip: [Net Flows Share of Growth]\nDrill-through source → Page 2 (right-click a tier)\nQ: which client segments drove growth, and with what?"),
    (66, 12, 92, 23, "V3 · Stacked bar: split by advisor region",
     "Y: dim_advisor[region] (sorted by total change, desc)\nX: [Net Flows] + [Market Change]\nTitle fx: [Title Region]\nQ: which regions drove growth?"),
    (2, 1, 156, 9, "C1 · Market Change caveat (text box)",
     "Market Change = AUM change minus net flows. It is a residual: investment performance plus fees, dividends and other\ncash effects inside accounts, not a measured market return.        + Filter note: [Filter Note] (slicer state for screenshots)"),
])

page("Wireframe · Page 2: Segment Detail (drill-through on dim_client[client_tier], Keep all filters = On)",
     "wireframe_page2.png", [
    (2, 80, 14, 8, "B1 · Back", "back button\nto Page 1"),
    (18, 80, 140, 8, "T2 · Title + dynamic subtitle [Subtitle Page 2]",
     "'Segment detail'  /  e.g. 'UHNW clients · 2024 · all regions' (SELECTEDVALUE on tier and year)"),
    (2, 63, 30, 15, "K1 · Card: Ending AUM", "[Ending AUM]\nQ: how big is this segment?", True),
    (34, 63, 30, 15, "K2 · Card: Ending Clients", "[Ending Clients]\nQ: how many relationships?"),
    (66, 63, 30, 15, "K3 · Card: Avg AUM per Client", "[Avg AUM per Client]\nQ: how big is a typical client?"),
    (98, 63, 28, 15, "K4 · Card: Fee Yield (bps)", "[Fee Yield (bps)]\nQ: what does it pay per $ managed?"),
    (128, 63, 30, 15, "K5 · Card: AUM-Weighted Alpha", "[AUM-Weighted Alpha]\nreference label [Alpha Signal]\nQ: is it beating benchmarks?"),
    (2, 2, 74, 59, "V1 · Line chart: segment AUM trend",
     "X: dim_date[month] (Jan–Dec of the selected year)\nY: [Ending AUM] (accent) and [Ending AUM LY] (gray, dashed)\nTitle fx: [Title Trend]\n\nQ: how did the segment's AUM move through the year,\n    against last year?"),
    (78, 2, 80, 59, "V2 · Table: top 10 clients by Ending AUM",
     "Columns: dim_client[client_id], [first_name], [last_name], [risk_profile],\n  [Ending AUM] (data bars), [AUM YoY %], [AUM-Weighted Alpha] (font color fx = [Alpha Font Color])\nVisual filter: client_id = Top 10 by [Ending AUM]\nTitle fx: [Title Top 10] (shows [Top 10 Client Share])\nSorted by Ending AUM desc\n\nQ: who are the biggest relationships, and are they growing\n    and outperforming?"),
])
print("wrote wireframes to", OUT)
