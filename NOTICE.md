# Other people's work in this repository

This covers material that came from somewhere else. It is not a licence for Keel itself, and none has been chosen.

## Data

**Census data.** Australian Bureau of Statistics, Census of Population and Housing, community profiles by Commonwealth Electoral Division, 2001, 2006, 2011, 2016 and 2021, and small-area counts. © Commonwealth of Australia. Read through the R package [eechidna](https://github.com/ropenscilabs/eechidna), commit `8d771b33126c`, copied 24 December 2026. The tables here are cut down, combined and recalculated. Files: `data/census_ced_long.csv`, `data/cd2006_dots.csv`, `data/crosswalk.csv`, `data/panel.csv`, `data/towns.csv`, `data/before.json`, `study.json`, `map.json`.

**Electorate boundaries.** © Commonwealth of Australia (Australian Electoral Commission). Read through eechidna and used to match places between censuses and to draw the outline of Australia. The Australian Electoral Commission has not evaluated the data as altered and incorporated within Keel, and therefore gives no warranty regarding its accuracy, completeness, currency or suitability for any particular purpose.

eechidna is licensed under the GNU General Public License, version 2 or later. Where that licence covers the files listed above, they are passed on under it. The text is in `licences/GPL-2.txt`. The raw census and boundary files are not copied here: get them from eechidna.

**Football results.** League tables worked out from match results in [engsoccerdata](https://github.com/jalapic/engsoccerdata) by James Curley, commit `872c5c354161`, copied 24 December 2026. Licensed under the GNU General Public License, version 2 or later, and passed on under it. The 2022/23 season is missing. Files: `data/pl_tables.csv`, and the league positions in `figures.json`.

**Mineral deposits.** Geoscience Australia, Mineral Deposits and Mineral Resources web service, © Commonwealth of Australia (Geoscience Australia), licensed under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Downloaded 24 December 2026. Changed: fields removed, positions rounded, minerals grouped. File: `deposits.json`.

**Mineral prices.** World Bank, Commodity Price Data (The Pink Sheet), updated 2 December 2026. Only yearly averages and before-and-after comparisons worked out from it are here. File: `mining.json`.

**Export price index.** Source: Reserve Bank of Australia 2026, statistical table I2, published 18 December 2026. The RBA does not endorse this project. File: `mining.json`.

**Other charts.** Published figures, each listed with its source in `library.json`.

## Code and artwork

**Skulpt 1.2.0** runs Python in the page. © 2009-2016 Scott Graham and contributors. Licence in `licences/skulpt-LICENSE.txt`. Files: `skulpt.min.js`, `skulpt-stdlib.js`.

**The orb** (`orb-engine.js`, `art/glass.jpg`) comes from Will's own app, Gaffa.

Fonts, the PDF maker (jsPDF) and a backup Python (Pyodide) are loaded from their own hosts when needed and are not copied here.
