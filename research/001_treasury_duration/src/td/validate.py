"""Validação externa (A-VAL): sintético 10Y vs. Damodaran (anual); escada 3M vs. Ken French RF 1M."""
import numpy as np
import pandas as pd

from .load import load_ff_factors
from .paths import RAW, PROC, TABLES


def damodaran():
    df = pd.read_excel(RAW / "damodaran_histretSP.xls", sheet_name="Returns by year", header=None)
    h = df.index[df.iloc[:, 0].astype(str).str.strip() == "Year"][0]
    d = df.iloc[h + 1:, [0, 3, 4]]
    d.columns = ["year", "tbill3m", "tbond10"]
    d = d[pd.to_numeric(d["year"], errors="coerce").notna()].astype(float)
    return d.set_index(d["year"].astype(int)).drop(columns="year")


def main():
    mo = pd.read_parquet(PROC / "layer_b_monthly.parquet")
    mo.index = mo.index + pd.offsets.MonthEnd(0)      # alinha com o calendário do KF
    r10 = mo[("R", "10")].dropna()
    ann10 = (1 + r10).groupby(r10.index.year).prod() - 1
    cash = mo[("CASH", "ladder3m")].dropna()
    ann_c = (1 + cash).groupby(cash.index.year).prod() - 1
    dm = damodaran()
    yrs = [y for y in ann10.index if y in dm.index and (r10.index.year == y).sum() == 12]
    a = pd.DataFrame({"synthetic_10y": ann10.loc[yrs], "damodaran_10y": dm.loc[yrs, "tbond10"]})
    ff = load_ff_factors()
    rf = ff["RF"]
    common = cash.index.intersection(rf.index)
    b = pd.DataFrame({"ladder3m": cash.loc[common], "kf_rf1m": rf.loc[common]})
    yc = [y for y in ann_c.index if y in dm.index and (cash.index.year == y).sum() == 12]
    c = pd.DataFrame({"ladder3m": ann_c.loc[yc], "damodaran_tbill3m": dm.loc[yc, "tbill3m"]})
    out = {
        "10Y annual: years": f"{min(yrs)}-{max(yrs)} (n={len(yrs)})",
        "10Y annual: corr": a.corr().iloc[0, 1],
        "10Y annual: mean diff (synth - damodaran)": (a.iloc[:, 0] - a.iloc[:, 1]).mean(),
        "10Y annual: mean abs diff": (a.iloc[:, 0] - a.iloc[:, 1]).abs().mean(),
        "10Y annual: max abs diff": (a.iloc[:, 0] - a.iloc[:, 1]).abs().max(),
        "cash monthly vs KF RF: months": len(b),
        "cash monthly: corr": b.corr().iloc[0, 1],
        "cash: mean diff ann (ladder3m - rf1m)": (b.iloc[:, 0] - b.iloc[:, 1]).mean() * 12,
        "cash annual vs Damodaran 3M: mean diff": (c.iloc[:, 0] - c.iloc[:, 1]).mean(),
        "cash annual vs Damodaran 3M: corr": c.corr().iloc[0, 1],
    }
    # CFI publicado (Coleman & Ibbotson, Exponential Wealth cap. 7): CAGR total 1981–2025
    # (Exhibit 7.4; o 20Y fica de fora: na GSW só começa em 1981-08)
    cfi = {"1": 0.0484, "2": 0.0534, "3": 0.0587, "5": 0.0660, "7": 0.0692, "10": 0.0756}
    for m, v in cfi.items():
        r = mo[("R", m)].loc["1981-01":"2025-12"]
        assert r.notna().all() and len(r) == 540
        g = (1 + r).prod() ** (12 / len(r)) - 1
        out[f"CFI {m}Y CAGR 1981-2025: synth / published / diff"] = f"{g:.4f} / {v:.4f} / {g - v:+.4f}"
    pd.Series(out).to_csv(TABLES / "validation_external.csv", header=["value"])
    a.to_csv(TABLES / "validation_10y_vs_damodaran.csv", float_format="%.6f")
    for k, v in out.items():
        print(f"{k:45s} {v}")
    worst = (a.iloc[:, 0] - a.iloc[:, 1]).abs().sort_values(ascending=False).head(5)
    print("largest annual gaps:\n", a.loc[worst.index].round(4))


if __name__ == "__main__":
    main()
