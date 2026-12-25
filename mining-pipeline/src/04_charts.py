"""
Step 4 - draw the charts.

What this step does
-------------------
Reads the tables built in step 3 and saves four PNG charts to output/charts/.
Every chart is drawn only from tables in the database. Nothing is typed in.

Run it with:   python src/04_charts.py
"""
import sqlite3

import matplotlib
matplotlib.use("Agg")              # draw to files; no screen needed
import matplotlib.pyplot as plt
import pandas as pd

from common import DB_PATH, OUTPUT

# --- One dark look for every chart -----------------------------------------
SURFACE = "#191919"     # background
TEXT = "#efefef"        # main text
MUTED = "#9c9c9c"       # axis labels and notes
GRID = "#333333"
# Series colours, always used in this order so a colour means the same thing
# on every chart. They are chosen to stay distinguishable for colour-blind
# readers on a dark background.
BLUE, ORANGE, AQUA, YELLOW = "#338ced", "#e76624", "#00a888", "#d28e05"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE, "text.color": TEXT,
    "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "grid.color": GRID, "font.size": 11, "font.family": "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False,
})

charts = OUTPUT / "charts"
charts.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(DB_PATH)


def finish(fig, ax, title, subtitle, source, filename, left=0.09):
    """Add the title, subtitle and source line, then save the chart."""
    fig.text(0.06, 0.95, title, fontsize=15, fontweight="bold", color=TEXT)
    fig.text(0.06, 0.905, subtitle, fontsize=10.5, color=MUTED)
    fig.text(0.06, 0.025, source, fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=left, right=0.86, top=0.85, bottom=0.17)
    fig.savefig(charts / filename, dpi=160)
    plt.close(fig)
    print("saved", filename)


# ---------------------------------------------------------------------------
# Chart 1: world prices of four commodities, 2000-2002 average = 100
# ---------------------------------------------------------------------------
# Indexing puts commodities with very different units (dollars per tonne,
# dollars per ounce) on one scale, so the lines show how much each ROSE.
idx = pd.read_sql("SELECT * FROM prices_yearly_indexed", con)
lines = [("Iron ore, cfr spot", "Iron ore", BLUE),
         ("Coal, Australian", "Thermal coal", ORANGE),
         ("Copper", "Copper", AQUA),
         ("Gold", "Gold", YELLOW)]
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.axvspan(2003, 2011, color="#ffffff", alpha=0.05, lw=0)   # the boom years
ax.text(2003.15, 0.97, "Boom, 2003 to 2011", color=MUTED, fontsize=9.5,
        va="top", transform=ax.get_xaxis_transform())
ends = []
for series, label, colour in lines:
    d = idx[idx.price_series == series].sort_values("year")
    ax.plot(d.year, d.index_2000_02, color=colour, lw=2)
    ends.append([d.index_2000_02.iloc[-1], label, colour])
# Label each line at its right-hand end. If two labels would overlap, nudge
# the upper one up so both stay readable.
ends.sort()
for i in range(1, len(ends)):
    if ends[i][0] - ends[i - 1][0] < 28:
        ends[i][0] = ends[i - 1][0] + 28
for y, label, colour in ends:
    ax.plot([2015.35], [y], marker="o", ms=6, color=colour, clip_on=False)
    ax.text(2015.6, y, label, color=TEXT, va="center", fontsize=10)
ax.axhline(100, color=MUTED, lw=0.8, ls=":")
ax.set_xlim(1995, 2015)
ax.set_xticks(range(1995, 2016, 5))
ax.set_ylim(0, None)
ax.grid(axis="y", lw=0.6)
ax.set_ylabel("Index, 2000 to 2002 average = 100")
finish(fig, ax, "Mineral prices multiplied during the boom",
       "World prices in US dollars, yearly averages, not adjusted for inflation",
       "Source: World Bank Commodity Price Data (The Pink Sheet), monthly file, "
       "updated 2 Dec 2026. Built by src/04_charts.py.",
       "1_world_prices_indexed.png")

# ---------------------------------------------------------------------------
# Chart 2: the price shock for each commodity in the deposit lookup
# ---------------------------------------------------------------------------
shock = pd.read_sql("""
    SELECT price_series, price_ratio FROM price_shock
    WHERE price_series IN (SELECT price_series FROM commodity_price_map)
    ORDER BY price_ratio
""", con)
nice = {"Iron ore, cfr spot": "Iron ore", "Coal, Australian": "Thermal coal",
        "Aluminum": "Aluminium"}
labels = [nice.get(s, s) for s in shock.price_series]
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.barh(labels, shock.price_ratio, color=BLUE, height=0.62)
for y, v in enumerate(shock.price_ratio):
    ax.text(v + 0.04, y, f"{v:.1f}x", va="center", color=TEXT, fontsize=10)
ax.axvline(1, color=MUTED, lw=0.8, ls=":")
ax.text(1.02, -0.85, "1x = no change", color=MUTED, fontsize=9)
ax.set_xlim(0, shock.price_ratio.max() * 1.12)
ax.set_ylim(-1.1, len(labels) - 0.4)
ax.set_xlabel("Average price 2003 to 2011, as a multiple of the 2000 to 2002 average")
ax.tick_params(axis="y", colors=TEXT, length=0)
ax.grid(axis="x", lw=0.6)
ax.set_axisbelow(True)
finish(fig, ax, "Every mineral price rose, but not equally",
       "The gap between commodities is what the exposure measure uses",
       "Source: World Bank Commodity Price Data (The Pink Sheet). Nominal US "
       "dollars. Query: sql/01_price_shock.sql.",
       "2_price_shock_by_commodity.png", left=0.15)

# ---------------------------------------------------------------------------
# Chart 3: where the deposits are
# ---------------------------------------------------------------------------
dep = pd.read_sql("SELECT * FROM deposit_exposure", con)
# Keep points on or near the mainland so the map is readable.
dep = dep[dep.longitude.between(112, 155) & dep.latitude.between(-44.5, -9.5)]
is_iron = dep.price_series == "Iron ore, cfr spot"
is_coal = dep.price_series == "Coal, Australian"
other = dep.price_shock.notna() & ~is_iron & ~is_coal
none = dep.price_shock.isna()
fig, ax = plt.subplots(figsize=(10, 7.4))
groups = [(none, "No price series matched", "#5a5a5a", 5),
          (other, "Other priced minerals (mostly gold)", AQUA, 7),
          (is_coal, "Black coal", ORANGE, 9),
          (is_iron, "Iron ore", BLUE, 9)]
for mask, label, colour, size in groups:
    ax.scatter(dep.longitude[mask], dep.latitude[mask], s=size, color=colour,
               alpha=0.8, linewidths=0, label=f"{label} ({mask.sum():,})")
ax.set_aspect(1.15)      # rough correction so Australia is not stretched
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.grid(lw=0.4)
leg = ax.legend(loc="lower left", frameon=False, fontsize=9.5, markerscale=2.2)
for t in leg.get_texts():
    t.set_color(TEXT)
fig.text(0.06, 0.95, "The deposits trace the shape of the country",
         fontsize=15, fontweight="bold", color=TEXT)
fig.text(0.06, 0.915, "Each dot is one deposit in today's national list. "
         "This is NOT yet the pre-2003 list the thesis needs.",
         fontsize=10.5, color=MUTED)
fig.text(0.06, 0.02, "Source: Geoscience Australia, Mineral Deposits and "
         "Mineral Resources web service, layer ama:MineralDeposits, "
         "downloaded 24 Dec 2026. No coastline is drawn: the boundary files are "
         "not yet downloaded.", fontsize=8.5, color=MUTED, wrap=True)
fig.subplots_adjust(left=0.09, right=0.96, top=0.88, bottom=0.14)
fig.savefig(charts / "3_deposit_map.png", dpi=160)
plt.close(fig)
print("saved 3_deposit_map.png")

# ---------------------------------------------------------------------------
# Chart 4: the Reserve Bank's commodity price index (Australia's export basket)
# ---------------------------------------------------------------------------
rba = pd.read_sql("""
    SELECT year + (month - 0.5) / 12.0 AS t, index_value, title, unit
    FROM rba_commodity_index
    WHERE series_id = 'GRCPAIUSD' AND year BETWEEN 1990 AND 2015
    ORDER BY t
""", con)
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.axvspan(2003, 2012, color="#ffffff", alpha=0.05, lw=0)
ax.text(2003.15, 0.97, "Boom, 2003 to 2011", color=MUTED, fontsize=9.5,
        va="top", transform=ax.get_xaxis_transform())
ax.plot(rba.t, rba.index_value, color=BLUE, lw=2)
ax.set_xlim(1990, 2016)
ax.set_ylim(0, None)
ax.grid(axis="y", lw=0.6)
ax.set_ylabel(rba.unit.iloc[0])
finish(fig, ax, "Australia's export prices took off after 2003",
       "RBA Index of Commodity Prices, all items, US dollar terms, monthly",
       "Source: Reserve Bank of Australia, statistical table I2 "
       "(series GRCPAIUSD), published 18 Dec 2026.",
       "4_rba_commodity_index.png")
con.close()
