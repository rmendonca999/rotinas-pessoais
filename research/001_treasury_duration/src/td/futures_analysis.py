"""Camada C — métricas de implementação (§7, §8.5, §8.6, H6, E2-implementação) e aderência ao sintético.

Saídas (outputs/tables/, só agregados; nenhuma série de preço licenciada):
  fut_summary.csv          E[XR], vol, Sharpe, MDD por contrato (A2 líquido) no total e por bloco
  fut_duration.csv         duration efetiva (regressão semanal no yield GSW) por contrato e ano
  fut_vs_synthetic.csv     XR mensal do futuro vs. sintético GSW com a mesma duration [EXPLORATÓRIO; não é H8]
  fut_capacity.csv         contratos para o DV01-alvo vs. 2% do OI e 5% do volume (§8.5)
  h6_rules.csv             família H6: diferenças entre regras, Spearman dev→val, Holm
"""
import numpy as np
import pandas as pd
from scipy import stats as st

from . import stats
from .load import load_gsw
from .futures_series import BLOCKS_C, RULES, load as load_fut
from .paths import PROC, TABLES
from .run_primary import load as load_b

PRODUCTS = ["ZT", "ZF", "ZN", "TN", "ZB", "UB"]
TENOR = {"ZT": "02", "ZF": "05", "ZN": "07", "TN": "10", "ZB": "20", "UB": "30"}
SYN = {"ZT": "2", "ZF": "5", "ZN": "7", "TN": "10", "ZB": "20", "UB": "30"}
NAV = 100e6


def monthly(r):
    return (1 + r).groupby(r.index + pd.offsets.MonthEnd(0)).prod() - 1


def mdd(r):
    w = (1 + r).cumprod()
    return float((w / w.cummax() - 1).min())


def eff_duration(R, gsw):
    """Regressão semanal (quarta→quarta): r_fut = a − D·Δy_GSW(tenor). Por ano civil e total."""
    rows = []
    for p in PRODUCTS:
        r = R[(p, "A2", "gross")].dropna()
        y = gsw[f"SVENY{TENOR[p]}"].reindex(r.index).ffill() / 100
        df = pd.DataFrame({"r": (1 + r).resample("W-WED").prod() - 1, "dy": y.resample("W-WED").last().diff()}).dropna()
        for yr, g in list(df.groupby(df.index.year)) + [("all", df)]:
            if len(g) < 30:
                continue
            b = np.polyfit(g.dy, g.r, 1)
            rows.append({"product": p, "year": str(yr), "D_eff": -b[0], "r2": np.corrcoef(g.dy, g.r)[0, 1] ** 2, "n_weeks": len(g)})
    return pd.DataFrame(rows)


def main():
    R = pd.read_parquet(PROC / "fut_daily_xr.parquet")
    df, cal, bd = load_fut()
    gsw = load_gsw()
    mo, _, cash, XRb, _, _, Db = load_b(0.0)

    # 1) resumo A2 líquido (e bruto)
    rows = []
    for p in PRODUCTS:
        for kind in ("gross", "net"):
            m = monthly(R[(p, "A2", kind)].dropna())
            m = m[m.index <= "2026-11-30"]
            for b, (a, z) in {"full": (None, None), **BLOCKS_C}.items():
                x = m.loc[a:z]
                if len(x) < 24:
                    continue
                t = stats.mean_test(x, "two-sided")
                rows.append({"product": p, "kind": kind, "period": b, "start": x.index[0].strftime("%Y-%m"), "n": len(x),
                             "xr_ann": x.mean() * 12, "vol_ann": x.std() * np.sqrt(12), "sharpe": stats.sharpe(x),
                             "t_hac": t["t"], "mdd": mdd(x)})
    summ = pd.DataFrame(rows)
    summ.to_csv(TABLES / "fut_summary.csv", index=False, float_format="%.5f")

    # 2) duration efetiva
    dur = eff_duration(R, gsw)
    dur.to_csv(TABLES / "fut_duration.csv", index=False, float_format="%.4f")
    Dall = dur[dur.year == "all"].set_index("product").D_eff

    # 3) futuro vs. sintético GSW de mesma duration (exploratório)
    rows = []
    for p in PRODUCTS:
        f = monthly(R[(p, "A2", "net")].dropna())
        s = XRb[SYN[p]]
        dsyn = Db[SYN[p]]
        dy = dur[(dur["product"] == p) & (dur.year != "all")].set_index("year").D_eff
        dmap = pd.Series(f.index.year.map(lambda yy: dy.get(str(yy), Dall[p])), index=f.index)
        idx = f.index.intersection(s.dropna().index)
        idx = idx[idx <= "2026-11-30"]
        scaled = s.loc[idx] * dmap.loc[idx] / dsyn.loc[idx]
        diff = f.loc[idx] - scaled
        t = stats.mean_test(diff, "two-sided")
        rows.append({"product": p, "start": idx[0].strftime("%Y-%m"), "n": len(idx), "fut_xr_ann": f.loc[idx].mean() * 12,
                     "syn_scaled_xr_ann": scaled.mean() * 12, "diff_ann": diff.mean() * 12, "diff_t_hac": t["t"],
                     "tracking_error_ann": diff.std() * np.sqrt(12), "corr": np.corrcoef(f.loc[idx], scaled)[0, 1]})
    fvs = pd.DataFrame(rows)
    ALT = {"ZT": ["1", "2", "3"], "ZF": ["3", "5", "7"], "ZN": ["5", "7", "10"], "TN": ["7", "10", "20"],
           "ZB": ["10", "20", "30"], "UB": ["20", "30"]}
    sens = []
    for p, ms in ALT.items():
        f = monthly(R[(p, "A2", "net")].dropna()); f = f[f.index <= "2026-11-30"]
        dy = dur[(dur["product"] == p) & (dur.year != "all")].set_index("year").D_eff
        De = pd.Series(f.index.year.map(lambda yy: dy.get(str(yy), Dall[p])), index=f.index)
        for m in ms:
            i = f.index.intersection(XRb[m].dropna().index)
            dd = f.loc[i] - XRb[m].loc[i] * De.loc[i] / Db[m].loc[i]
            sens.append({"product": p, "synthetic_tenor": m, "diff_bp_yr": dd.mean() * 12e4,
                         "t_hac": stats.mean_test(dd, "two-sided")["t"]})
    pd.DataFrame(sens).to_csv(TABLES / "fut_vs_synthetic_tenor_sensitivity.csv", index=False, float_format="%.3f")
    fvs.to_csv(TABLES / "fut_vs_synthetic.csv", index=False, float_format="%.5f")

    # 4) capacidade (§8.5): DV01-alvo = NAV × D_mod(10Y GSW) × 1bp por contrato
    L = pd.read_csv(TABLES / "roll_log_rules.csv", parse_dates=["date", "FPD"])
    L = L[L.rule == "A2"]
    D10 = Db["10"].copy(); D10.index = mo.attrs["pricing_dates"]
    rows = []
    d = df.set_index(["instrument_id", "date"])
    for x in L.itertuples():
        c = cal.set_index("instrument_id").loc[x.front_id]
        S = d.settle.get((x.front_id, x.date), np.nan)
        De = dur[(dur["product"] == x.product) & (dur.year == str(x.date.year))].D_eff
        De = float(De.iloc[0]) if len(De) else float(Dall[x.product])
        dv01_c = De * S * c.face / 100 * 1e-4
        d10 = float(D10[:x.date].iloc[-1])
        target = NAV * d10 * 1e-4
        n = target / dv01_c
        oi = df[(df.instrument_id == x.front_id) & (df.date <= x.date)].dropna(subset=["oi_pub"]).oi_pub
        oi = float(oi.iloc[-1]) if len(oi) else np.nan
        k = bd.get_loc(x.FPD)
        win = (df.date >= bd[k - 15]) & (df.date <= bd[k - 2])
        v = df[win & df.instrument_id.isin([x.front_id, x.next_id])].groupby("instrument_id").volume_utc_day.mean().sum() / 2
        # só razões (sem OI/volume absolutos: dados licenciados)
        rows.append({"product": x.product, "date": x.date.date(), "contracts": round(n), "pct_oi": n / oi,
                     "pct_vol": n / v, "flag": bool(n / oi > 0.02 or n / v > 0.05)})
    cap = pd.DataFrame(rows)
    cap.to_csv(TABLES / "fut_capacity.csv", index=False, float_format="%.5f")

    # 5) H6: diferenças entre regras (bruto e líquido), por bloco, em bp/ano por DV01 equivalente a 10Y
    rows, holm_in = [], {}
    for p in PRODUCTS:
        scale = float(Db["10"].loc["2010":].mean()) / Dall[p]
        for kind in ("gross", "net"):
            base = R[(p, "A2", kind)]
            for rule in [r for r in RULES if r != "A2"] + (["D_legs"] if kind == "net" else []):
                diff = (R[(p, rule, kind)] - base).dropna()
                for b, (a, z) in {"full": (None, None), **BLOCKS_C}.items():
                    x = diff.loc[a:z]
                    if len(x) < 250:
                        continue
                    mm = monthly(x)
                    t = stats.mean_test(mm, "two-sided")
                    rows.append({"product": p, "kind": kind, "rule": rule, "period": b,
                                 "diff_bp_yr_10Yeq": mm.mean() * 12 * 1e4 * scale, "t_hac": t["t"], "p_two": t["p"]})
                    if kind == "net" and b == "full":
                        holm_in[f"{p}:{rule}"] = t["p"]
    h6 = pd.DataFrame(rows)
    hh = stats.holm(holm_in)
    h6["p_holm_full_net"] = [hh.get(f"{r.product}:{r.rule}", {}).get("p_holm", np.nan) if (r.kind == "net" and r.period == "full") else np.nan
                             for r in h6.itertuples()]
    # Spearman do ranking por retorno bruto: dev vs. val (por contrato; regras com retorno idêntico empatam)
    sp = []
    for p in PRODUCTS:
        means = {}
        for b in ("dev", "val", "test"):
            a, z = BLOCKS_C[b]
            means[b] = [R[(p, r, "gross")].loc[a:z].mean() for r in RULES]
        if np.isnan(means["dev"]).any():
            continue
        sp.append({"product": p, "spearman_dev_val": st.spearmanr(means["dev"], means["val"])[0],
                   "spearman_val_test": st.spearmanr(means["val"], means["test"])[0]})
    h6.to_csv(TABLES / "h6_rules.csv", index=False, float_format="%.5f")
    pd.DataFrame(sp).to_csv(TABLES / "h6_spearman.csv", index=False, float_format="%.4f")

    pd.set_option("display.width", 250)
    print(summ[summ.kind == "net"].pivot(index="product", columns="period", values=["xr_ann", "sharpe"]).round(3).to_string())
    print(dur[dur.year == "all"].round(2).to_string())
    print(fvs.round(4).to_string())
    print(cap.groupby("product")[["contracts", "pct_oi", "pct_vol"]].agg(["median", "max"]).round(4).to_string(), cap.flag.sum())
    print(h6[(h6.period == "full")].pivot_table(index=["product"], columns=["kind", "rule"], values="diff_bp_yr_10Yeq").round(2).to_string())
    print(h6[(h6.period == "full") & (h6.kind == "net")].p_holm_full_net.min())
    print(pd.DataFrame(sp).round(2).to_string())


if __name__ == "__main__":
    main()
