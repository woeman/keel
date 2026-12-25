"""
common.py - small helpers shared by every step of the pipeline.

Why this file exists: every script needs to know where the project folders are,
and every download must be recorded (where it came from, when, and a fingerprint
of the file) so that no number in the project is ever "typed in".
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

# --- Folder layout ---------------------------------------------------------
# ROOT is the project folder (the parent of src/). Building every path from
# ROOT means the scripts work no matter which folder you run them from.
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"          # files exactly as downloaded. NEVER edited.
INTERIM = ROOT / "data" / "interim"  # tidy tables we build from the raw files
OUTPUT = ROOT / "output"             # charts and result tables
DB_PATH = ROOT / "data" / "mining.sqlite"   # the SQL database
MANIFEST = RAW / "manifest.json"     # the log of every download

# Some government sites refuse requests that do not look like a browser,
# so we send a generic browser-style User-Agent header.
HEADERS = {"User-Agent": "Mozilla/5.0 (research data pipeline; python-requests)"}


def sha256_of(path: Path) -> str:
    """Return the SHA-256 fingerprint of a file.

    If even one byte of the file changes, the fingerprint changes. Recording it
    lets anyone prove later that the raw file is the one we downloaded.
    """
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):  # read 1 MB at a time
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> dict:
    """Read the download log (an empty log if nothing has been downloaded)."""
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text())
    return {}


def save_manifest(manifest: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True))


def download(source_id: str, url: str, filename: str, *, landing_page: str,
             publisher: str, description: str, force: bool = False) -> Path:
    """Download one official file into data/raw/<source_id>/ and log it.

    - If the file is already there, we do NOT download again (so the pipeline
      can be rerun cheaply and the raw file stays the same). Pass force=True
      to fetch a fresh copy.
    - If the download fails we raise an error and stop. We never fall back to
      placeholder data.
    """
    folder = RAW / source_id
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / filename
    manifest = load_manifest()

    if dest.exists() and not force and source_id in manifest:
        print(f"[skip] {source_id}: already downloaded on "
              f"{manifest[source_id]['downloaded_utc']}")
        return dest

    print(f"[get ] {source_id}: {url}")
    resp = requests.get(url, headers=HEADERS, timeout=300, stream=True)
    resp.raise_for_status()  # stop loudly on 403/404/500 etc.
    tmp = dest.with_suffix(dest.suffix + ".part")
    with open(tmp, "wb") as f:
        for chunk in resp.iter_content(1 << 20):
            f.write(chunk)
    tmp.rename(dest)  # only give the file its real name once it is complete

    manifest[source_id] = {
        "url": url,
        "landing_page": landing_page,
        "publisher": publisher,
        "description": description,
        "file": str(dest.relative_to(ROOT)),
        "bytes": dest.stat().st_size,
        "sha256": sha256_of(dest),
        "downloaded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
    }
    save_manifest(manifest)
    print(f"       saved {dest.relative_to(ROOT)} ({dest.stat().st_size:,} bytes)")
    return dest
