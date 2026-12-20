"""Custos observados de rolagem (Databento bbo-1m nas janelas FPD−15…FPD−2).

Para cada janela e dia útil: meio spread mediano (bid/ask a cada minuto, 14:00–19:00 UTC, período
líquido antes do settlement) do contrato vincendo, do seguinte e do calendar spread.
Custo observado de uma rolagem A2 via spread = meio spread do calendar spread no dia A2 + taxas (§8.4).
Saídas: outputs/tables/roll_costs_observed.csv (agregados por rolagem, em pontos e ticks; sem cotações).
"""
import io

import numpy as np
import pandas as pd
import zstandard

from .futures_bbo import OUT, windows
from .futures_series import FEE, HS_SPR, load as load_fut
from .paths import PROC, TABLES


def read(f):
    with open(f, "rb") as h:
        d = pd.read_csv(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(h)),
                        usecols=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
    d["t"] = pd.to_datetime(d.ts_recv.str[:19])
    d = d[(d.t.dt.hour >= 14) & (d.t.dt.hour < 19)]
    d = d[(d.bid_px_00 > -1e9) & (d.ask_px_00 < 1e9) & (d.ask_px_00 > d.bid_px_00)]
    d["hs"] = (d.ask_px_00 - d.bid_px_00) / 2
    d["date"] = d.t.dt.normalize()
    return d.groupby(["date", "symbol"]).hs.median().unstack()


def main():
    W = windows()
    df, cal, bd = load_fut()
    tick = cal.set_index("raw_symbol").tick.groupby(level=0).first()
    face = cal.set_index("raw_symbol").face.groupby(level=0).first()
    st = df.set_index(["raw_symbol", "date"]).settle
    rows = []
    for w in W.itertuples():
        f = OUT / f"{w.product}_{w.FPD:%Y%m%d}.csv.zst"
        if not f.exists():
            continue
        hs = read(f)
        k = bd.get_loc(w.FPD)
        for lag in (10, 5, 3):
            day = bd[k - lag]
            if day not in hs.index:
                continue
            tk = tick[w.front]
            s_hs = hs.at[day, w.spread] if w.spread in hs.columns else np.nan
            f_hs = hs.at[day, w.front] if w.front in hs.columns else np.nan
            n_hs = hs.at[day, w.next] if w.next in hs.columns else np.nan
            px = st.get((w.front, day), np.nan)
            notional = px * face[w.front] / 100
            cost_spread = (s_hs * face[w.front] / 100 + 2 * FEE) / notional if np.isfinite(s_hs) else np.nan
            cost_legs = ((f_hs + n_hs) * face[w.front] / 100 + 2 * FEE) / notional
            rows.append({"product": w.product, "FPD": w.FPD.date(), "rule_day": f"FPD-{lag}", "date": day.date(),
                         "spread_hs_ticks": s_hs / tk, "front_hs_ticks": f_hs / tk, "next_hs_ticks": n_hs / tk,
                         "cost_spread_bp_notional": cost_spread * 1e4, "cost_legs_bp_notional": cost_legs * 1e4,
                         "prereg_spread_bp_notional": (HS_SPR * tk * face[w.front] / 100 + 2 * FEE) / notional * 1e4})
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "roll_costs_observed.csv", index=False, float_format="%.4f")
    a2 = out[out.rule_day == "FPD-5"]
    summ = a2.groupby("product").agg(n=("FPD", "size"), spread_hs_ticks_med=("spread_hs_ticks", "median"),
                                     front_hs_ticks_med=("front_hs_ticks", "median"),
                                     next_hs_ticks_med=("next_hs_ticks", "median"),
                                     cost_spread_bp=("cost_spread_bp_notional", "mean"),
                                     cost_legs_bp=("cost_legs_bp_notional", "mean"),
                                     prereg_bp=("prereg_spread_bp_notional", "mean"))
    summ["cost_spread_bp_yr"] = summ.cost_spread_bp * 4
    summ["prereg_bp_yr"] = summ.prereg_bp * 4
    summ.to_csv(TABLES / "roll_costs_observed_summary.csv", float_format="%.4f")
    by_lag = out.groupby(["product", "rule_day"]).spread_hs_ticks.median().unstack()
    by_lag.to_csv(TABLES / "roll_costs_by_day.csv", float_format="%.4f")
    pd.set_option("display.width", 220)
    print(summ.round(3).to_string()); print(by_lag.round(3).to_string())


if __name__ == "__main__":
    main()
