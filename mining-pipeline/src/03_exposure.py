"""
Step 3 - run the SQL that builds the price shock and the deposit exposure.

What this step does
-------------------
Runs the three files in sql/ against the database, in order, then saves the
resulting tables as CSV files in output/tables/ so you can open them in Excel.

Why keep the logic in .sql files?
---------------------------------
So you can read each query on its own, paste it into any SQL tool, and change
one choice (for example the boom years) in one place.

Run it with:   python src/03_exposure.py
"""
import sqlite3

import pandas as pd

from common import DB_PATH, OUTPUT, ROOT

con = sqlite3.connect(DB_PATH)

for sql_file in sorted((ROOT / "sql").glob("*.sql")):
    print(f"running {sql_file.name}")
    con.executescript(sql_file.read_text())   # run every statement in the file
con.commit()

tables_dir = OUTPUT / "tables"
tables_dir.mkdir(parents=True, exist_ok=True)
for table in ["price_shock", "deposit_exposure", "summary_match_coverage",
              "summary_state_commodity", "prices_yearly_indexed"]:
    df = pd.read_sql(f"SELECT * FROM {table}", con)
    df.to_csv(tables_dir / f"{table}.csv", index=False)
    print(f"  {table}: {len(df):,} rows")

# --- Print the headline tables so the run log shows what was found ---------
print("\nPrice shock for the series used by the deposit lookup:")
print(pd.read_sql("""
    SELECT s.price_series,
           ROUND(s.avg_price_before, 2) AS before_2000_02,
           ROUND(s.avg_price_boom, 2)   AS boom_2003_11,
           ROUND(s.price_ratio, 2)      AS ratio,
           ROUND(s.price_shock, 3)      AS log_shock
    FROM price_shock AS s
    WHERE s.price_series IN (SELECT price_series FROM commodity_price_map)
    ORDER BY s.price_shock DESC
""", con).to_string(index=False))

print("\nHow many deposits have a matched price?")
print(pd.read_sql("""
    SELECT CASE WHEN price_shock IS NULL THEN 'no price matched'
                ELSE 'price matched' END AS status,
           COUNT(*) AS deposits
    FROM deposit_exposure GROUP BY 1
""", con).to_string(index=False))
con.close()
