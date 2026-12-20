"""Fontes adicionais (fase de diversificação/regimes): CPI-U (BLS API v1, sem chave).
Acrescenta linhas ao manifesto sem rebaixar as fontes já registradas.
Uso: python -m td.download_extra   (a partir de src/)"""
import csv
import datetime as dt
import json
import urllib.request

from .download import sha256
from .paths import RAW, MANIFEST

BLS = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
SERIES = "CUUR0000SA0"   # CPI-U, all items, US city average, NSA, 1982-84=100


def fetch_cpi(first=1947, last=2026):
    data = []
    for y0 in range(first, last + 1, 10):
        y1 = min(y0 + 9, last)
        body = json.dumps({"seriesid": [SERIES], "startyear": str(y0), "endyear": str(y1)}).encode()
        req = urllib.request.Request(BLS, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            js = json.load(r)
        if js.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError(js.get("message"))
        data += js["Results"]["series"][0]["data"]
    dest = RAW / "bls_cpiu_nsa.json"
    with open(dest, "w") as f:
        json.dump({"series": SERIES, "data": data}, f)
    return dest


def main():
    dest = fetch_cpi()
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = {"source": "BLS CPI-U NSA (CUUR0000SA0), API v1", "url": BLS, "file": f"data/raw/{dest.name}",
           "downloaded_utc": now, "bytes": dest.stat().st_size, "sha256": sha256(dest),
           "license": "US Government work; public domain"}
    with open(MANIFEST) as f:
        rows = [r for r in csv.DictReader(f) if r["file"] != row["file"]]
    rows.append(row)
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerows(rows)
    print("ok", dest, dest.stat().st_size)


if __name__ == "__main__":
    main()
