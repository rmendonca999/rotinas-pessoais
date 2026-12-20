"""Leitores das fontes brutas (data/raw) -> pandas, com cache Parquet em data/processed."""
import io
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pandas as pd

from .paths import RAW, PROC


def load_gsw() -> pd.DataFrame:
    """Curva GSW diária: parâmetros Svensson + zero yields publicados (SVENYxx, % cont. comp.)."""
    cache = PROC / "gsw.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    # o cabeçalho de dados começa na linha que inicia com 'Date,'
    with open(RAW / "gsw_feds200628.csv") as f:
        lines = f.readlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("Date,"))
    df = pd.read_csv(io.StringIO("".join(lines[start:])), na_values=["NA", "-999.99"])
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date").sort_index()
    keep = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"] + [f"SVENY{m:02d}" for m in range(1, 31)]
    df = df[keep].dropna(subset=["BETA0", "BETA1", "BETA2", "TAU1"])
    df.to_parquet(cache)
    return df


def load_h15(series=("RIFSGFSM03_N.B", "RIFSPFF_N.B", "RIFLGFCY10_N.B")) -> pd.DataFrame:
    """Séries H.15 (diárias, dias úteis) a partir do pacote SDMX. Valores em % a.a.
    RIFSGFSM03_N.B: T-bill 3M mercado secundário (taxa de DESCONTO);
    RIFSPFF_N.B: EFFR; RIFLGFCY10_N.B: CMT 10Y."""
    cache = PROC / "h15.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    with zipfile.ZipFile(RAW / "h15_package.zip") as z:
        xml = z.read("H15_data.xml")
    out = {}
    for _, el in ET.iterparse(io.BytesIO(xml), events=("end",)):
        if el.tag.endswith("Series") and el.get("SERIES_NAME") in series:
            name = el.get("SERIES_NAME")
            vals = {}
            for obs in el:
                v = obs.get("OBS_VALUE")
                if v is None or obs.get("OBS_STATUS", "A") not in ("A",):
                    continue
                vals[obs.get("TIME_PERIOD")] = float(v)
            out[name] = pd.Series(vals)
            el.clear()
    df = pd.DataFrame(out)
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    df.to_parquet(cache)
    return df


def load_ff_factors() -> pd.DataFrame:
    """Ken French: Mkt-RF, SMB, HML, RF mensais (em decimal). Índice = fim do mês."""
    with zipfile.ZipFile(RAW / "ff_factors_monthly.zip") as z:
        txt = z.read(z.namelist()[0]).decode("latin-1")
    lines = txt.splitlines()
    hdr = next(i for i, l in enumerate(lines) if l.strip().startswith(",Mkt-RF"))
    rows = []
    for l in lines[hdr + 1:]:
        p = [x.strip() for x in l.split(",")]
        if len(p) < 5 or not (p[0].isdigit() and len(p[0]) == 6):
            break
        rows.append(p[:5])
    df = pd.DataFrame(rows, columns=["ym", "MKT_RF", "SMB", "HML", "RF"])
    df.index = pd.to_datetime(df["ym"], format="%Y%m") + pd.offsets.MonthEnd(0)
    return df.drop(columns="ym").astype(float) / 100.0


def load_acm() -> pd.DataFrame:
    """ACM: yields ajustados, term premium (ACMTPxx) e retorno esperado; mensal (fim do mês)."""
    df = pd.read_excel(RAW / "acm_term_premium.xls", sheet_name="ACM Monthly")
    df["DATE"] = pd.to_datetime(df["DATE"], format="%d-%b-%Y")
    df = df.set_index("DATE")
    df.index = df.index + pd.offsets.MonthEnd(0)
    return df
