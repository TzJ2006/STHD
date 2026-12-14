"""Experimental mean-field cell calling with type-specific depth estimates."""

import numpy as np
from numba import njit, prange

from STHD import model
from STHD.qcmask import grid_neighbors


@njit(parallel=True, fastmath=True)
def _update(F, P, out, row, col, weight, depth, log_rate, bias, inverse_temp):
    """Synchronous Potts update. All threads read P and write distinct rows of out."""
    for i in prange(len(F)):
        for t in range(F.shape[1]):
            out[i, t] = F[i, t] + depth[i] * log_rate[t] + bias[t]
        for k in range(row[i], row[i + 1]):
            j = col[k]
            for t in range(F.shape[1]):
                out[i, t] += weight[k] * P[j, t]
        peak = out[i, 0]
        for t in range(1, F.shape[1]):
            peak = max(peak, out[i, t])
        total = 0.0
        for t in range(F.shape[1]):
            value = np.exp((out[i, t] - peak) * inverse_temp)
            out[i, t] = value
            total += value
        for t in range(F.shape[1]):
            out[i, t] /= total


@njit
def _moments(P, depth):
    """Accumulate type mass and two depth moments without promoting all P to double."""
    stats = np.zeros((3, P.shape[1]), dtype=np.float64)
    for i in range(len(P)):
        for t in range(P.shape[1]):
            p = np.float64(P[i, t])
            stats[0, t] += p
            stats[1, t] += depth[i] * p
            stats[2, t] += depth[i] ** 2 * p
    return stats


def _prior(P, depth):
    # One pseudo-spot at the patch mean keeps rare types well defined.
    mass, first, second = _moments(P, depth)
    mass += 1
    mean = depth.mean()
    rate = (first + mean) / mass
    variance = (second + mean**2) / mass - rate**2
    # Downweight the Poisson depth term in overdispersed tissue.
    dispersion = np.average(variance / (rate + 0.1), weights=mass)
    scale = 1.0 / max(1, dispersion)
    return scale * np.log(rate + 0.01), 0.5 * np.log(mass) - scale * rate


def _expression(sample):
    """Score normalized reference profiles, allowing for diffuse transcripts."""
    counts, depth, _, totals = model._counts(sample)
    background = totals / totals.sum()
    profiles = model._profiles(sample, 0.01, None, totals)
    # The reference holds only the selected genes, so each type's profile sums
    # to a different value. Scoring the profiles rescaled to 1 favours types
    # with a small sum (on crop10, cE05 over cE03, against the proliferation
    # markers). Put the scale back, with its Poisson rate term, as model.loglik.
    scale = np.asarray(sample.lambda_cell_type_by_gene_matrix, dtype="float64").sum(1)
    rate = np.outer(depth + 0.1, scale)
    step = max(1, len(depth) // 2048)

    # Estimate background on a systematic subsample. Gene capture differences
    # can look like ambient RNA. A mixture of the same reference and its own
    # background cannot explain a large mismatch in aggregate gene frequencies.
    subset = counts[::step]

    def log_profile(fraction):
        mixed = (1 - fraction) * profiles + fraction * background
        return np.log(mixed).T + np.log(scale)

    clean = log_profile(0)
    scores = subset @ clean - rate[::step]
    mass = np.bincount(
        scores.argmax(1),
        weights=np.asarray(subset.sum(1)).ravel(),
        minlength=len(profiles),
    )
    expected = mass @ profiles
    expected = (expected + 0.001) / (expected.sum() + 0.001 * len(expected))
    mismatch = np.sum(background * np.log(background / expected))
    if mismatch < 0.15:
        likelihood = {0: scores.max(1).mean()}
        for fraction in (0.1, 0.3):
            mixed = subset @ log_profile(fraction) - rate[::step]
            likelihood[fraction] = mixed.max(1).mean()
        ambient = max(likelihood, key=likelihood.get)
    else:
        ambient = 0

    if not ambient:
        return np.asarray(counts @ clean - rate, dtype=np.float32), depth

    # A roughly constant number of incoming reads has a larger effect at
    # shallow spots. Bin fractions to keep the sparse matrix products cheap.
    fraction = ambient * depth.mean() / np.maximum(depth, 1)
    levels = np.array([0.08, 0.2, 0.4, 0.65, 0.85])
    group = np.abs(fraction[:, None] - levels).argmin(1)
    F = np.empty((len(depth), len(profiles)), dtype=np.float32)
    for i, level in enumerate(levels):
        rows = group == i
        if rows.any():
            F[rows] = counts[rows] @ log_profile(level) - rate[rows]
    return F, depth


def infer(sample):
    """Alternate spatial updates with estimates of type abundance and depth."""
    graph = grid_neighbors(sample.adata, 2)
    weight = np.where(graph.data == 1, 1.8, 0.36).astype("float32")
    F, depth = _expression(sample)
    P = np.empty_like(F)
    scratch = np.empty_like(F)
    model._softmax(F, P, scratch)
    # Start with soft assignments and sharpen the final probability estimate.
    for iteration, inverse_temp in enumerate([0.6] * 3 + [1.0] * 8 + [1.6]):
        if iteration in (0, 2, 5, 8):
            log_rate, bias = _prior(P, depth)
        _update(
            F,
            P,
            scratch,
            graph.indptr,
            graph.indices,
            weight,
            depth,
            log_rate,
            bias,
            inverse_temp,
        )
        P, scratch = scratch, P
    return P
