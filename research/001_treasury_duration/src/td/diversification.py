"""Critério E2(b) — valor de diversificação (protocolo §14.5(1), §12.1, §12.2, H4 diag. (i)-(iii)).

Saídas (outputs/tables/):
  div_corr_equity.csv     correlação e beta com ações (KF Mkt-RF) por período, por bloco, por década
  div_corr_inflation.csv  correlação por regime de inflação (CPI-U a/a, defasado 2 meses: point-in-time)
  div_episodes.csv        XR acumulado em cada episódio da §12.1 coberto pela Camada B (bruto e N-D)
  div_recessions.csv      XR acumulado em cada recessão NBER e média em meses de recessão vs expansão
  div_bad_equity.csv      XR médio (N-D) nos 10% piores meses de ações
  div_e2_verdict.csv      veredito E2(b) por maturidade
"""
import json

import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import stats
from .load import load_ff_factors
from .paths import PROC, RAW, TABLES
from .run_primary import BLOCKS, load

MATS = ["1", "2", "3", "5", "7", "10", "20", "30"]

# NBER Business Cycle Dating Committee: picos e vales mensais.
# nber.org bloqueado neste container (HTTP 403); conferido contra a lista da Wikipedia
# (List of recessions in the United States, oldid 1388445947). VERIFICAR na fonte primária.
NBER = [("1960-04", "1961-02"), ("1969-12", "1970-11"), ("1973-11", "1975-03"), ("1980-01", "1980-07"),
        ("1981-07", "1982-11"), ("1990-07", "1991-03"), ("2001-03", "2001-11"), ("2007-12", "2009-06"),
        ("2020-02", "2020-04")]

# Episódios da §12.1 (datas pré-registradas). Classe = origem do choque, fixada pela narrativa
# macro do episódio, NÃO pelo retorno dos títulos: G = crise de crescimento/financeira; I = choque
# de inflação/juros. (A classificação não estava escrita no protocolo; foi feita nesta fase.)
EPISODES = [("Grande Inflação", "1965-01", "1981-09", "I"), ("Volcker", "1979-10", "1982-08", "I"),
            ("Choque de 1994", "1994-02", "1994-11", "I"), ("2000–2002", "2000-03", "2002-10", "G"),
            ("GFC", "2007-08", "2009-03", "G"), ("Taper tantrum", "2013-05", "2013-09", "I"),
            ("Covid", "2020-02", "2020-04", "G"), ("2022", "2022-01", "2022-10", "I"),
            ("Bear steepening 2023", "2023-05", "2023-10", "I")]


def recession_flag(idx):
    f = pd.Series(0, index=idx)
    for pk, tr in NBER:
        f[(idx > pd.Timestamp(pk) + pd.offsets.MonthEnd(0)) & (idx <= pd.Timestamp(tr) + pd.offsets.MonthEnd(0))] = 1
    return f


def cpi_yoy_pit():
    d = json.load(open(RAW / "bls_cpiu_nsa.json"))["data"]
    s = pd.Series({pd.Timestamp(f"{x['year']}-{x['period'][1:]}-01") + pd.offsets.MonthEnd(0): float(x["value"])
                   for x in d if x["value"].replace(".", "", 1).isdigit()}).sort_index()   # out/2025 = '-' (não publicado)
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="ME")).ffill()  # out/2025 não publicado
    return (s / s.shift(12) - 1).shift(2)      # conhecido no início do mês t: CPI até t-2


def corr_beta(b, e):
    df = pd.concat([b, e], axis=1, keys=["b", "e"], sort=True).dropna()
    if len(df) < 24:
        return None
    X = sm.add_constant(df["e"])
    ols = sm.OLS(df["b"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    return {"start": df.index[0].strftime("%Y-%m"), "end": df.index[-1].strftime("%Y-%m"), "n": len(df),
            "corr": df.corr().iloc[0, 1], "beta": ols.params["e"], "beta_t_hac": ols.tvalues["e"]}


def main():
    _, _, cash, XRn, C, S, D = load(1.0)
    _, _, _, XR, _, _, _ = load(0.0)                       # bruto: diversificação não depende do custo
    sc = pd.read_parquet(PROC / "nd_scale.parquet")[MATS]
    XRnd = XR * sc                                          # N-D (5% vol ex ante)
    ff = load_ff_factors()
    eq = ff["MKT_RF"]
    eq.index = eq.index + pd.offsets.MonthEnd(0)

    # 1) correlação e beta com ações
    rows = []
    periods = {"full": (None, None), **{k: v for k, v in BLOCKS.items()}}
    for dec in range(1960, 2030, 10):
        periods[f"{dec}s"] = (f"{dec}-01", f"{dec + 9}-12")
    for m in MATS:
        for p, (a, z) in periods.items():
            r = corr_beta(XR[m].loc[a:z], eq.loc[a:z])
            if r:
                rows.append({"mat": m, "period": p, **r})
    ce = pd.DataFrame(rows)
    ce.to_csv(TABLES / "div_corr_equity.csv", index=False, float_format="%.4f")

    # 2) por regime de inflação (§12.2)
    infl = cpi_yoy_pit().reindex(XR.index)
    reg = pd.cut(infl, [-np.inf, 0.02, 0.05, np.inf], labels=["baixa<2%", "moderada2-5%", "alta>5%"])
    rows = []
    for m in MATS:
        for g in reg.cat.categories:
            ix = reg.index[reg == g]
            r = corr_beta(XR[m].loc[ix], eq.reindex(ix))
            if r:
                r.pop("start"); r.pop("end")
                rows.append({"mat": m, "inflation_regime": g, **r,
                             "E[XR]_ann": XR[m].loc[ix].mean() * 12})
    ci = pd.DataFrame(rows)
    ci.to_csv(TABLES / "div_corr_inflation.csv", index=False, float_format="%.4f")

    # 3) episódios §12.1
    rows = []
    for name, a, z, cls in EPISODES:
        ix = XR.loc[a:z].index
        row = {"episode": name, "class": cls, "start": a, "end": z, "months": len(ix),
               "equity_cum_xr": float((1 + eq.reindex(ix)).prod() - 1)}
        for m in MATS:
            x = XR[m].reindex(ix)
            ok = x.notna().all()
            row[f"xr_{m}"] = float((1 + x).prod() - 1) if ok else np.nan
            y = XRnd[m].reindex(ix)
            row[f"nd_{m}"] = float((1 + y).prod() - 1) if y.notna().all() else np.nan
        rows.append(row)
    ep = pd.DataFrame(rows)
    ep.to_csv(TABLES / "div_episodes.csv", index=False, float_format="%.4f")

    # 4) recessões NBER
    rec = recession_flag(XR.index)
    rows = []
    for pk, tr in NBER:
        ix = XR.index[(XR.index > pd.Timestamp(pk) + pd.offsets.MonthEnd(0)) & (XR.index <= pd.Timestamp(tr) + pd.offsets.MonthEnd(0))]
        row = {"recession": f"{pk}→{tr}", "months": len(ix), "equity_cum_xr": float((1 + eq.reindex(ix)).prod() - 1)}
        for m in MATS:
            x = XR[m].reindex(ix)
            row[f"xr_{m}"] = float((1 + x).prod() - 1) if x.notna().all() else np.nan
            y = XRnd[m].reindex(ix)
            row[f"nd_{m}"] = float((1 + y).prod() - 1) if y.notna().all() else np.nan
        rows.append(row)
    for state, flag in (("mean_rec_months_ann", 1), ("mean_exp_months_ann", 0)):
        row = {"recession": state, "months": int((rec == flag).sum())}
        row["equity_cum_xr"] = float(eq.reindex(rec.index[rec == flag]).mean() * 12)
        for m in MATS:
            row[f"xr_{m}"] = float(XR[m][rec == flag].mean() * 12)
            row[f"nd_{m}"] = float(XRnd[m][rec == flag].mean() * 12)
        rows.append(row)
    rc = pd.DataFrame(rows)
    rc.to_csv(TABLES / "div_recessions.csv", index=False, float_format="%.4f")

    # 5) piores 10% meses de ações (amostra de cada maturidade, N-D)
    rows = []
    for m in MATS:
        df = pd.concat([XRnd[m], XR[m], eq], axis=1, keys=["nd", "raw", "eq"], sort=True).dropna()
        bad = df["eq"] <= df["eq"].quantile(0.10)
        t = stats.mean_test(df.loc[bad, "nd"], "two-sided")
        rows.append({"mat": m, "start": df.index[0].strftime("%Y-%m"), "n_bad": int(bad.sum()),
                     "nd_mean_bad_month": df.loc[bad, "nd"].mean(), "t_hac": t["t"], "p_two": t["p"],
                     "hit_rate_pos": float((df.loc[bad, "nd"] > 0).mean()),
                     "nd_mean_other_months": df.loc[~bad, "nd"].mean(),
                     "eq_mean_bad_month": df.loc[bad, "eq"].mean()})
    be = pd.DataFrame(rows)
    be.to_csv(TABLES / "div_bad_equity.csv", index=False, float_format="%.5f")

    # 6) veredito E2(b): corr ≤ 0 no período completo OU retorno positivo nos episódios G
    g = ep[ep["class"] == "G"]
    rows = []
    for m in MATS:
        full = ce[(ce.mat == m) & (ce.period == "full")].iloc[0]
        gx = g[f"xr_{m}"].dropna()
        rows.append({"mat": m, "corr_full": full["corr"], "corr_full_le_0": bool(full["corr"] <= 0),
                     "G_episodes_covered": len(gx), "G_episodes_positive": int((gx > 0).sum()),
                     "all_G_positive": bool(len(gx) > 0 and (gx > 0).all()),
                     "E2b_pass": bool(full["corr"] <= 0 or (len(gx) > 0 and (gx > 0).all()))})
    v = pd.DataFrame(rows)
    v.to_csv(TABLES / "div_e2_verdict.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250)
    pass




if __name__ == "__main__":
    main()
