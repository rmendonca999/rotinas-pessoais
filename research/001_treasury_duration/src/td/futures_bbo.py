"""Bid-ask (bbo-1m) só nas janelas de rolagem: de FPD−15 a FPD−2 dias úteis (cobre todas as regras
da §8.3), para o contrato vincendo, o seguinte e o calendar spread entre eles.
Uso: python -m td.futures_bbo quote | download"""
import json
import sys
import time
import urllib.parse
import urllib.request

import pandas as pd

from .paths import PROC, RAW

API = "https://hist.databento.com/v0/"
OUT = RAW / "databento" / "bbo1m_roll_windows"


def windows():
    cal = pd.read_parquet(PROC / "fut_calendar.parquet").sort_values(["product", "expiration"])
    zn = pd.read_parquet(PROC / "fut_daily.parquet")
    bd = pd.DatetimeIndex(sorted(zn.loc[(zn["product"] == "ZN") & zn.settle.notna(), "date"].unique()))
    rows = []
    for p, g in cal.groupby("product"):
        g = g.reset_index(drop=True)
        for i in range(len(g) - 1):
            c, n = g.iloc[i], g.iloc[i + 1]
            k = bd.get_loc(c.FPD)
            start, end = bd[k - 15], bd[k - 2]
            rows.append({"product": p, "front": c.raw_symbol, "next": n.raw_symbol,
                         "spread": f"{c.raw_symbol}-{n.raw_symbol}", "FPD": c.FPD,
                         "start": start.strftime("%Y-%m-%d"),
                         "end": (end + pd.Timedelta(days=1)).strftime("%Y-%m-%d")})
    return pd.DataFrame(rows)


def _post(endpoint, params, raw=False):
    data = urllib.parse.urlencode(params).encode()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(API + endpoint, data=data), timeout=600) as r:
                return r.read() if raw else json.load(r)
        except Exception as e:
            if k == 3:
                raise
            time.sleep(2 ** k)


def params(w, **extra):
    return {"dataset": "GLBX.MDP3", "symbols": f"{w.front},{w.next},{w.spread}", "stype_in": "raw_symbol",
            "schema": "bbo-1m", "start": w.start, "end": w.end, **extra}


def main(mode):
    W = windows()
    if mode == "quote":
        W["cost"] = [_post("metadata.get_cost", params(w)) for w in W.itertuples()]
        print(W.groupby("product").cost.agg(["count", "sum"]).round(2)); print("TOTAL US$", round(W.cost.sum(), 2))
        W.to_csv(PROC / "bbo_windows_quote.csv", index=False)
    elif mode == "download":
        from concurrent.futures import ThreadPoolExecutor
        OUT.mkdir(parents=True, exist_ok=True)
        for tmp in OUT.glob("*.part"):
            tmp.unlink()

        def get(w):
            f = OUT / f"{w.product}_{w.FPD:%Y%m%d}.csv.zst"
            if f.exists() and f.stat().st_size > 0:
                return 0
            b = _post("timeseries.get_range", params(w, encoding="csv", compression="zstd", pretty_px="true",
                                                    pretty_ts="true", map_symbols="true"), raw=True)
            tmp = f.with_suffix(".part"); tmp.write_bytes(b); tmp.rename(f)
            return 1
        with ThreadPoolExecutor(4) as ex:
            n = sum(ex.map(get, list(W.itertuples())))
        print("ok", n, "novos;", len(list(OUT.glob("*.zst"))), "arquivos")


if __name__ == "__main__":
    main(sys.argv[1])
