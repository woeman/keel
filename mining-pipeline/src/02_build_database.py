"""
Step 2 - turn the raw files into tidy tables in one SQL database.

What this step does
-------------------
Reads each raw file, reshapes it into a "tidy" table (one row per observation,
one column per variable) and stores it in data/mining.sqlite.

Why a database?
---------------
The thesis joins three kinds of data: prices (by commodity and month),
deposits (by place and commodity) and, later, census counts (by area and
year). SQL is the standard language for joining tables on a shared key, so we
put everything in one small database and do the joins there.

The database is rebuilt from scratch on every run, so it can never drift away
from the raw files.

Run it with:   python src/02_build_database.py
"""
import sqlite3
import xml.etree.ElementTree as ET

import pandas as pd

from common import DB_PATH, RAW, ROOT, load_manifest

manifest = load_manifest()

# Start with an empty database every time (see "Why" above).
if DB_PATH.exists():
    DB_PATH.unlink()
con = sqlite3.connect(DB_PATH)

# ---------------------------------------------------------------------------
# Table 0: sources. A copy of the download log, so that provenance lives
# inside the database next to the numbers.
# ---------------------------------------------------------------------------
sources = pd.DataFrame(
    [{"source_id": k, **v} for k, v in manifest.items()]
)
sources.to_sql("sources", con, index=False)

# ---------------------------------------------------------------------------
# Table 1: prices_monthly  (World Bank Pink Sheet)
# ---------------------------------------------------------------------------
# The sheet is "wide": one row per month, one column per commodity.
#   spreadsheet row 5 = commodity names, row 6 = units, data from row 7.
# pandas counts rows from 0, so row 5 is header index 4.
wb_file = RAW / "worldbank_pinksheet_monthly" / "CMO-Historical-Data-Monthly.xlsx"
wide = pd.read_excel(wb_file, sheet_name="Monthly Prices", header=None)

names = wide.iloc[4]   # commodity names
units = wide.iloc[5]   # units, e.g. ($/mt)
data = wide.iloc[6:]   # the numbers

rows = []
for col in range(1, wide.shape[1]):
    name = names[col]
    if pd.isna(name):
        continue  # an empty spacer column
    for period, value in zip(data[0], data[col]):
        # The World Bank writes "…" or "..." where it has no price.
        # pd.to_numeric(errors="coerce") turns anything non-numeric into NaN
        # (missing), and we simply skip those cells. We never fill them in.
        value = pd.to_numeric(value, errors="coerce")
        if pd.isna(value) or not isinstance(period, str):
            continue
        year, month = period.split("M")        # "2003M07" -> "2003", "07"
        rows.append({
            "price_series": str(name).strip(),
            "unit": str(units[col]).strip("() "),
            "year": int(year),
            "month": int(month),
            "price_usd": float(value),         # nominal US dollars
            "source_id": "worldbank_pinksheet_monthly",
        })
prices = pd.DataFrame(rows)
prices.to_sql("prices_monthly", con, index=False)
print(f"prices_monthly: {len(prices):,} rows, "
      f"{prices.price_series.nunique()} series, "
      f"{prices.year.min()}-{prices.year.max()}")

# ---------------------------------------------------------------------------
# Table 2: rba_commodity_index  (RBA table I2)
# ---------------------------------------------------------------------------
# Layout: row 2 = titles, row 11 = series IDs, data from row 12.
rba_file = RAW / "rba_i2_commodity_prices" / "i02hist.xlsx"
rba = pd.read_excel(rba_file, sheet_name="Data", header=None)
titles = rba.iloc[1]
unit_row = rba.iloc[5]
ids = rba.iloc[10]
assert ids[0] == "Series ID", "RBA file layout has changed - check by eye"
body = rba.iloc[11:]

rows = []
for col in range(1, rba.shape[1]):
    for date, value in zip(body[0], body[col]):
        if pd.isna(value) or pd.isna(date):
            continue
        date = pd.Timestamp(date)
        rows.append({
            "series_id": ids[col],
            "title": titles[col],
            "unit": unit_row[col],
            "year": date.year,
            "month": date.month,
            "index_value": float(value),
            "source_id": "rba_i2_commodity_prices",
        })
rba_tidy = pd.DataFrame(rows)
rba_tidy.to_sql("rba_commodity_index", con, index=False)
print(f"rba_commodity_index: {len(rba_tidy):,} rows")

# ---------------------------------------------------------------------------
# Tables 3 and 4: deposits and deposit_commodities  (Geoscience Australia)
# ---------------------------------------------------------------------------
# The file is GML, a kind of XML. Each deposit is one <ama:MineralDeposits>
# element whose children are the fields (name, state, longitude, ...).
gml_file = RAW / "ga_mineral_deposits_current" / "ama_MineralDeposits.gml"
tree = ET.parse(gml_file)

def local(tag: str) -> str:
    """XML tags arrive as '{long-namespace}NAME'. Keep just NAME."""
    return tag.split("}")[-1]

deposit_rows, commodity_rows = [], []
for el in tree.iter():
    if local(el.tag) != "MineralDeposits":
        continue
    f = {local(child.tag): (child.text or "").strip() for child in el}
    deposit_id = int(f["ENO"])     # Geoscience Australia's own ID number
    deposit_rows.append({
        "deposit_id": deposit_id,
        "name": f["DEPOSIT_NAME"],
        "state": f.get("STATE") or None,
        "longitude": float(f["LONG_GDA94"]),
        "latitude": float(f["LAT_GDA94"]),
        "operating_status": f["OPERATING_STATUS"],
        "commodity_names": f.get("COMMODITY_NAMES") or None,
        "source_id": "ga_mineral_deposits_current",
    })
    # A deposit can hold several commodities, written as one comma-separated
    # text field, e.g. "Gold, Copper (Silver)". A text list inside one cell
    # cannot be joined in SQL, so we split it into one row per commodity.
    # Geoscience Australia puts minor commodities in brackets; we record that.
    # The FIRST commodity listed is treated as the deposit's main one.
    listed = (f.get("COMMODITY_NAMES") or "")
    in_brackets = False
    position = 0
    for piece in listed.split(","):
        piece = piece.strip()
        if not piece:
            continue
        if piece.startswith("("):
            in_brackets = True
        clean = piece.strip("() ").strip()
        position += 1
        commodity_rows.append({
            "deposit_id": deposit_id,
            "position": position,           # 1 = listed first = main
            "ga_commodity": clean,
            "is_minor": int(in_brackets),
        })
        if piece.endswith(")"):
            in_brackets = False

deposits = pd.DataFrame(deposit_rows)
dep_comm = pd.DataFrame(commodity_rows)
assert deposits.deposit_id.is_unique, "deposit IDs should be unique"
deposits.to_sql("deposits", con, index=False)
dep_comm.to_sql("deposit_commodities", con, index=False)
print(f"deposits: {len(deposits):,} rows; "
      f"deposit_commodities: {len(dep_comm):,} rows")

# ---------------------------------------------------------------------------
# Table 5: commodity_price_map  (our own lookup, NOT data)
# ---------------------------------------------------------------------------
# Geoscience Australia and the World Bank name commodities differently, so we
# need a lookup that says which price series belongs to which deposit
# commodity. This is a judgement, written down in config/ where you can read
# and change it. It contains names only, no numbers.
cmap = pd.read_csv(ROOT / "config" / "commodity_price_map.csv")
cmap.to_sql("commodity_price_map", con, index=False)

# Safety check: every price series named in the lookup must really exist.
missing = set(cmap.price_series) - set(prices.price_series)
assert not missing, f"lookup names a price series that is not in the file: {missing}"

con.commit()
con.close()
print(f"\nDatabase written to {DB_PATH.relative_to(ROOT)}")
