"""Paths, source and analysis parameters."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
REPORTS = ROOT / "reports"

SOURCE_URL = "https://raw.githubusercontent.com/foorilla/ai-jobs-net-salaries/main/salaries.csv"
RAW_FILE = DATA_RAW / "salaries.csv"
SOURCE_NAME = "aijobs.net salary index (CC0)"

YEARS = (2022, 2025)            # earlier years have < 250 rows each
MIN_GROUP = 200                 # min rows for a group to be shown
LEVELS = {"EN": "Entry", "MI": "Mid", "SE": "Senior", "EX": "Executive"}
REMOTE = {0: "On-site", 50: "Hybrid", 100: "Remote"}

for p in (DATA_RAW, DATA_PROCESSED, FIGURES):
    p.mkdir(parents=True, exist_ok=True)
