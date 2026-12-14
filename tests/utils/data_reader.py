import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "test_data"


def load_config():
    with open(DATA_DIR / "config.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_csv(filename):
    with open(DATA_DIR / filename, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
