"""Repeatable synthetic measurements through the existing calculation and CSV writer."""
import csv
from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from solardry import core, export


def readings():
    masses = [110, 105, 101] + [100] * 18
    temps = [35] * 12 + [45] * 9
    for i, mass in enumerate(masses):
        yield {"tray_mass_g": mass, "chamber_temp_c": temps[i],
               "chamber_rh_pct": 50,
               "flat_hot": core.dry_by_flat_curve(masses[:i+1], temps[:i+1])}


def verify(rows):
    assert rows[11]["flat_hot"] == "False"
    assert rows[-2]["flat_hot"] == "False"
    assert rows[-1]["flat_hot"] == "True"


def replay(path):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf8")
    doi = re.search(r"^doi: (10\.5281/zenodo\.\d+)", citation, re.M)[1]
    version = re.search(r"^version: ([\d.]+)", citation, re.M)[1]
    rows = []
    for i, metrics in enumerate(readings()):
        stamp = start + timedelta(minutes=i*10)
        rows.append({"site_id":"SIM", "entity_id":"SIM01", "batch_id":"SIM01",
                     "kit_slug":"solardry", "kit_version":version, "kit_doi":doi,
                     "operator_id":"REPLAY", "quality_flag":"OK", "data_origin":"SYNTHETIC",
                     "timestamp_utc":stamp.strftime("%Y-%m-%dT%H:%M:%SZ"), **metrics})
    columns = [key for key in rows[0] if key not in export.ENVELOPE]
    export.write_export(path, rows, columns)
    with path.open(encoding="utf8", newline="") as stream:
        saved = list(csv.DictReader(stream))
    assert len(saved) == len(rows)
    assert all(row["data_origin"] == "SYNTHETIC" for row in saved)
    assert len({row["timestamp_utc"] for row in saved}) == len(saved)
    verify(saved)
    print(len(saved), "synthetic rows checked after export")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python with assertions enabled")
    replay(Path(sys.argv[1]))
