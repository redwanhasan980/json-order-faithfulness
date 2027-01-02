"""Paired question-cluster bootstrap, equivalence tests and Holm adjustment (PROPOSAL.md section 8.7).

Whole question groups are resampled with replacement, keeping every row and both conditions of a group
together. The difference is reported in percentage points.
"""

import numpy as np


def cluster_bootstrap(groups, first, second, n_boot: int = 10_000, seed: int = 0, strata=None) -> dict:
    """Mean of first minus second over items, with a 95% percentile interval from resampled groups.

    first and second are paired 0/1 (or real) outcomes for the same items; groups gives each item's
    question group. With strata (for example the dataset of each item, when datasets are pooled), groups
    are resampled within each stratum, so every resample keeps each stratum's number of groups."""
    diff = np.asarray(first, dtype=float) - np.asarray(second, dtype=float)
    if strata is None:
        strata, keys = np.zeros(len(diff), dtype=int), np.asarray(groups)
    else:
        strata = np.asarray(strata)
        keys = np.array([f"{s}\x00{g}" for s, g in zip(strata, groups)])
    labels, first_index, index = np.unique(keys, return_index=True, return_inverse=True)
    sums = np.bincount(index, weights=diff, minlength=len(labels))
    counts = np.bincount(index, minlength=len(labels)).astype(float)
    label_strata = strata[first_index]
    rng = np.random.default_rng(seed)
    boot_sums, boot_counts = np.zeros(n_boot), np.zeros(n_boot)
    for stratum in np.unique(label_strata):
        members = np.flatnonzero(label_strata == stratum)
        draws = members[rng.integers(0, len(members), size=(n_boot, len(members)))]
        boot_sums += sums[draws].sum(axis=1)
        boot_counts += counts[draws].sum(axis=1)
    boot = boot_sums / boot_counts
    estimate = diff.mean()
    low, high = np.percentile(boot, [2.5, 97.5])
    return {"estimate_pp": 100 * estimate, "ci_low_pp": 100 * low, "ci_high_pp": 100 * high,
            "n_items": int(len(diff)), "n_groups": int(len(labels)), "boot_pp": 100 * boot}


def equivalence(boot_pp, margin_pp: float = 2.0) -> dict:
    """Two one-sided percentile-bootstrap tests against -margin and +margin, and a test for zero."""
    boot_pp = np.asarray(boot_pp)
    p_lower = float(np.mean(boot_pp <= -margin_pp))
    p_upper = float(np.mean(boot_pp >= margin_pp))
    p_zero = float(min(1.0, 2 * min(np.mean(boot_pp <= 0), np.mean(boot_pp >= 0))))
    return {"p_tost": max(p_lower, p_upper), "p_lower": p_lower, "p_upper": p_upper, "p_difference": p_zero}


def holm(p_values: dict) -> dict:
    """Holm step-down adjusted p-values for a family of tests."""
    ordered = sorted(p_values.items(), key=lambda pair: pair[1])
    adjusted, running = {}, 0.0
    for rank, (name, p) in enumerate(ordered):
        running = max(running, min(1.0, (len(ordered) - rank) * p))
        adjusted[name] = running
    return adjusted


def projected_half_width(dev_half_width_pp: float, dev_groups: int, test_groups: int) -> float:
    """Interval half-width expected on the test split if the per-group variance matches development."""
    return dev_half_width_pp * (dev_groups / test_groups) ** 0.5
