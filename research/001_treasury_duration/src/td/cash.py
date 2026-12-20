"""Benchmark de caixa primário: escada de T-bills de 3 meses (protocolo §4).

A cada fim de mês 1/3 do caixa compra um T-bill novo de 91 dias à taxa de desconto d (H.15,
mercado secundário) e o mantém até o vencimento. Retorno bruto da safra até o vencimento:
G = 1 / (1 - d*91/360). Accrual de cada safra no mês = G**(dias_do_mês/91) - 1.
Retorno mensal da escada = média das 3 safras vivas (compradas em t, t-1, t-2).
"""
import numpy as np
import pandas as pd

BILL_DAYS = 91


def tbill_gross(disc_pct):
    return 1.0 / (1.0 - disc_pct / 100.0 * BILL_DAYS / 360.0)


def ladder_monthly(month_ends: pd.DatetimeIndex, disc3m_daily: pd.Series) -> pd.Series:
    """Retorno da escada para o mês que termina em month_ends[i] (i>=1)."""
    d = disc3m_daily.dropna().sort_index()
    rate = d.reindex(d.index.union(month_ends)).ffill().reindex(month_ends)  # taxa em t (ou último dia útil anterior)
    g = tbill_gross(rate.values)
    out = {}
    for i in range(1, len(month_ends)):
        days = (month_ends[i] - month_ends[i - 1]).days
        cohorts = [g[j] for j in (i - 1, i - 2, i - 3) if j >= 0 and np.isfinite(g[j])]
        if not cohorts:
            continue
        out[month_ends[i]] = float(np.mean([c ** (days / BILL_DAYS) - 1.0 for c in cohorts]))
    return pd.Series(out, name="cash_3m_ladder")


def rolled_3m_monthly(month_ends, disc3m_daily):
    """Robustez: taxa 3M do início do mês aplicada ao mês inteiro."""
    d = disc3m_daily.dropna().sort_index()
    rate = d.reindex(d.index.union(month_ends)).ffill().reindex(month_ends)
    g = tbill_gross(rate.values)
    out = {month_ends[i]: g[i - 1] ** ((month_ends[i] - month_ends[i - 1]).days / BILL_DAYS) - 1
           for i in range(1, len(month_ends)) if np.isfinite(g[i - 1])}
    return pd.Series(out, name="cash_3m_rolled")
