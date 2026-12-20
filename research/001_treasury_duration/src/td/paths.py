from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # research/001_treasury_duration
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
CONFIGS = ROOT / "configs"
TABLES = ROOT / "outputs" / "tables"
CHARTS = ROOT / "outputs" / "charts"
MANIFEST = ROOT / "data" / "manifest.csv"

for _p in (RAW, PROC, TABLES, CHARTS):
    _p.mkdir(parents=True, exist_ok=True)
