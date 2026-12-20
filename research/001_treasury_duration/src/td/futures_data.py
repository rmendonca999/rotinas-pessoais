"""Camada C — dados Databento (GLBX.MDP3) -> painel diário de contratos individuais e calendário de rolagem.

Dados brutos (licença restrita; fora do Git) em data/raw/databento/. Saídas:
  data/processed/fut_daily.parquet      (fora do Git: deriva diretamente dos preços licenciados)
  data/processed/fut_contracts.parquet
  outputs/tables/roll_calendar.csv      (só datas e especificações públicas: versionado)

Convenções:
- Contrato = (instrument_id); o raw_symbol se repete a cada década (ZNU0 = set/2010 e set/2020).
- Settlement: stat_type 3, último registro por (instrumento, ts_ref) = data de pregão.
- Open interest e volume compensado (stat_type 9 e 6): publicados na manhã seguinte. Ficam no
  dia de PUBLICAÇÃO (`oi_pub`, `cvol_pub`) e também no dia de pregão a que se referem
  (`oi_ref`, `cvol_ref` = dia útil anterior à publicação). Decisões em t usam só `*_pub` até t.
- Dias úteis = dias com settlement de algum contrato de ZN (calendário efetivo da CBOT).
- FPD = 2º dia útil antes do 1º dia útil do mês de entrega. FND = último dia útil antes do mês
  de entrega. Rulebook CBOT cap. 18–20 (a conferir; site da CME bloqueado neste ambiente).
- TN (Ultra 10Y) só a partir de TNH6. Os 'TN' de 2010–2012 (meses G/K/Q/X) são outro produto e
  foram excluídos.
"""
import io

import numpy as np
import pandas as pd
import zstandard

from .paths import PROC, RAW, TABLES

DB = RAW / "databento"
PRODUCTS = ["ZT", "ZF", "ZN", "TN", "ZB", "UB"]
MONTH = {"H": 3, "M": 6, "U": 9, "Z": 12}


def _csv(name, **k):
    with open(DB / name, "rb") as f:
        return pd.read_csv(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f)), low_memory=False, **k)


def contracts():
    d = _csv("glbx_tsy_definition_2010-2026.csv.zst")
    f = d[(d.instrument_class == "F") & d.asset.isin(PRODUCTS)].copy()
    f["expiration"] = pd.to_datetime(f["expiration"]).dt.tz_localize(None)
    f["activation"] = pd.to_datetime(f["activation"]).dt.tz_localize(None)
    f = f.sort_values("ts_recv").drop_duplicates("instrument_id", keep="last")
    f["mcode"] = f.raw_symbol.str[-2]
    f = f[f.mcode.isin(list(MONTH))]
    f = f[~((f.asset == "TN") & (f.expiration < "2016-01-01"))]
    f["delivery_month"] = pd.PeriodIndex(f.expiration.dt.to_period("M"))
    bad = f[f.delivery_month.dt.month != f.mcode.map(MONTH)]
    assert bad.empty, bad[["raw_symbol", "expiration"]]
    keep = ["instrument_id", "raw_symbol", "asset", "expiration", "activation", "delivery_month",
            "min_price_increment", "unit_of_measure_qty"]
    return f[keep].rename(columns={"asset": "product", "unit_of_measure_qty": "face",
                                   "min_price_increment": "tick"}).reset_index(drop=True)


def daily(con):
    st = _csv("glbx_tsy_statistics_2010-2026.csv.zst",
              usecols=["ts_event", "ts_ref", "instrument_id", "price", "quantity", "stat_type"])
    st = st[st.instrument_id.isin(con.instrument_id)]
    s = st[st.stat_type == 3].dropna(subset=["ts_ref"]).copy()
    s["date"] = pd.to_datetime(s.ts_ref.str[:10])
    settle = s.groupby(["instrument_id", "date"]).price.last().rename("settle")
    pub = st[st.stat_type.isin([6, 9])].copy()
    pub["date"] = pd.to_datetime(pub.ts_event.str[:10])
    q = pub.groupby(["instrument_id", "date", "stat_type"]).quantity.last().unstack()
    q.columns = [{6: "cvol_pub", 9: "oi_pub"}[c] for c in q.columns]
    o = _csv("glbx_tsy_ohlcv-1d_2010-2026.csv.zst")
    o = o[o.instrument_id.isin(con.instrument_id)]
    o["date"] = pd.to_datetime(o.ts_event.str[:10])
    ov = o.groupby(["instrument_id", "date"]).volume.sum().rename("volume_utc_day")
    df = pd.concat([settle, q, ov], axis=1, sort=True).reset_index()
    df = df.merge(con[["instrument_id", "raw_symbol", "product", "delivery_month"]], on="instrument_id")
    return df


def calendar(con, df):
    zn = df[(df["product"] == "ZN") & df.settle.notna()]
    bdays = pd.DatetimeIndex(sorted(zn.date.unique()))
    rows = []
    for _, c in con.iterrows():
        m0 = c.delivery_month.to_timestamp()
        after = bdays[bdays >= m0]
        before = bdays[bdays < m0]
        if len(after) == 0 or len(before) < 3:
            continue
        first_bd = after[0]
        i = bdays.get_loc(first_bd)
        rows.append({**c.to_dict(), "first_bd_delivery": first_bd, "FPD": bdays[i - 2], "FND": bdays[i - 1]})
    cal = pd.DataFrame(rows)
    return cal, bdays


def main():
    con = contracts()
    df = daily(con)
    # listagens duplicadas do mesmo vencimento (ex.: ZNZ6 listado em 2015 e relistado em 2016):
    # fica o instrument_id com maior volume total
    vol = df.groupby("instrument_id").volume_utc_day.sum()
    con["vol"] = con.instrument_id.map(vol).fillna(0)
    con = con.sort_values("vol").drop_duplicates(["product", "delivery_month"], keep="last").drop(columns="vol")
    df = df[df.instrument_id.isin(con.instrument_id)]
    cal, bdays = calendar(con, df)
    # OI e volume no dia de pregão de referência (dia útil anterior à publicação)
    pos = np.searchsorted(bdays.values, df.date.values, side="left") - 1
    df["ref_date"] = pd.NaT
    ok = pos >= 0
    df.loc[ok, "ref_date"] = bdays.values[pos[ok]]
    df.to_parquet(PROC / "fut_daily.parquet")
    con.to_parquet(PROC / "fut_contracts.parquet")
    cal.to_parquet(PROC / "fut_calendar.parquet")
    pub = cal[["product", "raw_symbol", "delivery_month", "expiration", "FPD", "FND", "tick", "face"]].copy()
    pub["delivery_month"] = pub.delivery_month.astype(str)
    pub.sort_values(["product", "expiration"]).to_csv(TABLES / "roll_calendar.csv", index=False)
    print(df.shape, cal.shape)
    print(cal.groupby("product").agg(n=("raw_symbol", "size"), first=("delivery_month", "min"), last=("delivery_month", "max")))
    print(df.groupby("product").settle.count())


if __name__ == "__main__":
    main()


def register():
    """Acrescenta ao manifesto os arquivos Databento (SHA-256). Os arquivos não vão para o Git."""
    import csv
    import datetime as dt
    from .download import sha256
    from .paths import MANIFEST
    with open(MANIFEST) as f:
        rows = [r for r in csv.DictReader(f) if "databento" not in r["file"]]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files = sorted(DB.glob("glbx_tsy_*.csv.zst"))
    for p in files:
        rows.append({"source": "Databento GLBX.MDP3 (CME) via API; parents ZT,ZF,ZN,TN,ZB,UB",
                     "url": "https://hist.databento.com/v0/timeseries.get_range", "file": f"data/raw/databento/{p.name}",
                     "downloaded_utc": now, "bytes": p.stat().st_size, "sha256": sha256(p),
                     "license": "Databento/CME: uso interno; PROIBIDO redistribuir (não publicar)"})
    bbo = sorted((DB / "bbo1m_roll_windows").glob("*.csv.zst"))
    if bbo:
        import hashlib
        h = hashlib.sha256()
        for p in bbo:
            h.update(p.name.encode()); h.update(bytes.fromhex(sha256(p)))
        rows.append({"source": f"Databento GLBX.MDP3 bbo-1m, janelas FPD-15..FPD-2 ({len(bbo)} arquivos)",
                     "url": "https://hist.databento.com/v0/timeseries.get_range",
                     "file": "data/raw/databento/bbo1m_roll_windows/*", "downloaded_utc": now,
                     "bytes": sum(p.stat().st_size for p in bbo), "sha256": "sha256(nome+sha256 de cada arquivo)=" + h.hexdigest(),
                     "license": "Databento/CME: uso interno; PROIBIDO redistribuir (não publicar)"})
    with open(MANIFEST, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
