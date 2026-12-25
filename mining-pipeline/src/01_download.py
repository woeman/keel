"""
Step 1 - download the official files.

What this step does
-------------------
Fetches each raw file from its official publisher, saves it untouched under
data/raw/, and writes a log (data/raw/manifest.json) with the web address,
the date and time, the size and a fingerprint of every file.

Why
---
The project rule is that every number must trace back to a downloaded official
file. Nothing is typed in. This step is the only place where data enters the
project, so it is the only place you need to audit.

Run it with:   python src/01_download.py
Rerunning is safe: files already downloaded are skipped.
"""
import sys

import requests

from common import HEADERS, download

# ---------------------------------------------------------------------------
# Sources that are available now
# ---------------------------------------------------------------------------

# World Bank "Pink Sheet": monthly world prices for each commodity since 1960,
# in US dollars. This gives us one price series per mineral.
download(
    "worldbank_pinksheet_monthly",
    "https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Monthly.xlsx",
    "CMO-Historical-Data-Monthly.xlsx",
    landing_page="https://www.worldbank.org/en/research/commodity-markets",
    publisher="World Bank",
    description="Commodity Price Data (The Pink Sheet), monthly prices",
)

# Reserve Bank of Australia, statistical table I2: the Index of Commodity
# Prices. It weights prices by their share of Australia's exports, so it shows
# when the boom happened from Australia's point of view. Used for a chart only.
download(
    "rba_i2_commodity_prices",
    "https://www.rba.gov.au/statistics/tables/xls/i02hist.xlsx",
    "i02hist.xlsx",
    landing_page="https://www.rba.gov.au/statistics/tables/",
    publisher="Reserve Bank of Australia",
    description="Statistical table I2, Index of Commodity Prices (history)",
)

# Geoscience Australia, "Mines and Mineral Deposits" layer of its mineral
# deposits web service (from the OZMIN database). One record per deposit, with
# its location and the commodities it holds.
# IMPORTANT LIMIT: this is TODAY's list. It includes deposits found during and
# after the boom. The thesis plan needs the list as it stood before 2003
# (the October 2000 release of OZMIN), which has no public download.
GA_WFS = ("https://services.ga.gov.au/gis/earthresource/wfs?service=WFS&version=2.0.0"
          "&request=GetFeature&typeNames=")
download(
    "ga_mineral_deposits_current",
    GA_WFS + "ama:MineralDeposits",
    "ama_MineralDeposits.gml",
    landing_page="https://ecat.ga.gov.au/geonetwork/srv/api/records/"
                 "fc230a09-cc25-4c12-8e65-1caba92401c0",
    publisher="Geoscience Australia",
    description="Mineral Deposits and Mineral Resources WFS, layer "
                "ama:MineralDeposits (current OZMIN extract)",
)

# ---------------------------------------------------------------------------
# Sources that are blocked today
# ---------------------------------------------------------------------------
# The census tables and the small-area boundaries both come from the
# Australian Bureau of Statistics (ABS). On 24 Dec 2026 the ABS website answered
# every request with a notice that it is offline until 9am on 4 January 2027
# (Sydney time). We test for that here and say so plainly. We do NOT use a
# substitute.
ABS_TEST_URL = "https://www.abs.gov.au/census/find-census-data/datapacks"
resp = requests.get(ABS_TEST_URL, headers=HEADERS, timeout=120)
if resp.status_code != 200:
    print(f"\n[blocked] ABS website returned HTTP {resp.status_code}.")
    if "currently unavailable" in resp.text:
        print("          Its own notice says the site is unavailable. The census "
              "and boundary files cannot be downloaded yet.")
    print("          Steps that need census data will stop until this works.")
    sys.exit(0)

print("\n[note] The ABS website is answering again. The census download step "
      "can now be written and tested against the real files.")
