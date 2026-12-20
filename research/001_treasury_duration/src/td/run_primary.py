"""Testes primários P1–P9 e métricas descritivas da Camada B (protocolo §14.2)."""
import json

import numpy as np
import pandas as pd
from arch.bootstrap import StationaryBootstrap

from . import stats
from .load import load_ff_factors
from .paths import PROC, TABLES

REPS = 10000
BLOCKS = {"dev": ("1961-06", "1983-12"), "val": ("1984-01", "2004-12"), "test": ("2005-01", "2026-11")}
MATS = ["1", "2", "3", "5", "7", "10", "20", "30"]


def cash_cost(D, mult=1.0):
    """Custo mensal da renovação (protocolo §6.3): meio spread em yield x (D venda + D compra) ~ 2D."""
    hs = pd.Series(0.25, index=D.index)
    hs[D.index <= "1999-12-31"] = 1.0
    hs[D.index <= "1979-12-31"] = 3.0
    return D.mul(2 * hs * 1e-4 * mult, axis=0)


def load(cost_mult=1.0):
    mo = pd.read_parquet(PROC / "layer_b_monthly.parquet")
    da = pd.read_parquet(PROC / "layer_b_daily_total.parquet")
    pricing = mo.index                          # último dia com curva GSW no mês
    mo = mo.copy()
    mo.index = pricing + pd.offsets.MonthEnd(0)   # rótulo = fim do mês civil (alinha com KF etc.)
    mo.attrs["pricing_dates"] = pricing
    cash = mo[("CASH", "ladder3m")]
    XR_gross = mo["R"].sub(cash, axis=0)[MATS]
    C = mo["RC"].sub(cash, axis=0)[MATS]
    S = XR_gross - C            # surpresa: sempre bruta; custos são linha separada (protocolo §13.1)
    cost = cash_cost(mo["D"][MATS], cost_mult)
    for m in MATS:
        mo[("R", m)] = mo[("R", m)] - cost[m]
    XR = mo["R"].sub(cash, axis=0)[MATS]
    D = mo["D"][MATS]
    return mo, da, cash, XR, C, S, D


def daily_xr(da, cash):
    """XR diário: retorno total diário menos accrual diário do caixa (pro rata por dias corridos)."""
    me = cash.index
    out = []
    prev = None
    for t1 in me:
        if prev is None:
            prev = t1; continue
        blk = da.loc[(da.index > prev) & (da.index <= t1)]
        if len(blk):
            ts = blk.index.to_series()
            gaps = (ts - ts.shift(1).fillna(prev)).dt.total_seconds().values / 86400.0
            c = (1 + cash.loc[t1]) ** (gaps / (t1 - prev).days) - 1
            out.append(blk.sub(c, axis=0))
        prev = t1
    return pd.concat(out)


def nd_scale(dxr, month_ends, years=5, target=0.05):
    """Escala N-D: alvo de vol 5% / vol de 5 anos de XR diário até o fim do mês (aplicada ao mês seguinte)."""
    sc = {}
    for t in month_ends:
        w = dxr.loc[(dxr.index > t - pd.DateOffset(years=years)) & (dxr.index <= t)]
        row = {}
        for m in dxr.columns:
            s = w[m].dropna()
            if len(s) and s.index.min() <= (t - pd.DateOffset(years=years) + pd.DateOffset(days=10)):
                row[m] = target / (s.std(ddof=1) * np.sqrt(252))
        sc[t] = row
    return pd.DataFrame(sc).T.shift(1)       # escala de t aplicada ao retorno do mês t+1


def mdd(r):
    w = (1 + r).cumprod()
    return float((w / w.cummax() - 1).min())


def describe(xr, cash_r, total, D, C, S, block):
    x = xr.dropna()
    idx = x.index
    n = len(x); yrs = n / 12
    cagr = (1 + total.loc[idx]).prod() ** (1 / yrs) - 1
    cagr_c = (1 + cash_r.loc[idx]).prod() ** (1 / yrs) - 1
    rel = (1 + total.loc[idx]) / (1 + cash_r.loc[idx]) - 1
    ci, _ = stats.boot_ci(x.values, np.mean, block, reps=REPS)
    t = stats.mean_test(x)
    neg = (rel < 0).astype(int)
    # maior período acumulado abaixo do caixa (meses até recuperar o pico da riqueza relativa)
    w = (1 + rel).cumprod(); under = (w < w.cummax()); longest = run = 0
    for u in under:
        run = run + 1 if u else 0; longest = max(longest, run)
    return {
        "start": idx.min().strftime("%Y-%m"), "end": idx.max().strftime("%Y-%m"), "months": n,
        "E[XR]_ann": x.mean() * 12, "E[XR]_ci90_lo": ci[0] * 12, "E[XR]_ci90_hi": ci[1] * 12,
        "t_hac": t["t"], "vol_ann": x.std(ddof=1) * np.sqrt(12), "sharpe": stats.sharpe(x),
        "sortino": x.mean() * 12 / (np.sqrt((np.minimum(x, 0) ** 2).mean()) * np.sqrt(12)),
        "CAGR": cagr, "CAGR_cash": cagr_c, "dCAGR": cagr - cagr_c, "GRR": (1 + cagr) / (1 + cagr_c) - 1,
        "MDD_abs": mdd(total.loc[idx]), "MDD_rel_cash": mdd(rel), "longest_below_cash_m": longest,
        "pct_months_xr_pos": float((x > 0).mean()), "worst_month": x.min(),
        "worst_12m": float(((1 + rel).rolling(12).apply(np.prod, raw=True) - 1).min()),
        "ES95_month": float(x[x <= x.quantile(0.05)].mean()),
        "skew": float(x.skew()), "kurt_excess": float(x.kurt()),
        "mean_duration": D.loc[idx].mean(), "XR_per_dur_ann": (x / D.loc[idx]).mean() * 12,
        "E[C]_ann": C.loc[idx].mean() * 12, "E[S]_ann": S.loc[idx].mean() * 12,
    }


def main(cost_mult=1.0, tag="net"):
    mo, da, cash, XR, C, S, D = load(cost_mult)
    R = mo["R"][MATS]
    res = {}

    # bloco do bootstrap: Politis-White no XR 10Y do bloco de desenvolvimento, depois fixo
    block = stats.block_length(XR["10"].loc["1971-08":"1983-12"].dropna())
    res["bootstrap_block_months"] = block

    # ---------- descritivas ----------
    desc = {}
    for m in MATS:
        desc[(m, "full")] = describe(XR[m], cash, R[m], D[m], C[m], S[m], block)
        i3 = XR.loc["1985-11":, "30"].dropna().index
        desc[(m, "I-3_common")] = describe(XR[m].loc[i3], cash, R[m], D[m], C[m], S[m], block)
        for b, (a, z) in BLOCKS.items():
            if XR[m].loc[a:z].notna().sum() > 24:
                desc[(m, b)] = describe(XR[m].loc[a:z], cash, R[m], D[m], C[m], S[m], block)
        for lab, (a, z) in {"pre1982": ("1961-06", "1981-12"), "post1982": ("1982-01", "2026-11")}.items():
            if XR[m].loc[a:z].notna().sum() > 24:
                desc[(m, lab)] = describe(XR[m].loc[a:z], cash, R[m], D[m], C[m], S[m], block)
    dtab = pd.DataFrame(desc).T
    dtab.index.names = ["maturity", "period"]
    dtab.to_csv(TABLES / f"layer_b_descriptive_{tag}.csv", float_format="%.6f")

    # ---------- testes primários ----------
    P = {}
    P["P1"] = stats.mean_test(XR["5"].dropna(), "greater")
    P["P2"] = stats.mean_test(XR["10"].dropna(), "greater")
    w = stats.wald_zero(C[["5", "10"]].loc["1971-08":].dropna().values)
    P["P3"] = dict(mean=list(w["means"]), wald=w["wald"], p=w["p"] if (w["means"] > 0).all() else 1.0, n=w["n"])

    # P4: inclinação de E[XR]/D contra D (I-3)
    sub = XR[["2", "5", "10", "20", "30"]].loc["1985-11":].dropna()
    Dd = D[["2", "5", "10", "20", "30"]].loc[sub.index]
    Z = (sub / Dd).values
    Dv = Dd.values

    def slope(ix):
        z = Z[ix].mean(0) * 12; d = Dv[ix].mean(0)
        return np.polyfit(d, z, 1)[0]
    T = len(sub); s0 = slope(np.arange(T))
    bs = StationaryBootstrap(block, np.arange(T), seed=11)
    sl = np.array([slope(b[0][0]) for b in bs.bootstrap(REPS)])
    P["P4"] = dict(slope=s0, p=float(np.mean((sl - s0) <= s0)), ci90=list(np.quantile(sl, [.05, .95])),
                   per_mat=dict(zip(sub.columns, (Z.mean(0) * 12).round(6))), dbar=dict(zip(sub.columns, Dv.mean(0).round(3))))

    # P5, P6: Ledoit-Wolf
    a = XR[["5", "30"]].loc["1985-11":].dropna()
    P["P5"] = stats.lw_boot(a["5"].values, a["30"].values, block, REPS); P["P5"]["p"] = P["P5"]["p_one"]
    a = XR[["5", "20"]].loc["1981-07":].dropna()
    P["P6"] = stats.lw_boot(a["5"].values, a["20"].values, block, REPS); P["P6"]["p"] = P["P6"]["p_one"]

    # P7: N-D, piores 10% meses de ações
    cash_p = pd.Series(cash.values, index=mo.attrs["pricing_dates"])
    dxr = daily_xr(da, cash_p)
    sc = nd_scale(dxr, cash_p.index)
    sc.index = sc.index + pd.offsets.MonthEnd(0)
    ff = load_ff_factors()
    scaled = (XR * sc[MATS]).loc["1985-11":]
    df7 = pd.concat([scaled["30"], scaled["5"], ff["MKT_RF"]], axis=1, keys=["s30", "s5", "mkt"], sort=True).dropna()
    assert len(df7) == len(scaled["30"].dropna().loc[:ff.index.max()]), "desalinhamento de datas no P7"
    v = df7.values

    def p7(ix):
        x = v[ix]; thr = np.quantile(x[:, 2], 0.10); bad = x[:, 2] <= thr
        return (x[bad, 0] - x[bad, 1]).mean()
    T7 = len(v); st0 = p7(np.arange(T7))
    bs = StationaryBootstrap(block, np.arange(T7), seed=13)
    sv = np.array([p7(b[0][0]) for b in bs.bootstrap(REPS)])
    P["P7"] = dict(diff_bad_months=st0, p=float(np.mean(np.abs(sv - st0) >= abs(st0))),
                   ci90=list(np.quantile(sv, [.05, .95])), n=T7, start=df7.index.min().strftime("%Y-%m"),
                   mean_s30_bad=float(df7.loc[df7.mkt <= df7.mkt.quantile(.1), "s30"].mean()),
                   mean_s5_bad=float(df7.loc[df7.mkt <= df7.mkt.quantile(.1), "s5"].mean()))
    sc.to_parquet(PROC / "nd_scale.parquet")

    P["P8"] = stats.mean_test(S["10"].loc["1982-01":].dropna(), "greater")
    P["P9"] = stats.mean_test(S["10"].loc["1971-08":"1981-12"].dropna(), "less")

    h = stats.holm({k: P[k]["p"] for k in P})
    rows = []
    for k in P:
        rows.append({"test": k, **{kk: vv for kk, vv in P[k].items() if not isinstance(vv, (list, dict))},
                     "p_holm": h[k]["p_holm"], "reject_H0_holm5": h[k]["reject"]})
    pd.DataFrame(rows).to_csv(TABLES / f"primary_tests_{tag}.csv", index=False, float_format="%.6g")
    res["primary"] = {k: {kk: (vv if not isinstance(vv, np.generic) else vv.item()) for kk, vv in P[k].items()} for k in P}
    res["holm"] = {k: {kk: (bool(vv) if isinstance(vv, (bool, np.bool_)) else float(vv)) for kk, vv in h[k].items()} for k in h}
    with open(TABLES / f"primary_tests_{tag}.json", "w") as f:
        json.dump(res, f, indent=2, default=float)
    return res


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "gross":
        main(0.0, "gross")
    else:
        main(1.0, "net")     # oficial: custos base (protocolo §14.2)
