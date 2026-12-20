"""Camada C — séries de futuros por contrato individual com as regras de rolagem pré-registradas (§8.3).

Retorno diário (excesso sobre o caixa, pois o futuro não exige funding):
  r_t = Σ_c w_{c,t-1} · (S_{c,t} − S_{c,t-1}) / S_{c,t-1}
w = fração do nocional em cada contrato ao fim do dia (após o settlement). A rolagem ocorre ao
settlement do dia de rolagem: o P&L do contrato antigo vai até ele e o do novo parte dele, sem
salto de nível (A-ROLL). Custos = linha separada (§8.4, pré-registrados; versão observada via bbo).
"""
import numpy as np
import pandas as pd

from .paths import PROC, TABLES

RULES = ["A1", "A2", "A3", "B1", "B2", "C3", "C5"]
BLOCKS_C = {"dev": ("2010-06", "2015-12"), "val": ("2016-01", "2020-12"), "test": ("2021-01", "2026-11")}
# custos pré-registrados 2010→ (§8.4): meio spread outright 0,5 tick; spread 0,25 tick; US$ 2,5/contrato/lado
HS_OUT, HS_SPR, FEE = 0.5, 0.25, 2.5


def load():
    df = pd.read_parquet(PROC / "fut_daily.parquet")
    cal = pd.read_parquet(PROC / "fut_calendar.parquet")
    bd = pd.DatetimeIndex(sorted(df.loc[(df["product"] == "ZN") & df.settle.notna(), "date"].unique()))
    return df, cal, bd


def roll_schedule(rule, g, bd, piv_cvol, piv_oi):
    """Lista de (dia, fração movida do contrato i para i+1) para cada par consecutivo."""
    out = []
    for i in range(len(g) - 1):
        c, n = g.iloc[i], g.iloc[i + 1]
        k = bd.get_loc(c.FPD)
        if rule in ("A1", "A2", "A3"):
            out.append([(bd[k - {"A1": 10, "A2": 5, "A3": 3}[rule]], 1.0)])
        elif rule in ("C3", "C5"):
            days = [bd[k - j] for j in ((7, 6, 5) if rule == "C3" else (9, 8, 7, 6, 5))]
            out.append([(d, 1.0 / len(days)) for d in days])
        else:  # B1 volume / B2 OI, publicados na manhã de t (referem-se a t-1)
            piv = piv_cvol if rule == "B1" else piv_oi
            day = bd[k - 3]
            for j in range(15, 2, -1):
                t = bd[k - j]
                a = piv.at[t, c.instrument_id] if (t in piv.index and c.instrument_id in piv.columns) else np.nan
                b = piv.at[t, n.instrument_id] if (t in piv.index and n.instrument_id in piv.columns) else np.nan
                if pd.notna(a) and pd.notna(b) and b > a:
                    day = t
                    break
            out.append([(day, 1.0)])
    return out


def build(product, rule, df, cal, bd):
    g = cal[cal["product"] == product].sort_values("expiration").reset_index(drop=True)
    d = df[df["product"] == product]
    S = d.pivot_table(index="date", columns="instrument_id", values="settle").reindex(bd)
    cv = d.pivot_table(index="date", columns="instrument_id", values="cvol_pub")
    oi = d.pivot_table(index="date", columns="instrument_id", values="oi_pub")
    ids = list(g.instrument_id)
    sched = roll_schedule(rule, g, bd, cv, oi)
    W = pd.DataFrame(0.0, index=bd, columns=ids)
    start = max(S[ids[0]].first_valid_index(), bd[0])
    w = np.zeros(len(ids)); w[0] = 1.0
    moves = {}
    for i, legs in enumerate(sched):
        for day, f in legs:
            moves.setdefault(day, []).append((i, f))
    log = []
    for t in bd[bd >= start]:
        for i, f in moves.get(t, []):
            w[i] -= f; w[i + 1] += f
            w[np.abs(w) < 1e-9] = 0.0          # resíduo de ponto flutuante das regras graduais
            w[np.abs(w - 1) < 1e-9] = 1.0
            log.append({"product": product, "rule": rule, "date": t, "from": g.raw_symbol[i], "to": g.raw_symbol[i + 1],
                        "frac": f, "FPD": g.FPD[i], "bd_to_FPD": bd.get_loc(g.FPD[i]) - bd.get_loc(t),
                        "front_id": ids[i], "next_id": ids[i + 1]})
        W.loc[t] = w
        if t >= g.FND.iloc[-1]:
            break
    W = W.loc[start:t]
    R = S.loc[W.index].pct_change(fill_method=None)
    Wl = W.shift(1)
    held_missing = ((Wl > 0) & R.isna()).sum().sum()
    r = (Wl * R.fillna(0)).sum(axis=1).iloc[1:]
    log = pd.DataFrame(log)
    # eventos de risco de entrega: posição > 0 em contrato no fim do dia >= FPD−2 (data-limite)
    risk = 0
    for i in range(len(g) - 1):
        lim = bd[bd.get_loc(g.FPD[i]) - 2]
        if g.instrument_id[i] in W.columns and (W.loc[W.index > lim, g.instrument_id[i]] > 0).any():
            risk += 1
    return r.rename(f"{product}_{rule}"), log, held_missing, risk


def cost_series(r, log, df, product, kind="spread", mult=1.0):
    """Custo por rolagem como fração do nocional (pré-registrado §8.4).
    kind='spread': 1 calendar spread (0,25 tick + 2 lados de taxa); 'legs': 2 outrights (0,5 tick cada) + taxas."""
    if log.empty:
        return pd.Series(0.0, index=r.index)
    cal = pd.read_parquet(PROC / "fut_calendar.parquet").set_index("instrument_id")
    st = df.set_index(["instrument_id", "date"]).settle
    c = pd.Series(0.0, index=r.index)
    for x in log.itertuples():
        tick, face = cal.at[x.front_id, "tick"], cal.at[x.front_id, "face"]
        px = st.get((x.front_id, x.date), np.nan)
        notional = px * face / 100
        tv = tick * face / 100
        per = (HS_SPR * tv * mult + 2 * FEE) if kind == "spread" else (2 * HS_OUT * tv * mult + 2 * FEE)
        if x.date in c.index and np.isfinite(notional):
            c[x.date] += x.frac * per / notional
    return c


def main():
    df, cal, bd = load()
    series, logs, chk = {}, [], []
    for p in ["ZT", "ZF", "ZN", "TN", "ZB", "UB"]:
        for rule in RULES:
            r, log, miss, risk = build(p, rule, df, cal, bd)
            series[(p, rule, "gross")] = r
            c = cost_series(r, log, df, p, "spread")
            series[(p, rule, "net")] = r - c
            if rule == "A2":
                series[(p, "D_legs", "net")] = r - cost_series(r, log, df, p, "legs")
                for m in (2, 3):
                    series[(p, f"A2_cost_x{m}", "net")] = r - cost_series(r, log, df, p, "spread", m)
            logs.append(log)
            chk.append({"product": p, "rule": rule, "days": len(r), "start": r.index[0].date(), "end": r.index[-1].date(),
                        "held_missing_settle": int(miss), "delivery_risk_events": risk, "rolls": len(log),
                        "cost_bp_yr": c.sum() / (len(r) / 252) * 1e4})
    R = pd.DataFrame(series)
    R.columns = pd.MultiIndex.from_tuples(R.columns, names=["product", "rule", "kind"])
    R.to_parquet(PROC / "fut_daily_xr.parquet")
    L = pd.concat(logs)
    L.to_csv(TABLES / "roll_log_rules.csv", index=False)
    C = pd.DataFrame(chk)
    C.to_csv(TABLES / "fut_series_checks.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220)
    print(C.to_string())


if __name__ == "__main__":
    main()
