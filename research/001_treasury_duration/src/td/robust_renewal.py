"""Robustez pré-registrada B-REN (protocolo §6.2): renovação mensal/trimestral/semestral/anual,
bruto e líquido de custos (§6.3). Saída: outputs/tables/robust_renewal.csv"""
import pandas as pd

from . import stats, synthetic
from .build_layer_b import CUTOFF
from .load import load_gsw
from .paths import PROC, TABLES

MATS = [2, 5, 10, 20, 30]
FREQ = {"M": 1, "Q": 3, "S": 6, "A": 12}


def hs_fn(d):
    return 3.0 if d.year <= 1979 else (1.0 if d.year <= 1999 else 0.25)


def main():
    gsw = load_gsw()
    me = synthetic.month_end_dates(gsw)
    me = me[me <= pd.Timestamp(CUTOFF)]
    mo = pd.read_parquet(PROC / "layer_b_monthly.parquet")
    cash = mo[("CASH", "ladder3m")]
    rows = []
    for m in MATS:
        for code, k in FREQ.items():
            r = synthetic.renewal_returns(gsw, m, k, me, cash, hs_fn)
            for kind in ("gross", "net"):
                x = r["R"] - (r["COST"] if kind == "net" else 0) - cash.reindex(r.index)
                x = x.dropna()
                t = stats.mean_test(x.values)
                rows.append({"mat": m, "renewal": code, "kind": kind, "start": x.index[0].strftime("%Y-%m"),
                             "n": len(x), "xr_ann": x.mean() * 12, "cost_ann": r["COST"].mean() * 12,
                             "sharpe": stats.sharpe(x.values), "t": t["t"], "p_one": t["p"],
                             "D_avg": r["D"].mean()})
            print(m, code, "done", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "robust_renewal.csv", index=False, float_format="%.6g")
    print(out.to_string())


if __name__ == "__main__":
    main()
