# Keel

Keel is Will's economics research portfolio: 34 questions, each big enough to be a thesis, on schooling, housing, credit, insurance, markets, football and pressure. Every question has a theory, the people who thought of it first, data that exists, a test, and the snag most likely to sink it.

One question has been worked on real census data: did the 2000s mining boom pull young people out of school? It has since grown into a longer thesis plan. That fuller test has not been run.

## Open it

The page is plain HTML, CSS and JavaScript with no build step. It loads its data as separate files, so it needs a small web server:

```
git clone https://github.com/woeman/keel.git
cd keel
python3 -m http.server 8000
```

Then open http://localhost:8000.

Anything typed into the page is saved in that browser only.

`keel-a5-sheets.pdf` has one A5 sheet for each question.

## Put it on a phone

Open the page on the phone and tap **Put Keel on your phone** at the bottom. `sw.js` saves a copy so it opens without a connection. The network always comes first, so a new version shows the next time Keel is opened. What you type stays in the browser's own storage, and `sw.js` never touches it.

- `node --test tests/sw.test.mjs` checks the saved copy. A file that a page loads later, not from `index.html`, has to be added to `LATER` in `sw.js`.
- `python3 tools/icons.py picture.png` makes every icon size from one square picture.

## What the worked study found

It covers 46 regional places in the censuses of 2006, 2011, 2016 and 2021. For each extra percentage point of workers in mining in 2006, compared with other regional places in the same state and census:

| Change since 2006 | 2011 | 2016 | 2021 |
|---|---|---|---|
| Finished Year 12, ages 20 to 24 | -0.03 (0.07) | -0.10 (0.15) | +0.11 (0.14) |
| Studying full time, ages 15 to 24 | +0.03 (0.09) | +0.17 (0.11) | +0.23 (0.12) |
| Young workers' jobs in mining | +0.15 (0.02) | -0.18 (0.03) | -0.16 (0.04) |

The figures are percentage points, with standard errors in brackets. There is no sign that mining pulled young people out of Year 12 or full-time study. The ranges are wide, so a small effect could still be there.

The first run said full-time study fell. It had divided by the wrong count: from 2011 the ABS schooling table leaves out people still at school, while the 2006 table counts everyone. The wrong version is kept in `python/08_export.py` as `BROKEN`, because the page teaches from it.

## Run the Python

The main estimate and its checks run on the tables in `data/`:

```
pip install pandas numpy xlrd
cd data
python3 ../python/04_did.py
python3 ../python/05_checks.py
```

To rebuild everything from the census files, get a copy of [eechidna](https://github.com/ropenscilabs/eechidna) (about 900 MB; commit `8d771b33126c` was used) and run the steps in order from one working folder:

```
pip install pandas numpy scipy xlrd openpyxl shapely rdata
mkdir work && cp python/*.py data/pl_tables.csv work/ && cd work
E=/path/to/eechidna
python3 01_extract.py $E/data-raw census_ced_long.csv
python3 02_crosswalk.py $E
python3 03_panel.py
python3 04_did.py
python3 05_checks.py
python3 06_before2006.py $E
python3 07_towns.py $E
python3 08_export.py $E ..
python3 09_figures.py ..
```

The last two steps rewrite the page's own data files.

`mining-pipeline/` is separate. It downloads mineral prices and deposits for the thesis plan and builds a small SQL database. Its `WALKTHROUGH.md` explains each step.

## Folders

| Path | What it holds |
|---|---|
| `index.html`, `*.js`, `*.json`, `keel.css`, `art/` | The page |
| `data/` | The tables the Python makes |
| `python/` | The worked study, steps 01 to 09 |
| `mining-pipeline/` | Prices, deposits and SQL for the thesis plan |
| `licences/` | Licence texts for other people's work |

## How far to trust it

- Keel was made with an AI, Claude. The questions came out of a conversation between Will and Claude, and about half began as Will's own ideas. Claude looked up the sources, wrote the explanations and the Python, and built the page. Will has not yet checked all of it.
- Some sources and figures are **not confirmed**. Each one carries a mark where it is used, and the page's About screen lists them. Most sources were read as a summary or a publisher's page, so read the original before quoting it.
- The census tables came through eechidna and were not compared with the ABS originals.
- The deposit list is today's, not the list as it stood before the boom.
- Economists named here are cited for their published work. None of them has had any part in this project.

## Sources and licences

See [NOTICE.md](NOTICE.md) for where the data and borrowed code came from and the terms they carry. The raw census files are not included here. No licence has been chosen for Will's own work.
