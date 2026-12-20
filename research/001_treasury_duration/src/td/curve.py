"""Curva Svensson (GSW) e precificação de títulos com cupom.

Convenções:
- Parâmetros GSW (BETA0..3 em %, TAU1, TAU2 em anos); zero yields em % composição contínua.
- Tempo em anos = dias corridos / 365.25 (aproximação de ACT/ACT, documentada).
- Preço sujo por 100 de face; cupons semestrais (c/2 por período).
"""
import numpy as np


def svensson_zero(params, tau):
    """Zero yield contínuo (%) para maturidade(s) tau (anos). params: (b0,b1,b2,b3,t1,t2)."""
    b0, b1, b2, b3, t1, t2 = params
    tau = np.maximum(np.asarray(tau, dtype=float), 1e-8)
    x1 = tau / t1
    e1 = np.exp(-x1)
    f1 = (1 - e1) / x1
    y = b0 + b1 * f1 + b2 * (f1 - e1)
    if b3 is not None and np.isfinite(b3) and b3 != 0 and t2 is not None and np.isfinite(t2) and t2 > 0:
        x2 = tau / t2
        e2 = np.exp(-x2)
        y = y + b3 * ((1 - e2) / x2 - e2)
    return y


def discount(params, tau):
    tau = np.asarray(tau, dtype=float)
    return np.exp(-svensson_zero(params, tau) / 100.0 * tau)


def cashflow_times(maturity, freq=2):
    """Tempos (anos) dos fluxos de um título recém-emitido com maturidade exata `maturity`."""
    n = int(round(maturity * freq))
    return np.arange(1, n + 1) / freq


def par_coupon(params, maturity, freq=2):
    """Cupom anual (decimal) que faz o título de maturidade exata valer 100 (sujo = limpo)."""
    t = cashflow_times(maturity, freq)
    d = discount(params, t)
    return freq * (1 - d[-1]) / d.sum()


def price(params, coupon, times, freq=2):
    """Preço sujo (por 100) de fluxos remanescentes em `times` (>0), cupom anual `coupon`."""
    times = np.asarray(times, dtype=float)
    times = times[times > 1e-10]
    if times.size == 0:
        return 0.0
    d = discount(params, times)
    cf = np.full(times.shape, 100.0 * coupon / freq)
    cf[-1] += 100.0
    return float((cf * d).sum())


def price_ytm(coupon, times, ytm_cont, freq=2):
    """Implementação independente (A-REPL): preço descontando todos os fluxos a uma taxa única contínua."""
    times = np.asarray(times, dtype=float)
    times = times[times > 1e-10]
    cf = np.full(times.shape, 100.0 * coupon / freq)
    cf[-1] += 100.0
    return float((cf * np.exp(-ytm_cont * times)).sum())


def fisher_weil_duration(params, coupon, times, freq=2):
    """Duration de Fisher-Weil: sensibilidade (em anos) a choque paralelo nos zeros contínuos.
    DV01 por 100 de valor = duration * preço * 1e-4."""
    times = np.asarray(times, dtype=float)
    times = times[times > 1e-10]
    d = discount(params, times)
    cf = np.full(times.shape, 100.0 * coupon / freq)
    cf[-1] += 100.0
    pv = cf * d
    return float((times * pv).sum() / pv.sum())
