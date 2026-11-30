"""HW7 Part A.5: Claude's prototype options for the flows-vs-market split, drawn from data/growth_extract.csv.

Each option uses only chart types Power BI Desktop has built in (waterfall, stacked bar, 100% stacked bar,
clustered column). Accent = net flows (new money, the question's focus); gray = market change (context).
Run from the repo root:  python hw07/design/prototypes/make_prototypes.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HW = Path(__file__).resolve().parents[2]
OUT = HW / "design" / "prototypes"
df = pd.read_csv(HW / "data" / "growth_extract.csv")
y24 = df[df["year"] == 2024]          # balances are only added within one year

ACCENT, GRAY, DARK, INK = "#1F5A99", "#B0B0B0", "#2B2B2B", "#404040"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#BBBBBB", "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK})


def bn(x):
    return ("-" if x < 0 else "") + f"\\${abs(x) / 1e9:,.2f}B"   # escaped: a bare $ starts matplotlib math mode


def mn(x):
    return ("-" if x < 0 else "") + f"\\${abs(x) / 1e6:,.1f}M"


# ── Option A: waterfall (firm bridge) ───────────────────────────────────────
ly, nf, mc, end = (y24[c].sum() for c in ["ending_aum_ly", "net_flows", "market_change", "ending_aum"])
fig, ax = plt.subplots(figsize=(8, 4.5))
steps = [("Dec 2023 AUM", 0, ly, DARK), ("Net flows", ly, nf, ACCENT),
         ("Market change", ly + nf, mc, GRAY), ("Dec 2024 AUM", 0, end, DARK)]
for i, (lab, base, h, col) in enumerate(steps):
    ax.bar(i, h / 1e9, bottom=base / 1e9, color=col, width=0.6)
    ax.text(i, (base + h) / 1e9 + 0.15, bn(h) if i in (0, 3) else "+" + (mn(h) if abs(h) < 1e9 else bn(h)),
            ha="center", color=INK, fontsize=10)
ax.set_xticks(range(4), [s[0] for s in steps])
ax.set_ylabel("AUM (\\$B)")
ax.set_ylim(0, 14.5)
ax.set_title("Option A · Waterfall: markets added \\$2.01B, net new money \\$0.08B (4% of growth)",
             loc="left", fontsize=11, color=DARK)
fig.tight_layout()
fig.savefig(OUT / "option_a_waterfall.png", dpi=150)
plt.close(fig)

# ── Option B: stacked bars by tier and by region (absolute $) ───────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for ax, dim, title in ((axes[0], "client_tier", "By client tier"), (axes[1], "region", "By advisor region")):
    g = y24.groupby(dim)[["net_flows", "market_change"]].sum()
    g = g.loc[(g["net_flows"] + g["market_change"]).sort_values().index]   # largest on top
    ax.barh(g.index, g["net_flows"] / 1e9, color=ACCENT, label="Net flows", height=0.6)
    ax.barh(g.index, g["market_change"] / 1e9, left=g["net_flows"] / 1e9, color=GRAY,
            label="Market change", height=0.6)
    for i, (n, m) in enumerate(zip(g["net_flows"], g["market_change"])):
        ax.text((n + m) / 1e9 + 0.02, i, f"{mn(n)} new · {bn(m)} market", va="center", fontsize=8.5, color=INK)
    ax.set_xlabel("2024 AUM change (\\$B)")
    ax.set_xlim(0, 2.3 if dim == "client_tier" else 1.15)
    ax.set_title(title, loc="left", fontsize=10.5, color=DARK)
fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, loc="lower center", ncol=2)
fig.suptitle("Option B · Stacked bar: UHNW and the Northeast carry the growth, almost all of it from markets",
             x=0.01, ha="left", fontsize=11, color=DARK)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_b_stacked_bar.png", dpi=150)
plt.close(fig)

# ── Option C: 100% stacked bar (share of growth from new money) ────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for ax, dim, title in ((axes[0], "client_tier", "By client tier"), (axes[1], "region", "By advisor region")):
    g = y24.groupby(dim)[["net_flows", "market_change"]].sum()
    share = g["net_flows"] / (g["net_flows"] + g["market_change"])
    order = share.sort_values().index
    ax.barh(order, share[order], color=ACCENT, height=0.6, label="Net flows")
    ax.barh(order, 1 - share[order], left=share[order], color=GRAY, height=0.6, label="Market change")
    for i, s in enumerate(share[order]):
        ax.text(s + 0.01, i, f"{s:.0%}", va="center", fontsize=9, color=INK)
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("Share of 2024 AUM change")
    ax.set_title(title, loc="left", fontsize=10.5, color=DARK)
fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, loc="lower center", ncol=2)
fig.suptitle("Option C · 100% stacked bar: only Retail grew mostly from new money (52%)",
             x=0.01, ha="left", fontsize=11, color=DARK)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(OUT / "option_c_100pct_stacked.png", dpi=150)
plt.close(fig)

# ── Option D: clustered column by year (flows only; never sum ending_aum across years) ──
yr = df[df["year"] >= 2021].groupby("year")[["net_flows", "market_change"]].sum()
fig, ax = plt.subplots(figsize=(8, 4.5))
x = range(len(yr))
ax.bar([i - 0.18 for i in x], yr["net_flows"] / 1e9, width=0.34, color=ACCENT, label="Net flows")
ax.bar([i + 0.18 for i in x], yr["market_change"] / 1e9, width=0.34, color=GRAY, label="Market change")
ax.axhline(0, color="#888888", lw=0.8)
for i, (n, m) in enumerate(zip(yr["net_flows"], yr["market_change"])):
    ax.text(i + 0.18, m / 1e9 + (0.06 if m >= 0 else -0.16), bn(m), ha="center", fontsize=8.5, color=INK)
    ax.text(i - 0.18, n / 1e9 + 0.06, mn(n), ha="center", fontsize=8.5, color=INK)
ax.set_xticks(list(x), [str(v) for v in yr.index])
ax.set_ylabel("\\$B")
ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, -0.08))
ax.set_ylim(-1.1, 2.4)
ax.set_title("Option D · Clustered column by year: new money is steady; markets swing the total",
             loc="left", fontsize=11, color=DARK)
fig.tight_layout()
fig.savefig(OUT / "option_d_clustered_by_year.png", dpi=150)
plt.close(fig)
print("wrote 4 prototypes to", OUT)
