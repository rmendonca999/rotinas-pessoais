"""Baixa as fontes públicas e registra o manifesto (SHA-256, data, licença).

Uso: python -m td.download   (a partir de src/)
Os arquivos brutos ficam em data/raw/ (fora do Git); o manifesto é versionado.
"""
import csv
import datetime as dt
import hashlib
import urllib.request

from .paths import RAW, MANIFEST

UA = {"User-Agent": "Mozilla/5.0 (research-client)"}

SOURCES = [
    # nome, url, arquivo, nota de licença
    ("GSW nominal yield curve (Fed, feds200628)",
     "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv",
     "gsw_feds200628.csv", "US Government work; public domain"),
    ("Kim-Wright term premium (Fed, feds200533)",
     "https://www.federalreserve.gov/data/yield-curve-tables/feds200533.csv",
     "kw_feds200533.csv", "US Government work; public domain"),
    ("Fed H.15 full package (SDMX XML)",
     "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&filetype=zip",
     "h15_package.zip", "US Government work; public domain"),
    ("ACM term premium (NY Fed)",
     "https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xls",
     "acm_term_premium.xls", "NY Fed terms of use; cite source"),
    ("Ken French Data Library - F-F Research Data Factors (monthly)",
     "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip",
     "ff_factors_monthly.zip", "Free for research use with citation"),
    ("Damodaran - historical returns (annual)",
     "https://pages.stern.nyu.edu/~adamodar/pc/datasets/histretSP.xls",
     "damodaran_histretSP.xls", "Free for research use with citation"),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    rows = []
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for name, url, fname, lic in SOURCES:
        dest = RAW / fname
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
        rows.append({"source": name, "url": url, "file": f"data/raw/{fname}",
                     "downloaded_utc": now, "bytes": dest.stat().st_size,
                     "sha256": sha256(dest), "license": lic})
        print(f"ok  {fname}  {dest.stat().st_size:>10,d} bytes")
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"manifest -> {MANIFEST}")


if __name__ == "__main__":
    main()
