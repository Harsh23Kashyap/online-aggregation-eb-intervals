"""Running confidence intervals for online AVG under two retrieval plans.

Reimplements equations (1) and (3) of Hellerstein, Haas and Wang (SIGMOD 1997)
and the index-striding schedule of their Section 3.2.3, on a synthetic table.
"""
import math

import numpy as np

TOTAL_ROWS = 1_547_606
N_GROUPS = 16
SIZE_L = 925_596
SIZE_S = 15_619
GROUP_L = 0
GROUP_S = 1
GRADE_LO = 0.0
GRADE_HI = 4.0
Z_95 = 1.959963984540054


def group_sizes():
    rest = TOTAL_ROWS - SIZE_L - SIZE_S
    k = N_GROUPS - 2
    each = math.ceil(rest / k)
    others = [each] * (k - 1) + [rest - each * (k - 1)]
    return np.array([SIZE_L, SIZE_S] + others, dtype=np.int64)


def group_means():
    return 2.6 + 0.8 * np.arange(N_GROUPS) / (N_GROUPS - 1)


def make_table(seed, variant="lowvar"):
    """Return (group id, grade) arrays, rows in storage order (grouped)."""
    rng = np.random.default_rng(seed)
    sizes = group_sizes()
    mus = group_means()
    gid = np.repeat(np.arange(N_GROUPS), sizes)
    mu_row = mus[gid]
    if variant == "lowvar":
        vals = np.clip(np.round(rng.normal(mu_row, 0.6), 1), GRADE_LO, GRADE_HI)
    elif variant == "maxvar":
        vals = np.where(rng.random(gid.size) < mu_row / GRADE_HI, GRADE_HI, GRADE_LO)
    else:
        raise ValueError(variant)
    return gid, vals


def hoeffding_halfwidth(n, p=0.95, a=GRADE_LO, b=GRADE_HI):
    """Equation (1): conservative interval, valid for every n >= 1."""
    n = np.asarray(n, dtype=float)
    return (b - a) * np.sqrt(np.log(2.0 / (1.0 - p)) / (2.0 * n))


def hoeffding_n_for(target, p=0.95, a=GRADE_LO, b=GRADE_HI):
    return int(math.ceil((b - a) ** 2 * math.log(2.0 / (1.0 - p)) / (2.0 * target ** 2)))


def running_mean_var(x):
    """Prefix mean and unbiased prefix variance for n = 1..len(x)."""
    x = np.asarray(x, dtype=float)
    n = np.arange(1, x.size + 1, dtype=float)
    s1 = np.cumsum(x)
    s2 = np.cumsum(x * x)
    mean = s1 / n
    with np.errstate(invalid="ignore", divide="ignore"):
        var = np.where(n > 1, (s2 - n * mean * mean) / (n - 1), np.nan)
    return mean, np.maximum(var, 0.0)


def clt_halfwidth(var, n, z=Z_95):
    """Equation (3): large-sample interval from the sample variance."""
    return z * np.sqrt(var / np.asarray(n, dtype=float))


def eb_halfwidth(var, n, p=0.95, a=GRADE_LO, b=GRADE_HI):
    """Two-sided empirical Bernstein bound (Maurer and Pontil 2009, Theorem 4, delta split over both tails)."""
    n = np.asarray(n, dtype=float)
    log_term = math.log(4.0 / (1.0 - p))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.sqrt(2.0 * var * log_term / n) + 7.0 * (b - a) * log_term / (3.0 * (n - 1.0))


def stride_counts(sizes, n_total):
    """Tuples per group after n_total fetches of an equal-weight round robin over non-exhausted groups."""
    sizes = np.asarray(sizes, dtype=np.int64)
    if n_total >= sizes.sum():
        return sizes.copy()
    order = np.sort(sizes)
    remaining = n_total
    level = 0
    active = sizes.size
    for s in order:
        need = (s - level) * active
        if need > remaining:
            break
        remaining -= need
        level = s
        active -= 1
    full, extra = divmod(remaining, active)
    counts = np.minimum(sizes, level + full)
    # leftover fetches go to the first groups in round-robin order that are still active
    open_idx = np.flatnonzero(sizes > level + full)
    counts[open_idx[:extra]] += 1
    return counts


def sequential_counts(gid_in_scan_order, checkpoints):
    """Tuples per group among the first N rows of a random-order scan, for each N."""
    out = np.zeros((len(checkpoints), N_GROUPS), dtype=np.int64)
    for i, n in enumerate(checkpoints):
        out[i] = np.bincount(gid_in_scan_order[:n], minlength=N_GROUPS)
    return out
