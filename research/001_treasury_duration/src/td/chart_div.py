"""Gráfico: correlação móvel (36m) entre XR dos Treasuries e XR de ações, com meses de inflação alta."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .diversification import cpi_yoy_pit
from .load import load_ff_factors
from .paths import CHARTS
from .run_primary import load

INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
S1, S2, BAND = "#257de0", "#f47230", "#ececec"


def main(win=36):
    _, _, _, XR, _, _, _ = load(0.0)
    eq = load_ff_factors()["MKT_RF"]
    df = pd.concat([XR["5"], XR["30"], eq], axis=1, keys=["5", "30", "eq"], sort=True).loc[XR.index.min():eq.index.max()]
    rc5 = df["5"].rolling(win).corr(df["eq"])
    rc30 = df["30"].rolling(win, min_periods=win).corr(df["eq"])
    hi = (cpi_yoy_pit().reindex(df.index) > 0.05)

    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=200, facecolor=SURF)
    ax.set_facecolor(SURF)
    # faixas de inflação alta (CPI a/a > 5%, point-in-time)
    run = None
    for t, h in hi.items():
        if h and run is None:
            run = t
        if (not h) and run is not None:
            ax.axvspan(run, t, color=BAND, lw=0, zorder=0); run = None
    if run is not None:
        ax.axvspan(run, hi.index[-1], color=BAND, lw=0, zorder=0)
    ax.axhline(0, color=INK2, lw=0.8, zorder=1)
    ax.plot(rc5.index, rc5, color=S1, lw=2, zorder=3, label="Treasury 5Y")
    ax.plot(rc30.index, rc30, color=S2, lw=2, zorder=3, label="Treasury 30Y")
    ax.set_ylim(-1, 1)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    ax.set_ylabel("correlação 36m com ações (excesso sobre caixa)", color=INK2, fontsize=9)
    ax.set_title("A correlação Treasuries × ações muda de sinal: positiva até ~2000 e de novo desde 2022",
                 loc="left", color=INK, fontsize=12, pad=22)
    ax.text(0, 1.02, "Faixa cinza: meses com CPI a/a > 5% (dado conhecido na época). Sintéticos GSW; ações = Ken French Mkt-RF.",
            transform=ax.transAxes, color=INK2, fontsize=8.5)
    from matplotlib.patches import Patch
    h_, l_ = ax.get_legend_handles_labels()
    ax.legend(h_ + [Patch(facecolor=BAND, edgecolor=INK2, lw=0.5)], l_ + ["CPI a/a > 5%"], frameon=False,
              fontsize=8.5, loc="upper left", bbox_to_anchor=(0, -0.08), ncol=3)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    out = CHARTS / "div_rolling_corr_equity.png"
    fig.savefig(out, facecolor=SURF)
    print(out)


if __name__ == "__main__":
    main()
