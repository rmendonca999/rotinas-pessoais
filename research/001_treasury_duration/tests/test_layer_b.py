"""Testes de auditoria da Camada B (protocolo §16: A-PRICE, A-REPL, A-CASH, A-MTM, A-TZ)."""
import numpy as np
import pandas as pd
import pytest

from td import curve, cash, synthetic
from td.load import load_gsw

FLAT = (5.0, 0.0, 0.0, 0.0, 1.0, np.nan)   # curva plana de 5% contínuo


@pytest.fixture(scope="module")
def gsw():
    return load_gsw()


# ---------- A-PRICE ----------
def test_svensson_reproduces_published_zero_yields(gsw):
    rng = np.random.default_rng(0)
    sample = gsw.iloc[rng.choice(len(gsw), 400, replace=False)]
    worst = 0.0
    for _, row in sample.iterrows():
        p = synthetic._params(row)
        for m in (1, 2, 5, 7, 10, 20, 30):
            pub = row[f"SVENY{m:02d}"]
            if np.isfinite(pub):
                worst = max(worst, abs(curve.svensson_zero(p, m) - pub))
    assert worst < 1e-3, worst          # GSW publica com 4 casas


@pytest.mark.parametrize("m", [1, 2, 5, 10, 30])
def test_par_bond_prices_at_100(m, gsw):
    p = synthetic._params(gsw.iloc[-1])
    c = curve.par_coupon(p, m)
    assert curve.price(p, c, curve.cashflow_times(m)) == pytest.approx(100.0, abs=1e-9)


def test_zero_coupon_equals_discount_factor(gsw):
    p = synthetic._params(gsw.iloc[1000])
    assert curve.price(p, 0.0, [7.0]) == pytest.approx(100 * curve.discount(p, 7.0), rel=1e-12)


# ---------- A-REPL (implementação independente) ----------
def test_flat_curve_matches_ytm_pricer():
    times = curve.cashflow_times(10) - 0.1
    for cpn in (0.0, 0.03, 0.08):
        assert curve.price(FLAT, cpn, times) == pytest.approx(curve.price_ytm(cpn, times, 0.05), rel=1e-12)


def test_duration_matches_finite_difference(gsw):
    p = list(synthetic._params(gsw.iloc[-200]))
    c = curve.par_coupon(tuple(p), 10)
    t = curve.cashflow_times(10)
    d = curve.fisher_weil_duration(tuple(p), c, t)
    up, dn = p.copy(), p.copy()
    up[0] += 0.01; dn[0] -= 0.01          # choque paralelo de +-1bp no zero contínuo
    dp = (curve.price(tuple(up), c, t) - curve.price(tuple(dn), c, t)) / 2
    assert dp / 100 == pytest.approx(-d * 1e-4, rel=1e-4)


# ---------- A-CASH ----------
def test_ladder_constant_rate():
    me = pd.date_range("2000-01-31", periods=8, freq="ME")
    disc = pd.Series(4.0, index=pd.date_range("1999-12-01", "2000-09-30", freq="B"))
    r = cash.ladder_monthly(me, disc)
    g = 1 / (1 - 0.04 * 91 / 360)
    for d, v in r.items():
        days = (d - me[me.get_loc(d) - 1]).days
        assert v == pytest.approx(g ** (days / 91) - 1, rel=1e-12)


# ---------- A-MTM (diário -> mensal) e A-TZ (sem look-ahead) ----------
def test_daily_compounds_to_monthly(gsw):
    sub = gsw.loc["2019-12-15":"2020-04-10"]
    me = synthetic.month_end_dates(sub)
    mo = synthetic.monthly_returns(sub, [2, 10, 30], me)
    da = synthetic.daily_returns(sub, [2, 10, 30], me)
    for t1 in mo.index:
        t0 = me[me.get_loc(t1) - 1]
        for m in (2, 10, 30):
            comp = (1 + da.loc[(da.index > t0) & (da.index <= t1), m]).prod() - 1
            assert comp == pytest.approx(mo.loc[t1, ("R", m)], abs=1e-12)


def test_no_lookahead_future_curves_do_not_change_past_returns(gsw):
    sub = gsw.loc["2008-06-01":"2009-06-30"].copy()
    me = synthetic.month_end_dates(sub)
    base = synthetic.monthly_returns(sub, [5, 10], me)
    cut = me[6]
    pert = sub.copy()
    pert.loc[pert.index > cut, "BETA0"] += 3.0     # perturba apenas o futuro
    alt = synthetic.monthly_returns(pert, [5, 10], me)
    pd.testing.assert_frame_equal(base.loc[:cut], alt.loc[:cut])


# ---------- estatística ----------
def test_lw_hac_and_boot_agree_on_null():
    from td import stats
    rng = np.random.default_rng(3)
    z = rng.standard_normal((600, 2))
    r1 = 0.004 + 0.02 * z[:, 0]
    r2 = 0.004 + 0.02 * (0.8 * z[:, 0] + 0.6 * z[:, 1])
    out = stats.lw_boot(r1, r2, block=5, reps=2000)
    assert 0.05 < out["p_two"] <= 1.0


def test_holm_monotone():
    from td import stats
    h = stats.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert h["a"]["p_holm"] == pytest.approx(0.03)
    assert h["c"]["p_holm"] == pytest.approx(0.06)
    assert h["b"]["p_holm"] == pytest.approx(0.06)


def test_monthly_renewal_matches_base_construction(gsw):
    sub = gsw.loc["1995-01-01":"1997-12-31"]
    me = synthetic.month_end_dates(sub)
    base = synthetic.monthly_returns(sub, [7], me)[("R", 7)]
    cashm = pd.Series(0.004, index=me)
    alt = synthetic.renewal_returns(sub, 7, 1, me, cashm, lambda d: 0.0)["R"]
    np.testing.assert_allclose(alt.values, base.loc[alt.index].values, atol=1e-12)


def test_annual_renewal_receives_coupon(gsw):
    sub = gsw.loc["1995-01-01":"1997-12-31"]
    me = synthetic.month_end_dates(sub)
    cashm = pd.Series(0.0, index=me)
    a = synthetic.renewal_returns(sub, 5, 12, me, cashm, lambda d: 0.0)
    # valor acumulado = preço sujo + cupons; deve bater com reprecificação direta no fim do 1º ano
    v = (1 + a["R"].iloc[:12]).prod()
    p0 = synthetic._params(sub.loc[me[0]]); p12 = synthetic._params(sub.loc[me[12]])
    c = curve.par_coupon(p0, 5); t = curve.cashflow_times(5)
    age = (me[12] - me[0]).days / 365.25
    direct = (curve.price(p12, c, t - age) + 100 * c / 2 * ((t > 0) & (t <= age)).sum()) / 100
    assert v == pytest.approx(direct, rel=1e-10)


def test_daily_xr_compounds_to_monthly_xr():
    """A-ND: XR diário (total − accrual do caixa) compõe ~ XR mensal; vol diária anualizada ~ vol mensal."""
    from td.paths import PROC
    if not (PROC / "layer_b_monthly.parquet").exists():
        pytest.skip("rodar td.build_layer_b antes")
    from td.run_primary import load, daily_xr
    mo, da, cash, XR, C, S, D = load(0.0)
    cp = pd.Series(cash.values, index=mo.attrs["pricing_dates"])
    d = daily_xr(da.loc["2015-01-01":"2019-12-31"], cp.loc["2014-12-01":"2019-12-31"])
    tot = (1 + da.loc[d.index, "10"]).groupby(d.index.to_period("M")).prod() - 1
    cum_cash = (1 + (da.loc[d.index, "10"] - d["10"])).groupby(d.index.to_period("M")).prod() - 1
    xr_m = XR["10"].loc["2015-01":"2019-12"]
    np.testing.assert_allclose(cum_cash.values, cash.loc["2015-01":"2019-12"].values, atol=1e-10)
    assert abs(d["10"].std() * np.sqrt(252) / (xr_m.std() * np.sqrt(12)) - 1) < 0.25
    assert tot.notna().all()


def test_nd_scale_no_lookahead():
    """A-TZ: alterar retornos diários depois de T não muda a escala N-D aplicada até o mês T+1."""
    from td.run_primary import nd_scale
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2000-01-03", "2008-12-31")
    d = pd.DataFrame({"5": rng.normal(0, 0.003, len(idx))}, index=idx)
    me = d.groupby(d.index.to_period("M")).apply(lambda x: x.index.max()).values
    me = pd.DatetimeIndex(me)
    T = pd.Timestamp("2006-06-30")
    d2 = d.copy(); d2.loc[d2.index > T] *= 5
    a, b = nd_scale(d, me), nd_scale(d2, me)
    keep = a.index[a.index <= T + pd.offsets.MonthEnd(1)]
    pd.testing.assert_frame_equal(a.loc[keep], b.loc[keep])
    assert not a.loc[a.index > T + pd.offsets.MonthEnd(1)].equals(b.loc[b.index > T + pd.offsets.MonthEnd(1)])


def test_futures_roll_has_no_level_jump():
    """A-ROLL: dois contratos com preços constantes em níveis diferentes (100 e 110) => retorno 0 em
    todos os dias, inclusive na rolagem; e a rolagem acontece 5 dias úteis antes do FPD (A2)."""
    from td.futures_series import build
    bd = pd.bdate_range("2020-01-02", "2020-08-31")
    cal = pd.DataFrame({"product": "ZN", "instrument_id": [1, 2], "raw_symbol": ["ZNH0", "ZNM0"],
                        "expiration": pd.to_datetime(["2020-03-20", "2020-06-19"]),
                        "FPD": pd.to_datetime(["2020-02-27", "2020-05-28"]),
                        "FND": pd.to_datetime(["2020-02-28", "2020-05-29"])})
    rows = [{"product": "ZN", "instrument_id": i, "date": d, "settle": px, "cvol_pub": 1.0, "oi_pub": 1.0}
            for i, px in ((1, 100.0), (2, 110.0)) for d in bd]
    df = pd.DataFrame(rows)
    r, log, miss, risk = build("ZN", "A2", df, cal, bd)
    assert np.allclose(r.values, 0.0)
    assert miss == 0 and risk == 0
    assert log.iloc[0].date == bd[bd.get_loc(pd.Timestamp("2020-02-27")) - 5]
