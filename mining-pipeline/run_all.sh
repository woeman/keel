#!/usr/bin/env bash
# Run the whole pipeline from the raw downloads to the charts.
# Usage:  bash run_all.sh
set -e                      # stop at the first error instead of carrying on
cd "$(dirname "$0")/src"    # the scripts import common.py from this folder
python3 01_download.py
python3 02_build_database.py
python3 03_exposure.py
python3 04_charts.py
