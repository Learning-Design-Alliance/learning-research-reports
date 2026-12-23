"""A control has to be the size of the thing it controls for.

Twice in one study a control cut was built too small to do its job, and both times it passed
inspection because it was *semantically* right — it removed text that carried none of the construct,
which is the hard part — while being far too little text to rule out the confound it existed to
rule out.

    explanation-object pilot   control removed 147 characters; the treatments removed up to 971.
                               It showed that removing 147 characters is harmless and said nothing
                               about removing 971. Corrected mid-study with a 582-character version.

    explanation-object n=20    control removed 64 characters on average; the treatments removed 410
                               and 343 and 1358. Same mistake, three hours later, in the next
                               script, after the first one had been written up as a lesson.

Writing the lesson down did not prevent repeating it, so it is an assertion now rather than a habit.
The check is arithmetic and takes a second: compare the size of each control perturbation against
the size of the treatment perturbations it is meant to control for.

**`covers` is the part worth reading.** A single ratio hides the case this study actually had, where
one treatment (removing every Evidence span) was three times larger than anything available to
control it. That treatment is not controlled, whatever the median says, and a write-up that does not
admit it is overclaiming. So the report names uncovered treatments individually and the caller has
to say something about them.
"""

from __future__ import annotations

import numpy as np

__all__ = ["ControlTooSmall", "check_control_scale", "matched_blocks", "matched_derangement", "match_balance", "substitute_matched"]

#: a control smaller than this fraction of the median treatment is not testing the confound
MIN_RATIO = 0.5


class ControlTooSmall(AssertionError):
    """Raised when a control perturbation is too small to rule out what it is there to rule out."""


def check_control_scale(sizes: dict[str, float], controls, *, min_ratio: float = MIN_RATIO,
                        strict: bool = True) -> dict:
    """Is each control big enough to stand in for the treatments?

    `sizes` maps every condition to the magnitude of its perturbation in whatever unit the study
    perturbs in — characters removed, items dropped, tokens added. `controls` names which of them
    are controls.

    Compared against the MEDIAN treatment rather than the largest, because requiring a control as
    big as the biggest treatment is often impossible: in `explanation-object` nothing but the
    evidence spans themselves ran to 1358 characters. The largest treatments are then reported as
    uncovered instead of quietly failing the whole check.
    """
    controls = set(controls)
    missing = controls - set(sizes)
    if missing:
        raise ControlTooSmall(f"no size recorded for control(s): {', '.join(sorted(missing))}")
    treat = {k: float(v) for k, v in sizes.items() if k not in controls}
    ctrl = {k: float(v) for k, v in sizes.items() if k in controls}
    if not treat or not ctrl:
        raise ControlTooSmall("need at least one treatment and one control to compare")

    ordered = sorted(treat.values())
    mid = len(ordered) // 2
    median = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
    biggest = max(ctrl.values())

    ratios = {k: (v / median if median else float("inf")) for k, v in ctrl.items()}
    ok = any(r >= min_ratio for r in ratios.values())
    covers = {k: biggest >= min_ratio * v for k, v in treat.items()}
    uncovered = sorted(k for k, v in covers.items() if not v)

    lines = [f"control scale: median treatment {median:.0f}, "
             + ", ".join(f"{k} {ctrl[k]:.0f} ({ratios[k]:.2f}x)" for k in sorted(ctrl))]
    if uncovered:
        lines.append(f"   NOT COVERED by any control at {min_ratio:g}x: "
                     + ", ".join(f"{k} {treat[k]:.0f}" for k in uncovered)
                     + " -- say so in the write-up rather than implying otherwise")
    report = "\n".join(lines)

    if strict and not ok:
        raise ControlTooSmall(
            f"every control is under {min_ratio:g}x the median treatment perturbation "
            f"({median:.0f}). " + ", ".join(f"{k}={ctrl[k]:.0f}" for k in sorted(ctrl))
            + ". A control this small shows only that a small change is harmless and cannot rule "
              "out that a large one moves the instrument by size alone.")
    return dict(ok=ok, median_treatment=median, ratios=ratios, covers=covers,
                uncovered=uncovered, report=report)


# ------------------------------------------------------------------------------------------------ matched derangement
# A derangement of node labels (a null map) is a control for a map only if a deranged neighbour set looks like a real one
# in everything the map is not about. Family matching on coverage alone left an authored map's neighbour sets shaped
# differently in exposure (answers per unit, timing), and the transfer battery's MOD-NEAR and LLM-NEAR passed in 8 and 6
# of 50 floor worlds without their structure (studies/measurement/transfer-battery, AMENDMENT 1). These functions match
# every node to its replacement on several exposure covariates at once and can forbid replacements that would keep the
# map's own structure (a unit sent into its own module relabels nothing). matched_derangement matches units on their
# population exposure; substitute_matched matches each target's own neighbours, learner by learner, and is the control
# the battery adopted (null2.py, AMENDMENT 2). Families (2)-(5) use substitute_matched.

def _std(X):
    X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    sd = X.std(0)
    return (X - X.mean(0)) / np.where(sd > 0, sd, 1.0)


def matched_blocks(X, block: int = 6) -> np.ndarray:
    """Partition nodes into blocks of `block` to 2 * block - 1 nodes that are close on every column of X (standardised):
    a k-d partition that splits each cell at its median on the column with the widest spread. Deterministic. Returns a
    block id per node."""
    Z = _std(X)
    lab = np.zeros(len(Z), int)
    nxt = [1]

    def split(ix):
        if len(ix) < 2 * block:
            lab[ix] = nxt[0]
            nxt[0] += 1
            return
        c = int(np.argmax(Z[ix].max(0) - Z[ix].min(0)))
        o = ix[np.argsort(Z[ix, c], kind="stable")]
        h = len(o) // 2
        split(o[:h])
        split(o[h:])
    split(np.arange(len(Z)))
    return lab


def matched_derangement(X, rng, block: int = 6, forbid=None, tries: int = 2000) -> np.ndarray:
    """A permutation p with no fixed point in which every node i is replaced by p[i], a node in i's matched block (close
    on every covariate in X) and, where possible, not a pair forbidden by `forbid` (n x n bool, e.g. same module).
    Within each block the draw is uniform over the derangements that respect `forbid` (rejection sampling); a block where
    none is found in `tries` draws keeps the draw with fewest forbidden pairs (match_balance reports them)."""
    lab = matched_blocks(X, block)
    n = len(lab)
    p = np.arange(n)
    for b in np.unique(lab):
        ix = np.flatnonzero(lab == b)
        if len(ix) < 2:
            continue
        best, bad = None, None
        for _ in range(tries):
            s = rng.permutation(ix)
            if np.any(s == ix):
                continue
            k = int(forbid[ix, s].sum()) if forbid is not None else 0
            if best is None or k < bad:
                best, bad = s, k
            if k == 0:
                break
        if best is None:                          # no derangement drawn (cannot happen for len >= 2 in practice):
            o = rng.permutation(ix)                 # a cyclic shift of a random order has no fixed point
            m = dict(zip(o, np.roll(o, 1)))
            best = np.array([m[i] for i in ix])
        p[ix] = best
    return p


def match_balance(X, perm, forbid=None) -> dict:
    """How well a permutation matches: per covariate, the mean |x_i - x_perm(i)| in SD units, against the same for a
    uniform random permutation (expected, computed exactly over all pairs); fixed points; forbidden pairs kept."""
    Z = _std(X)
    d = np.abs(Z - Z[perm]).mean(0)
    rnd = np.array([np.abs(Z[:, c][:, None] - Z[:, c][None, :]).mean() for c in range(Z.shape[1])])
    out = {"mean_abs_sd": d.tolist(), "random_mean_abs_sd": rnd.tolist(), "ratio": (d / np.where(rnd > 0, rnd, 1)).tolist(),
           "fixed_points": int((perm == np.arange(len(perm))).sum())}
    if forbid is not None:
        out["forbidden_pairs"] = int(forbid[np.arange(len(perm)), perm].sum())
    return out


def substitute_matched(vals, nbr, cand, cells, rng):
    """Per-row exposure-matched substitution: the control for a neighbour score in a prediction study.

    Rows are prediction targets (a learner's first attempt on a unit B), columns are units. nbr[t] marks the real
    neighbours of B that learner t has met (the score is a mean of vals over them); cand[t] the units the learner has
    met that may stand in for them (not B, not B's real neighbours, nothing that shares the map's own structure with B);
    cells a list of stratum arrays, finest first (cells[l][t, a]: unit a's exposure stratum for that learner at that
    moment, e.g. answers so far x time since last answered, then coarser versions). Each real neighbour is replaced by a
    distinct candidate drawn at random from the same row and the finest level whose stratum still has an unused
    candidate. Neighbours left after the coarsest level take the mean of the row's unused candidates (or of all its
    candidates); a row with no candidate keeps its real neighbours (the control then equals the real score there, which
    can only cost power).

    Returns (sum of the stand-ins' vals per row, number of real neighbours per row, how many neighbours were matched at
    each level and by each fallback). The null score is sum / count with the real indicator, so every row keeps its real
    neighbour count. A label derangement cannot do this: on targets chosen because the real map has a met neighbour, it
    leaves many with none (the transfer battery: 63-84% of rows kept one; studies/measurement/transfer-battery/NULL2.md)."""
    vals = np.asarray(vals, float)
    nbr = np.asarray(nbr, bool)
    cand = np.asarray(cand, bool)
    if not isinstance(cells, (list, tuple)):
        cells = [cells]
    nt, n = vals.shape
    k_all = nbr.sum(1)
    tot = np.zeros(nt)
    # one random order of the candidates and one of the neighbours per row; within a stratum the first `take` in that
    # order are drawn (uniform, distinct), found by a running count instead of a sort per stratum
    oc = np.argsort(rng.random(vals.shape), axis=1)
    on = np.argsort(rng.random(vals.shape), axis=1)
    tc = lambda a: np.take_along_axis(a, oc, 1)  # noqa: E731
    tn = lambda a: np.take_along_axis(a, on, 1)  # noqa: E731
    vc, cc_all = tc(vals), tc(cand)
    used = np.zeros_like(cc_all)
    rem = tn(nbr)
    fb = {f"level{l}": 0 for l in range(len(cells))}
    for l, cell in enumerate(cells):
        cellc, celln = tc(cell), tn(cell)
        for c in np.unique(celln[rem]):
            r = np.flatnonzero((rem & (celln == c)).any(1))      # only the rows with a neighbour left in this stratum
            inb = rem[r] & (celln[r] == c)
            av = cc_all[r] & ~used[r] & (cellc[r] == c)
            take = np.minimum(inb.sum(1), av.sum(1))
            if not take.any():
                continue
            pick = av & (np.cumsum(av, 1) <= take[:, None])
            tot[r] += (vc[r] * pick).sum(1)
            used[r] |= pick
            rem[r] &= ~(inb & (np.cumsum(inb, 1) <= take[:, None]))
            fb[f"level{l}"] += int(take.sum())
    left = rem.sum(1)
    free = cc_all & ~used
    nu_ = free.sum(1)
    nc = cc_all.sum(1)
    m_unused = np.where(nu_ > 0, (vc * free).sum(1) / np.maximum(nu_, 1), np.nan)
    m_all = np.where(nc > 0, (vc * cc_all).sum(1) / np.maximum(nc, 1), np.nan)
    fill = np.where(nu_ > 0, m_unused, m_all)
    real_left = (tn(vals) * rem).sum(1)
    tot += np.where(left > 0, np.where(nc > 0, left * np.nan_to_num(fill), real_left), 0.0)
    fb["mean_fill"] = int(left[nc > 0].sum())
    fb["kept_real"] = int(left[nc == 0].sum())
    return tot, k_all, fb
