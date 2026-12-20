"""Títulos sintéticos de maturidade constante a partir da curva GSW (protocolo §6.1).

Para cada fim de mês t e maturidade m: compra-se o par bond de maturidade exata m (preço 100);
no fim de t+1 ele é reprecificado com a curva de t+1 (retorno total) e com a curva de t
(componente ex ante C = carry + rolldown sob curva inalterada).
"""
import numpy as np
import pandas as pd

from . import curve

PARAM_COLS = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]


def month_end_dates(gsw: pd.DataFrame) -> pd.DatetimeIndex:
    idx = gsw.index
    return pd.DatetimeIndex(pd.Series(idx, index=idx).groupby(idx.to_period("M")).max().values)


def _params(row):
    return tuple(row[c] for c in PARAM_COLS)


def supported(row, m):
    col = f"SVENY{int(np.ceil(m)):02d}"
    return col in row.index and np.isfinite(row[col])


def monthly_returns(gsw: pd.DataFrame, maturities, month_ends=None) -> pd.DataFrame:
    """Colunas por maturidade: R (total), RC (retorno sob curva constante), D (duration FW em t),
    CPN (cupom par em t). Índice = fim do mês de chegada (t+1)."""
    if month_ends is None:
        month_ends = month_end_dates(gsw)
    rows = []
    for i in range(len(month_ends) - 1):
        t0, t1 = month_ends[i], month_ends[i + 1]
        r0, r1 = gsw.loc[t0], gsw.loc[t1]
        p0, p1 = _params(r0), _params(r1)
        dtau = (t1 - t0).days / 365.25
        rec = {"date": t1}
        for m in maturities:
            if not supported(r0, m):
                continue
            times = curve.cashflow_times(m)
            c = curve.par_coupon(p0, m)
            rec[("R", m)] = curve.price(p1, c, times - dtau) / 100.0 - 1.0
            rec[("RC", m)] = curve.price(p0, c, times - dtau) / 100.0 - 1.0
            rec[("D", m)] = curve.fisher_weil_duration(p0, c, times)
            rec[("CPN", m)] = c
        rows.append(rec)
    df = pd.DataFrame(rows).set_index("date")
    df.columns = pd.MultiIndex.from_tuples(df.columns, names=["field", "mat"])
    return df.sort_index(axis=1)


def daily_returns(gsw: pd.DataFrame, maturities, month_ends=None) -> pd.DataFrame:
    """Retorno total diário do título comprado no último fim de mês (mantido até o próximo)."""
    if month_ends is None:
        month_ends = month_end_dates(gsw)
    out = []
    for i in range(len(month_ends) - 1):
        t0, t1 = month_ends[i], month_ends[i + 1]
        r0 = gsw.loc[t0]
        p0 = _params(r0)
        days = gsw.loc[(gsw.index > t0) & (gsw.index <= t1)]
        block = {}
        for m in maturities:
            if not supported(r0, m):
                continue
            times = curve.cashflow_times(m)
            c = curve.par_coupon(p0, m)
            prev = 100.0
            vals = []
            for d, row in days.iterrows():
                p = curve.price(_params(row), c, times - (d - t0).days / 365.25)
                vals.append(p / prev - 1.0)
                prev = p
            block[m] = pd.Series(vals, index=days.index)
        if block:
            out.append(pd.DataFrame(block))
    return pd.concat(out).sort_index()


def renewal_returns(gsw, m, months_between, month_ends, cash_monthly, hs_fn):
    """Robustez B-REN: compra par bond de maturidade m e o mantém `months_between` meses;
    cupons recebidos vão para o caixa (benchmark) até a renovação. Retorna DataFrame com
    R (bruto), COST (custo do mês, fração do valor) e D (duration da carteira no início do mês)."""
    out = []
    units = cpn = t_buy = None
    K = 0.0                     # conta caixa (por unidade de valor inicial)
    times = curve.cashflow_times(m)
    for i in range(len(month_ends) - 1):
        t0, t1 = month_ends[i], month_ends[i + 1]
        r0, r1 = gsw.loc[t0], gsw.loc[t1]
        p0, p1 = _params(r0), _params(r1)
        renew = (units is None) or (i % months_between == 0)
        cost = 0.0
        if renew:
            if not supported(r0, m):
                units = None; K = 0.0
                continue
            if units is not None:   # vende carteira antiga
                tau_old = times - (t0 - t_buy).days / 365.25
                v_bond = units * curve.price(p0, cpn, tau_old)
                d_sell = curve.fisher_weil_duration(p0, cpn, tau_old)
                V = v_bond + K
                cost += hs_fn(t0) * 1e-4 * d_sell * v_bond / V
            else:
                V = 1.0
            cpn = curve.par_coupon(p0, m); t_buy = t0
            units = V / 100.0; K = 0.0
            cost += hs_fn(t0) * 1e-4 * curve.fisher_weil_duration(p0, cpn, times)
        a0, a1 = (t0 - t_buy).days / 365.25, (t1 - t_buy).days / 365.25
        tau0 = times - a0
        P0 = curve.price(p0, cpn, tau0)
        V0 = units * P0 + K
        D0 = curve.fisher_weil_duration(p0, cpn, tau0) * units * P0 / V0
        P1 = curve.price(p1, cpn, times - a1)
        paid = times[(times > a0) & (times <= a1)]
        coupons = units * 100.0 * cpn / 2 * len(paid)
        K = K * (1 + cash_monthly.get(t1, 0.0)) + coupons
        V1 = units * P1 + K
        out.append({"date": t1, "R": V1 / V0 - 1, "COST": cost, "D": D0})
    return pd.DataFrame(out).set_index("date")
