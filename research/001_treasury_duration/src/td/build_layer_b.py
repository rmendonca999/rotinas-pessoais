"""Gera as séries da Camada B: retornos mensais/diários dos sintéticos e caixa. -> data/processed."""
import pandas as pd

from .load import load_gsw, load_h15
from . import synthetic, cash
from .paths import PROC

MATS = [1, 2, 3, 5, 7, 10, 20, 30]
CUTOFF = "2026-11-30"   # último mês completo (protocolo §5.2)


def main():
    gsw = load_gsw()
    me = synthetic.month_end_dates(gsw)
    me = me[me <= pd.Timestamp(CUTOFF)]
    mo = synthetic.monthly_returns(gsw, MATS, me)
    h15 = load_h15()
    c_lad = cash.ladder_monthly(me, h15["RIFSGFSM03_N.B"])
    c_rol = cash.rolled_3m_monthly(me, h15["RIFSGFSM03_N.B"])
    mo[("CASH", "ladder3m")] = c_lad
    mo[("CASH", "rolled3m")] = c_rol
    mo.columns = pd.MultiIndex.from_tuples([(a, str(b)) for a, b in mo.columns], names=["field", "mat"])
    mo.to_parquet(PROC / "layer_b_monthly.parquet")
    da = synthetic.daily_returns(gsw, MATS, me)
    da.columns = [str(c) for c in da.columns]
    da.to_parquet(PROC / "layer_b_daily_total.parquet")
    print(mo.shape, da.shape, mo.index.min(), mo.index.max())


if __name__ == "__main__":
    main()
