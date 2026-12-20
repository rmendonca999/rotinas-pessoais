"""Inferência (protocolo §14.3): HAC Newey-West, bootstrap estacionário, Ledoit-Wolf, Holm."""
import numpy as np
import pandas as pd
from arch.bootstrap import StationaryBootstrap, optimal_block_length
from arch.covariance.kernel import Bartlett
from scipy import stats as st

MIN_LAG = 12


def nw_lag(x):
    """Lag de Newey-West (1994, bandwidth automático, kernel Bartlett), com mínimo de 12."""
    bw = Bartlett(np.asarray(x, float), bandwidth_method="newey-west").bandwidth
    return int(max(MIN_LAG, np.ceil(bw)))


def hac_lrv(x, lag):
    """Variância de longo prazo (Bartlett) de x (T,) ou (T,k)."""
    x = np.asarray(x, float)
    if x.ndim == 1:
        x = x[:, None]
    x = x - x.mean(0)
    T = len(x)
    s = x.T @ x / T
    for l in range(1, lag + 1):
        w = 1 - l / (lag + 1)
        g = x[l:].T @ x[:-l] / T
        s += w * (g + g.T)
    return s


def mean_test(x, alternative="greater"):
    """Teste HAC para a média. Retorna média, erro-padrão, t, p (unilateral/bilateral), lag."""
    x = np.asarray(pd.Series(x).dropna(), float)
    lag = nw_lag(x)
    se = np.sqrt(hac_lrv(x, lag)[0, 0] / len(x))
    t = x.mean() / se
    if alternative == "greater":
        p = 1 - st.norm.cdf(t)
    elif alternative == "less":
        p = st.norm.cdf(t)
    else:
        p = 2 * (1 - st.norm.cdf(abs(t)))
    return dict(mean=x.mean(), se=se, t=t, p=p, lag=lag, n=len(x))


def wald_zero(X):
    """Wald conjunto H0: médias = 0 (HAC). X: (T,k)."""
    X = np.asarray(X, float)
    lag = max(nw_lag(X[:, j]) for j in range(X.shape[1]))
    V = hac_lrv(X, lag) / len(X)
    m = X.mean(0)
    w = float(m @ np.linalg.solve(V, m))
    return dict(means=m, wald=w, p=1 - st.chi2.cdf(w, X.shape[1]), lag=lag, n=len(X))


def block_length(x):
    """Bloco esperado do bootstrap estacionário (Politis-White 2004 + correção PPW 2009)."""
    return float(optimal_block_length(np.asarray(x, float))["stationary"].iloc[0])


def boot_ci(x, func, block, reps=10000, alpha=0.10, seed=1):
    bs = StationaryBootstrap(block, np.asarray(x, float), seed=seed)
    vals = np.array([func(d[0][0]) for d in bs.bootstrap(reps)])
    return np.quantile(vals, [alpha / 2, 1 - alpha / 2]), vals


def sharpe(x, periods=12):
    x = np.asarray(x, float)
    return x.mean() / x.std(ddof=1) * np.sqrt(periods)


# ---------------- Ledoit & Wolf (2008) ----------------
def _lw_parts(r1, r2):
    mu1, mu2 = r1.mean(), r2.mean()
    g1, g2 = (r1 ** 2).mean(), (r2 ** 2).mean()
    s1, s2 = np.sqrt(g1 - mu1 ** 2), np.sqrt(g2 - mu2 ** 2)
    delta = mu1 / s1 - mu2 / s2
    grad = np.array([g1 / s1 ** 3, -g2 / s2 ** 3, -mu1 / (2 * s1 ** 3), mu2 / (2 * s2 ** 3)])
    y = np.column_stack([r1 - mu1, r2 - mu2, r1 ** 2 - g1, r2 ** 2 - g2])
    return delta, grad, y


def lw_hac(r1, r2):
    """Teste HAC (delta method) da diferença de Sharpe mensal. Retorna delta (mensal), se, z."""
    r1, r2 = np.asarray(r1, float), np.asarray(r2, float)
    delta, grad, y = _lw_parts(r1, r2)
    lag = max(nw_lag(r1), nw_lag(r2))
    psi = hac_lrv(y, lag)
    se = np.sqrt(grad @ psi @ grad / len(r1))
    return dict(delta=delta, se=se, z=delta / se)


def lw_boot(r1, r2, block, reps=10000, seed=7, chunk=500):
    """Bootstrap circular por blocos studentizado (LW 2008, §3.2). p unilateral H1: delta>0
    e p bilateral. Bloco b inteiro; T truncado a múltiplo de b no estimador de variância."""
    r1, r2 = np.asarray(r1, float), np.asarray(r2, float)
    T = len(r1)
    b = int(max(1, round(block)))
    l = T // b
    Tb = l * b
    hac = lw_hac(r1, r2)
    d0, se0 = hac["delta"], hac["se"]
    rng = np.random.default_rng(seed)
    stat_one, stat_two = [], []
    for start in range(0, reps, chunk):
        n = min(chunk, reps - start)
        starts = rng.integers(0, T, size=(n, l))
        idx = (starts[:, :, None] + np.arange(b)[None, None, :]) % T     # (n,l,b)
        idx = idx.reshape(n, Tb)
        a, c = r1[idx], r2[idx]
        mu1, mu2 = a.mean(1), c.mean(1)
        g1, g2 = (a ** 2).mean(1), (c ** 2).mean(1)
        s1, s2 = np.sqrt(g1 - mu1 ** 2), np.sqrt(g2 - mu2 ** 2)
        dstar = mu1 / s1 - mu2 / s2
        grad = np.stack([g1 / s1 ** 3, -g2 / s2 ** 3, -mu1 / (2 * s1 ** 3), mu2 / (2 * s2 ** 3)], 1)
        y = np.stack([a - mu1[:, None], c - mu2[:, None], a ** 2 - g1[:, None], c ** 2 - g2[:, None]], 2)
        zeta = y.reshape(n, l, b, 4).sum(2) / np.sqrt(b)                 # (n,l,4)
        psi = np.einsum("nli,nlj->nij", zeta, zeta) / l
        se = np.sqrt(np.einsum("ni,nij,nj->n", grad, psi, grad) / Tb)
        stat_one.append((dstar - d0) / se)
        stat_two.append(np.abs(dstar - d0) / se)
    s1_, s2_ = np.concatenate(stat_one), np.concatenate(stat_two)
    t0 = d0 / se0
    return dict(delta_monthly=d0, delta_annual=d0 * np.sqrt(12), se_hac=se0, block=b,
                p_one=(np.sum(s1_ >= t0) + 1) / (reps + 1),
                p_two=(np.sum(s2_ >= abs(t0)) + 1) / (reps + 1))


def holm(pvals: dict, alpha=0.05):
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    out, running = {}, 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        out[k] = running
    return {k: dict(p=pvals[k], p_holm=out[k], reject=out[k] < alpha) for k in pvals}
