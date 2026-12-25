# Mining boom and schooling: the data pipeline, step by step

Written 24 December 2026. Everything here was run on that day.

## The question

During the 2003 to 2011 mining boom, did young people in areas more exposed to it
leave general study for work or a trade more than similar young people in less
exposed areas of the same state?

"Exposed" means: minerals known locally before the boom, times how much the world
price of each mineral rose.

## Where things stand

| Part | Status |
|---|---|
| World commodity prices (World Bank) | **Done.** Downloaded, in the database |
| Australia's export price index (RBA) | **Done.** Downloaded, in the database |
| Mineral deposits and their locations (Geoscience Australia) | **Done, with a limit.** It is today's list, not the pre-2003 list |
| Price shock for each mineral | **Done** |
| Exposure for each deposit | **Done, provisional** for the reason above |
| Four charts | **Done** |
| Census schooling by small area, 2001, 2006, 2011 | **Blocked.** The ABS website is offline until 9am on 4 January 2027 |
| Small-area boundaries, to place deposits in areas | **Blocked.** Same reason |
| Exposure for each area | **Planned.** Needs the boundaries |
| The main comparison (difference-in-differences) | **Planned.** Needs the census tables |
| Follow-up on income, wealth, health and qualifications by 2021 | **Planned.** Needs restricted survey data that requires an application |

So there is **no result on the thesis question yet**. No census number has been
used, estimated or filled in. The earlier first pass on 46 regional places was not
used either.

## The golden rule of this project

Every number comes from a file downloaded from its official publisher. The file is
kept untouched in `data/raw/`. The web address, the date, the size and a
fingerprint of each file are logged in `data/raw/manifest.json`. If a file cannot
be downloaded, the step stops and says so.

There is exactly one hand-written lookup, `config/commodity_price_map.csv`. It
holds names only, no numbers. It says which price series goes with which mineral.

## How to run it

```
pip install -r requirements.txt
bash run_all.sh
```

This runs the four steps in order. It is safe to rerun: files already downloaded
are skipped, and the database is rebuilt from the raw files each time.

## The folders

```
config/    the one hand-written lookup
data/raw/  files exactly as downloaded, plus manifest.json
data/      mining.sqlite, the SQL database
sql/       the three SQL queries
src/       the four Python steps and a helper
output/    charts (PNG) and tables (CSV)
```

## Step 1: download (`src/01_download.py`)

**What it does.** Fetches three files and logs each one.

| File | Publisher | What it is |
|---|---|---|
| `CMO-Historical-Data-Monthly.xlsx` | World Bank | Monthly world prices since 1960, the "Pink Sheet" |
| `i02hist.xlsx` | Reserve Bank of Australia | Table I2, the Index of Commodity Prices |
| `ama_MineralDeposits.gml` | Geoscience Australia | One record per deposit: name, location, minerals |

**Why it is its own step.** It is the only door through which data enters. To audit
the project you check this step and the manifest, nothing else.

**What to notice in the code.** The helper `download()` in `src/common.py` saves
to a temporary name first and renames at the end. That way a half-finished
download can never be mistaken for a real file.

**The ABS check.** The step ends by asking the ABS website for its census page. On
24 December it answered with its own notice that the site is offline until
4 January 2027. The script prints that and stops there.

## Step 2: build the database (`src/02_build_database.py`)

**What it does.** Reshapes each raw file into a tidy table and stores it in
`data/mining.sqlite`.

"Tidy" means one row per observation. The World Bank sheet is wide: one row per
month and one column per commodity. A database wants it long: one row per
commodity per month. Most of this script is that reshaping.

| Table | Rows | One row is |
|---|---|---|
| `sources` | 3 | one downloaded file, with its web address and date |
| `prices_monthly` | 50,587 | one commodity in one month |
| `rba_commodity_index` | 9,306 | one RBA index series in one month |
| `deposits` | 4,314 | one deposit |
| `deposit_commodities` | 7,979 | one mineral in one deposit |
| `commodity_price_map` | 13 | one mineral name and its price series |

**Why two deposit tables.** Geoscience Australia writes a deposit's minerals as one
piece of text, such as "Gold, Copper". SQL cannot join on a list inside a cell. So
the list is split into one row per mineral. The first mineral listed is treated as
the main one. That is a working choice.

**Missing prices.** Where the World Bank has no price it writes "…". Those cells
are skipped. They are never filled in.

## Step 3: price shock and exposure (`src/03_exposure.py` and `sql/`)

The logic lives in three SQL files so each can be read on its own.

### `sql/01_price_shock.sql`

For each commodity:

- average price over the 36 months of 2000 to 2002 ("before")
- average price over the 108 months of 2003 to 2011 ("boom")
- shock = natural log of boom divided by before

A log shock of 0.69 means the price doubled. Prices are in US dollars and are not
adjusted for inflation. That is fine here because inflation lifts every commodity
equally, and only the gaps between commodities matter.

What came out, for the minerals in the lookup:

| Price series | Before | Boom | Boom ÷ before |
|---|---|---|---|
| Lead | 460.89 | 1,623.00 | 3.52 |
| Copper | 1,650.44 | 5,625.89 | 3.41 |
| Iron ore | 29.37 | 97.43 | 3.32 |
| Silver | 4.65 | 14.31 | 3.08 |
| Tin | 4,660.31 | 13,627.64 | 2.92 |
| Nickel | 7,118.06 | 20,018.39 | 2.81 |
| Gold | 286.61 | 795.25 | 2.77 |
| Thermal coal (Australian) | 27.97 | 73.44 | 2.63 |
| Zinc | 930.92 | 1,962.07 | 2.11 |
| Aluminium | 1,447.56 | 2,118.35 | 1.46 |

These are copied from the run log, and the full table is in
`output/tables/price_shock.csv`.

### `sql/02_deposit_exposure.sql`

Joins each deposit to its main mineral, then to that mineral's price series, then
to the shock. It uses LEFT JOIN, which keeps a deposit even when nothing matches.
That lets us count what is left out.

- 3,517 deposits got a price. 797 did not.
- The biggest unmatched groups are ilmenite (88), uranium (88), brown coal (72),
  zircon (60) and manganese (59). The World Bank file has no price for them.
- 479 black coal deposits are matched to the thermal coal price only. The file has
  no steelmaking coal price, so the two coals cannot be told apart yet.
- 41 bauxite deposits use the aluminium metal price as a stand-in.

### `sql/03_summaries.sql`

Builds small tables for the charts, including deposits by state. In today's list,
233 of the 347 iron ore deposits are in Western Australia, and 281 of the 479
black coal deposits are in Queensland with 153 in New South Wales.

## Step 4: charts (`src/04_charts.py`)

Four PNG files in `output/charts/`, all drawn from database tables.

1. World prices of iron ore, thermal coal, copper and gold, with 2000 to 2002 set to 100.
2. The price multiple for each mineral.
3. A dot map of the deposits. There is no coastline because the boundary files are not downloaded yet.
4. The RBA's commodity price index.

## The limits you need to know about

1. **The deposit list is today's.** It includes deposits found during and after the
   boom. High prices cause exploration, so those deposits are partly a result of
   the boom, not a cause. The thesis needs the list as it stood before 2003.
   Geoscience Australia's database has a release frozen at October 2000, but it
   has no public download and would have to be requested from them.
2. **Deposits are counted, not sized.** A giant mine and a small prospect count the
   same. The public layer has no size field.
3. **No steelmaking coal price.** This matters because the lead sub-question
   compares the two coals. The Industry Department publishes coal prices, but its
   site did not answer on 24 December.
4. **Every price rose a lot.** The multiples run from 1.5 to 3.5, and most sit
   between 2.6 and 3.5. So the differences between minerals are modest. Much of
   the variation in exposure will come from where deposits are, not from which
   mineral they hold.

## What is planned next (not done)

When the ABS website returns:

1. Download the 2011 Census Time Series Profile for small areas (SA2). It reports
   2001, 2006 and 2011 on the same boundaries. Check first whether it counts people
   where they usually live or where they were on census night.
2. Download the SA2 boundary file and place each deposit in its area.
3. Add up exposure by area.
4. Run the comparison: change in schooling from 2001 to 2011, in more exposed
   areas against less exposed areas, within the same state.

Limits already known for that step: there is only one census before the boom with
Year 12 completion (2001), so the "were they on the same path beforehand" check is
weak. Western Australia, Queensland and New South Wales each changed their school
leaving age during the period, which is why the comparison stays within states.

The follow-up to 2021 needs HILDA, the linked census or PLIDA. All need an
application.

## Sources

- World Bank, Commodity Price Data (The Pink Sheet), monthly file, updated 2 December 2026. https://www.worldbank.org/en/research/commodity-markets
- Reserve Bank of Australia, Statistical Table I2, published 18 December 2026. https://www.rba.gov.au/statistics/tables/
- Geoscience Australia, Mineral Deposits and Mineral Resources web service, layer `ama:MineralDeposits`. https://ecat.ga.gov.au/geonetwork/srv/api/records/fc230a09-cc25-4c12-8e65-1caba92401c0

All three were downloaded on 24 December 2026 (UTC). Exact addresses, times and
file fingerprints are in `data/raw/manifest.json`.
