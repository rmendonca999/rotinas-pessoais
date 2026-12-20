"""Auditoria de vieses e dependência de regime (protocolo §10.2, §10.3, §13.3, §14.3).

Saídas em outputs/tables/:
  audit_similar_yield_windows.csv   janelas ≥10a com |Δy10| ≤ 25 bp (todas; nenhuma escolhida)
  audit_rolling_windows.csv         distribuição do XR anualizado por comprimento de janela (1–50a)
  audit_subperiods.csv              inícios fixos 1961/1982/1990/2000/2010/2015/2020
  audit_extremes.csv                P1/P2 sem 1% extremos e winsorizados a 1%
  audit_blocks.csv                  IC 90% da média e LW (P5/P6) com blocos 6/12/24/60
  audit_break.csv                   sup-Wald (Andrews) para quebra na média, p por bootstrap (diagnóstico)
"""
import numpy as np
import pandas as pd

from . import stats
from .load import load_gsw
from .run_primary import load, REPS

MATS = ["1", "2", "3", "5", "7", "10", "20", "30"]


def ann(x):
    return (1 + x).prod() ** (12 / len(x)) - 1


def y10_monthly(mo):
    g = load_gsw()
    y = g["SVENY10"].reindex(mo.attrs["pricing_dates"]) / 100
    y.index = mo.index
    return y


def similar_yield_windows(XRg, XRn, y10):
    rows = []
    idx = y10.dropna().index
    for i, a in enumerate(idx):
        for b in idx[i + 120:]:
            if abs(y10[b] - y10[a]) <= 0.0025:
                # retorno dos meses (a, b]: compra no fim de a, venda no fim de b
                w = XRg.loc[a:b].iloc[1:]
                wn = XRn.loc[a:b].iloc[1:]
                rows.append({"start": a.strftime("%Y-%m"), "end": b.strftime("%Y-%m"), "years": len(w) / 12,
                             "y10_start": y10[a], "y10_end": y10[b],
                             **{f"xr_g_{m}": w[m].mean() * 12 for m in ["2", "5", "10"]},
                             **{f"xr_n_{m}": wn[m].mean() * 12 for m in ["2", "5", "10"]}})
    return pd.DataFrame(rows)


def main():
    mo, _, cash, XRn, C, S, D = load(1.0)
    _, _, _, XRg, _, _, _ = load(0.0)
    block = stats.block_length(XRg["10"].loc["1971-08":"1983-12"].dropna())
    out = {}

    # 1) janelas com yield inicial ≈ final (§10.2)
    sw = similar_yield_windows(XRg, XRn, y10_monthly(mo))
    sw.to_csv("../outputs/tables/audit_similar_yield_windows.csv", index=False, float_format="%.5f")
    summ = []
    for c in [c for c in sw.columns if c.startswith("xr_")]:
        s = sw[c]
        summ.append({"series": c, "n_windows": len(s), "median": s.median(), "p10": s.quantile(.1),
                     "p90": s.quantile(.9), "share_pos": (s > 0).mean(), "min": s.min(), "max": s.max()})
    # janelas com início distinto: quantos inícios diferentes (sobreposição!)
    out["similar"] = pd.DataFrame(summ)
    out["similar_starts"] = sw["start"].nunique()
    out["similar_span"] = (sw["start"].min(), sw["end"].max())

    # 2) janelas móveis (§10.3): mensal, todas
    rows = []
    for L in [1, 3, 5, 10, 20, 30, 40, 50]:
        n = 12 * L
        for m in MATS:
            for kind, X in (("gross", XRg), ("net", XRn)):
                x = X[m].dropna()
                if len(x) < n:
                    continue
                r = x.rolling(n).mean().dropna() * 12
                nov = x.groupby(np.arange(len(x)) // n).agg(["mean", "size"])
                nov = nov[nov["size"] == n]["mean"] * 12
                rows.append({"years": L, "mat": m, "kind": kind, "n_windows": len(r), "median": r.median(),
                             "share_pos": (r > 0).mean(), "min": r.min(), "max": r.max(),
                             "worst_end": r.idxmin().strftime("%Y-%m"),
                             "nonoverlap_n": len(nov), "nonoverlap_share_pos": (nov > 0).mean() if len(nov) else np.nan})
    rw = pd.DataFrame(rows)
    rw.to_csv("../outputs/tables/audit_rolling_windows.csv", index=False, float_format="%.5f")

    # 3) subperíodos fixos (§10.2) + diagnósticos de bull market
    rows = []
    periods = {f"{y}→": (f"{y}-01", None) for y in [1961, 1982, 1990, 2000, 2010, 2015, 2020]}
    periods.update({"pré-1981-10": (None, "1981-09"), "pós-1981-10": ("1981-10", None),
                    "excl. bull 1981-10→2020-07 (diag.)": None, "bull 1981-10→2020-07": ("1981-10", "2020-07"),
                    "2020-08→": ("2020-08", None)})
    for p, rng in periods.items():
        for m in MATS:
            for kind, X in (("gross", XRg), ("net", XRn)):
                if rng is None:
                    x = X[m].drop(X.loc["1981-10":"2020-07"].index).dropna()
                else:
                    x = X[m].loc[rng[0]:rng[1]].dropna()
                if len(x) < 36:
                    continue
                t = stats.mean_test(x, "two-sided")
                rows.append({"period": p, "mat": m, "kind": kind, "start": x.index[0].strftime("%Y-%m"),
                             "n": len(x), "xr_ann": x.mean() * 12, "t_hac": t["t"], "sharpe": stats.sharpe(x)})
    sp = pd.DataFrame(rows)
    sp.to_csv("../outputs/tables/audit_subperiods.csv", index=False, float_format="%.5f")

    # 4) extremos (§14.3)
    rows = []
    for test, m in (("P1", "5"), ("P2", "10")):
        for kind, X in (("gross", XRg), ("net", XRn)):
            x = X[m].dropna()
            lo, hi = x.quantile([.01, .99])
            for lab, z in (("base", x), ("excl_1pct_tails", x[(x > lo) & (x < hi)]), ("winsor_1pct", x.clip(lo, hi))):
                t = stats.mean_test(z, "greater")
                rows.append({"test": test, "kind": kind, "variant": lab, "n": len(z), "xr_ann": z.mean() * 12,
                             "t": t["t"], "p_one": t["p"]})
    ex = pd.DataFrame(rows)
    ex.to_csv("../outputs/tables/audit_extremes.csv", index=False, float_format="%.5f")

    # 5) blocos do bootstrap (§14.3)
    rows = []
    for b in [block, 6, 12, 24, 60]:
        for m in ["5", "10"]:
            x = XRn[m].dropna().values
            ci, _ = stats.boot_ci(x, np.mean, b, reps=REPS)
            rows.append({"block": b, "item": f"E[XR] {m}Y net ci90", "lo": ci[0] * 12, "hi": ci[1] * 12})
        a = XRn[["5", "30"]].loc["1985-11":].dropna()
        rows.append({"block": b, "item": "P5 LW p_one", "lo": stats.lw_boot(a["5"].values, a["30"].values, b, REPS)["p_one"], "hi": np.nan})
        a = XRn[["5", "20"]].loc["1981-07":].dropna()
        rows.append({"block": b, "item": "P6 LW p_one", "lo": stats.lw_boot(a["5"].values, a["20"].values, b, REPS)["p_one"], "hi": np.nan})
    bl = pd.DataFrame(rows)
    bl.to_csv("../outputs/tables/audit_blocks.csv", index=False, float_format="%.5f")

    # 6) quebra na média (Andrews sup-Wald, 15% trimming; p por bootstrap estacionário sob H0)
    rows = []
    for m in ["5", "10"]:
        x = XRg[m].dropna()
        v = x.values; T = len(v); lo, hi = int(.15 * T), int(.85 * T)

        def supw(z):
            best = (0, None)
            lrv = stats.hac_lrv(z - z.mean(), 12)[0, 0]
            for k in range(lo, hi):
                d = z[k:].mean() - z[:k].mean()
                w = d ** 2 / (lrv * (1 / k + 1 / (T - k)))
                if w > best[0]:
                    best = (w, k)
            return best
        w0, k0 = supw(v)
        bs = stats.StationaryBootstrap(block, v - v.mean(), seed=21) if hasattr(stats, "StationaryBootstrap") else None
        from arch.bootstrap import StationaryBootstrap
        bs = StationaryBootstrap(block, v - v.mean(), seed=21)
        sims = np.array([supw(d[0][0])[0] for d in bs.bootstrap(999)])
        rows.append({"mat": m, "sup_wald": w0, "break_month": x.index[k0].strftime("%Y-%m"),
                     "mean_before_ann": v[:k0].mean() * 12, "mean_after_ann": v[k0:].mean() * 12,
                     "p_boot": (1 + (sims >= w0).sum()) / (1 + len(sims))})
    br = pd.DataFrame(rows)
    br.to_csv("../outputs/tables/audit_break.csv", index=False, float_format="%.5f")

    pd.set_option("display.width", 250)
    print(out["similar"].round(4).to_string()); print("starts", out["similar_starts"], out["similar_span"])
    print(rw[(rw.kind == "net") & rw.mat.isin(["5", "10", "30"])].round(4).to_string())
    print(sp[sp.mat.isin(["5", "10", "30"])].pivot_table(index="period", columns=["kind", "mat"], values="xr_ann").round(4).to_string())
    print(ex.round(4).to_string()); print(bl.round(4).to_string()); print(br.round(4).to_string())


if __name__ == "__main__":
    main()
