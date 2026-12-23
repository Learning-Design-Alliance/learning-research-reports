"""Structure-model generators of floor worlds: fit a model to a real skill graph, sample families of graphs from it.

QUEUE item 8 (studies/simulation/whole-model/QUEUE.md; David's graphon question, 13 Dec 2026, idea E). Floors so far
built their skill networks by hand (a Chung-Lu residual graph with expected degree 2 in the graphon screen, a fixed
4 x 4 skeleton in layered-knowledge-model and k3, rules for item geometry in atlas-reading). This module fits a
structure model to real fitted structure (an expert tree, an LLM similarity graph, the top pairs of K16's module-state
correlations) and samples new graphs of any size from it, so that a floor can be run on a family of worlds shaped like
the real ones. Validation: studies/learners/forest-and-trees/structure-worlds/ (does a sampled world reproduce the
real graph's degree, clustering, block and spectral statistics, and does a floor give the same verdict on sampled
worlds as on its hand-built ones?). Methods: studies/learners/forest-and-trees/METHODS-REVIEW.md 1.1-1.5 and the
addendum in that study's METHODS-ADDENDUM.md.

MODELS (fit(A, kind) -> Fitted; every model is a graphon W(x, y) with an empirical latent distribution):
  er      Erdos-Renyi: P = p. The null baseline (the floor check's model that must fail on clustered graphs).
  chunglu degree only: P_ij = w_i w_j / sum(w). The hand-built screen's family. A new node's w is drawn from a
          resampled node's posterior expected degree under a Poisson-mixture NPMLE of the observed degrees
          (degree_posterior), not the observed degree itself (that adds Poisson noise twice).
  sbm     stochastic block model: regularised spectral clustering (Qin & Rohe 2013; tau = mean degree), k-means on
          row-normalised eigenvectors of largest magnitude, K in 1..K_MAX chosen by BIC on the profile edge likelihood
          (ICL without its label-entropy term, which chose K = 1 on planted 4-block sparse graphs: _bic_pen).
          P_ij = B[z_i, z_j], B the block edge densities (block averaging, METHODS-REVIEW 1.1).
  dcsbm   degree-corrected SBM (Karrer & Newman 2011): the same clustering, K by the same BIC on the Poisson DC
          likelihood, P_ij = theta_i theta_j omega[z_i, z_j], theta_i = expected degree / block degree sum, omega =
          block edge-end counts; expected degrees drawn from the NPMLE posterior as for chunglu.
  rdpg    random dot product graph, adjacency spectral embedding (METHODS-REVIEW 1.5, adopted): X = U_d |L_d|^.5 on
          the d largest POSITIVE eigenvalues, d by the Zhu-Ghodsi (2006) profile-likelihood elbow; P = clip(X X^T).
  grdpg   generalised RDPG (Rubin-Delanchy et al. 2022; METHODS-REVIEW 1.5, test first): the d eigenvalues of largest
          MAGNITUDE with their signs, P = clip(X I_pq X^T). Trees and other bipartite-like graphs need the negative part.
  ns      neighbourhood smoothing (Zhang, Levina & Zhu 2017; METHODS-REVIEW 1.3, test first): distance
          d(i,i') = max_{k != i,i'} |(A^2)_ik - (A^2)_i'k| / n, neighbourhood = the h-quantile, h = sqrt(log n / n),
          P_ij = mean over i' in N(i) of A_i'j, symmetrised.

SAMPLING (Fitted.sample(n, rng, edges=None)): n latent positions are drawn WITH REPLACEMENT from the fitted nodes'
positions (block label, degree weight, embedding row or node index): the graphon with the fitted empirical latent law,
which is what lets one real graph generate a family of new ones of any size. P is then rescaled (bisection on c in
min(c P, 1)) so that the expected number of edges keeps the source's MEAN DEGREE at the new size (edges=None: sparse
scaling, edges ~ n, as every hand-built floor graph has), or
exactly `edges` when given (edges=False keeps the fitted P unscaled). Rescaling is applied to every model alike:
clipping a low-rank P at 0 loses mass on sparse graphs (an RDPG of rank 2 on a 72-edge LLM graph kept about 40% of
its edges unscaled), and every floor sets its own density anyway; a model is judged on the shape of its graphs. The adjacency is symmetric, binary, with an empty
diagonal. Self-pairs of duplicated latent positions are ordinary pairs (i != j), not loops.

STATISTICS (graph_stats(A)), the realism check's set (degree, clustering, block and spectral, QUEUE item 8):
  mean_deg, sd_deg, max_deg, isolated (share of degree 0), giant (largest component share), transitivity
  (3 x triangles / connected triples), clustering (mean local clustering, 0 below degree 2: networkx's convention),
  modularity (Louvain, networkx, seed 0: a partition found without any generator's blocks), lam1, lam2 (the two largest
  adjacency eigenvalues), lam_min (the smallest: -lam1 for a bipartite graph such as a tree).

WEIGHTED INPUTS. A correlation matrix (K16's module_state_corr) is turned into a graph by top_pairs(C, m): the m
largest off-diagonal values, NaN pairs never chosen. A rank rule is unchanged by any uniform shrinkage of the
correlations toward 0; it is not unchanged by shrinkage that differs by module (METHODS-ADDENDUM.md).

Invariants (tests: shared/test_structure_worlds.py, Hypothesis): every sample is symmetric, binary, with a zero diagonal
and the requested size; every fitted P lies in [0, 1]; rescaling hits the requested expected edge count; sampling is
deterministic given the seed; a fit is equivariant under relabelling the nodes (P of a permuted graph is the permuted
P) for er, chunglu and rdpg/grdpg (spectral, up to the eigen-solver's tolerance); graph_stats is invariant under
relabelling; a tree has transitivity 0 and lam_min = -lam1; a complete graph has transitivity 1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

K_MAX = 10
D_MAX = 10
KINDS = ("er", "chunglu", "sbm", "dcsbm", "rdpg", "grdpg", "ns")
STATS = ("mean_deg", "sd_deg", "max_deg", "isolated", "giant", "transitivity", "clustering", "modularity",
         "lam1", "lam2", "lam_min")


# ------------------------------------------------------------------------------------------------ inputs
def as_adjacency(n: int, edges) -> np.ndarray:
    """Undirected simple graph on n nodes from (i, j) index pairs (direction and duplicates dropped, loops ignored)."""
    A = np.zeros((n, n), np.uint8)
    for i, j in edges:
        if i != j:
            A[i, j] = A[j, i] = 1
    return A


def from_labelled_edges(edges, nodes=None) -> tuple[np.ndarray, list]:
    """Adjacency from labelled (a, b) edges; nodes defaults to every label seen, sorted as strings."""
    nodes = sorted({str(x) for e in edges for x in e} | set(map(str, nodes or [])), key=lambda s: (len(s), s))
    ix = {v: i for i, v in enumerate(nodes)}
    return as_adjacency(len(nodes), [(ix[str(a)], ix[str(b)]) for a, b in edges]), nodes


def top_pairs(C, m: int) -> np.ndarray:
    """Graph of the m largest off-diagonal entries of a symmetric matrix (NaN never chosen; ties by index order)."""
    C = np.asarray(C, float)
    n = C.shape[0]
    iu = np.triu_indices(n, 1)
    v = C[iu]
    ok = np.where(~np.isnan(v))[0]
    order = ok[np.argsort(-v[ok], kind="stable")][:m]
    A = np.zeros((n, n), np.uint8)
    A[iu[0][order], iu[1][order]] = 1
    return A | A.T


# ------------------------------------------------------------------------------------------------ statistics
def graph_stats(A) -> dict:
    import networkx as nx
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    A = np.asarray(A, np.float64)
    n = A.shape[0]
    d = A.sum(1)
    A2 = A @ A
    tri_i = (A2 * A).sum(1) / 2                         # triangles at each node
    pairs_i = d * (d - 1) / 2
    trans = float(tri_i.sum() / pairs_i.sum()) if pairs_i.sum() > 0 else 0.0   # 3 x triangles / triples
    loc = np.where(pairs_i > 0, tri_i / np.maximum(pairs_i, 1), 0.0)
    _, lab = connected_components(csr_matrix(A), directed=False)
    giant = float(np.bincount(lab).max() / n)
    if d.sum() > 0:
        G = nx.from_numpy_array(A)
        comms = nx.community.louvain_communities(G, seed=0)
        mod = float(nx.community.modularity(G, comms))
    else:
        mod = 0.0
    ev = np.linalg.eigvalsh(A)
    return {"mean_deg": float(d.mean()), "sd_deg": float(d.std()), "max_deg": float(d.max()),
            "isolated": float((d == 0).mean()), "giant": giant, "transitivity": trans,
            "clustering": float(loc.mean()), "modularity": mod,
            "lam1": float(ev[-1]), "lam2": float(ev[-2]) if n > 1 else 0.0, "lam_min": float(ev[0])}


# ------------------------------------------------------------------------------------------------ fitting helpers
def _kmeans(Y, K, seed, restarts=10):
    from scipy.cluster.vq import kmeans2
    best, best_in = None, np.inf
    for r in range(restarts):
        if K == 1:
            return np.zeros(len(Y), int)
        _, lab = kmeans2(Y, K, minit="++", seed=seed + r)
        cen = np.array([Y[lab == k].mean(0) if (lab == k).any() else np.zeros(Y.shape[1]) for k in range(K)])
        inertia = ((Y - cen[lab]) ** 2).sum()
        if inertia < best_in - 1e-12:
            best, best_in = lab, inertia
    # relabel by first appearance so labels do not depend on k-means's numbering
    _, first = np.unique(best, return_index=True)
    order = np.argsort(first)
    remap = np.empty(K, int)
    remap[np.unique(best)[order]] = np.arange(len(order))
    return remap[best]


def spectral_blocks(A, K, seed=0) -> np.ndarray:
    """Regularised spectral clustering (Qin & Rohe 2013): eigenvectors of D_tau^-1/2 A D_tau^-1/2 of largest
    magnitude, rows normalised, k-means."""
    A = np.asarray(A, float)
    n = len(A)
    if K <= 1:
        return np.zeros(n, int)
    d = A.sum(1)
    tau = max(d.mean(), 1e-9)
    s = 1 / np.sqrt(d + tau)
    L = s[:, None] * A * s[None, :]
    w, V = np.linalg.eigh(L)
    idx = np.argsort(-np.abs(w), kind="stable")[:K]
    Y = V[:, idx]
    Y = Y / np.maximum(np.linalg.norm(Y, axis=1, keepdims=True), 1e-12)
    return _kmeans(Y, K, seed)


def _block_counts(A, z, K):
    Z = np.eye(K)[z]
    M = Z.T @ A @ Z                                     # edge ends between blocks (diagonal counts each edge twice)
    nk = Z.sum(0)
    pairs = np.outer(nk, nk) - np.diag(nk)              # ordered pairs i != j
    return M, nk, pairs


def _sbm_ll(A, z, K):
    """Profile edge log-likelihood of the Bernoulli SBM (no label-entropy term: see _bic_pen)."""
    M, nk, pairs = _block_counts(A, z, K)
    B = np.where(pairs > 0, M / np.maximum(pairs, 1), 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = M * np.log(np.where(B > 0, B, 1)) + (pairs - M) * np.log(np.where(B < 1, 1 - B, 1))
    return t.sum() / 2, B                               # unordered pairs


def _dc_ll(A, z, K):
    """Karrer-Newman profile edge log-likelihood of the Poisson DC-SBM."""
    M, nk, _ = _block_counts(A, z, K)
    kap = M.sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(M > 0, M * np.log(M / np.maximum(np.outer(kap, kap), 1e-300)), 0)
    return t.sum() / 2, M, kap


def _bic_pen(K, n):
    """BIC on the edge likelihood: K(K+1)/2 block parameters over n(n-1)/2 pairs. ICL (Daudin et al. 2008) adds the
    label entropy sum n_k log(n_k / n) (about -n log K); on graphs with about one edge per node that term outweighs the
    block signal (14 Dec 2026: on a planted K = 4 DCSBM floor graph, 146 nodes, 164 edges, ICL chose K = 1 although
    the 4-block edge likelihood was 135 nats higher), so it is dropped."""
    return K * (K + 1) / 4 * math.log(n * (n - 1) / 2)


def poisson_npmle(d, grid_size: int = 120, iters: int = 400):
    """Kiefer-Wolfowitz NPMLE of a Poisson mixture on a fixed grid (EM on the weights): the law G of expected degrees
    whose Poisson mixture best fits the observed degrees. Returns (grid, weights)."""
    from scipy.stats import poisson
    d = np.asarray(d, float)
    grid = np.linspace(0, max(d.max() * 1.5, 1.0), grid_size)
    grid[0] = 1e-6
    L = poisson.pmf(d[:, None], grid[None, :])          # nodes x grid
    w = np.full(grid_size, 1 / grid_size)
    for _ in range(iters):
        R = L * w
        R /= np.maximum(R.sum(1, keepdims=True), 1e-300)
        w = R.mean(0)
    return grid, w


def degree_posterior(d):
    """Per node, the posterior of its expected degree given its observed degree under the NPMLE prior. Drawing a new
    node's expected degree from a resampled node's posterior gives, averaged over nodes, the prior G, so new degrees
    follow the fitted Poisson mixture (the observed degree law) instead of the observed degrees plus a second dose of
    Poisson noise: plugging in observed degrees nearly doubled the isolated share on the planted floor graphs
    (.29 against .14)."""
    from scipy.stats import poisson
    grid, w = poisson_npmle(d)
    R = poisson.pmf(np.asarray(d, float)[:, None], grid[None, :]) * w
    R /= np.maximum(R.sum(1, keepdims=True), 1e-300)
    return grid, np.cumsum(R, 1)


def zhu_ghodsi(vals, d_max=D_MAX) -> int:
    """Profile-likelihood elbow of sorted non-negative values (Zhu & Ghodsi 2006); returns d >= 1."""
    v = np.sort(np.asarray(vals, float))[::-1][:max(d_max + 1, 2)]
    p = len(v)
    if p < 3:
        return 1
    best, bd = -np.inf, 1
    for q in range(1, p):
        a, b = v[:q], v[q:]
        mu1, mu2 = a.mean(), b.mean()
        s2 = (((a - mu1) ** 2).sum() + ((b - mu2) ** 2).sum()) / max(p - 2, 1)
        s2 = max(s2, 1e-12)
        ll = (-((a - mu1) ** 2).sum() - ((b - mu2) ** 2).sum()) / (2 * s2) - p / 2 * math.log(s2)
        if ll > best:
            best, bd = ll, q
    return int(min(bd, d_max))


# ------------------------------------------------------------------------------------------------ fitted model
@dataclass
class Fitted:
    kind: str
    n: int
    edges: int
    params: dict = field(default_factory=dict)

    def P(self, lat) -> np.ndarray:
        """Edge probabilities among nodes with latent positions `lat`: an index array into the source's nodes (the
        plug-in: observed degrees as expected degrees), or latent()'s dict, which for chunglu and dcsbm carries expected
        degrees drawn from each node's NPMLE posterior."""
        idx, lam = (lat["idx"], lat.get("lam")) if isinstance(lat, dict) else (np.asarray(lat), None)
        p = self.params
        k = self.kind
        if k == "er":
            P = np.full((len(idx), len(idx)), p["p"])
        elif k == "chunglu":
            w = p["w"][idx] if lam is None else lam
            P = np.outer(w, w) / max(p["w"].sum(), 1e-12)
        elif k == "sbm":
            z = p["z"][idx]
            P = p["B"][np.ix_(z, z)]
        elif k == "dcsbm":
            z = p["z"][idx]
            th = p["theta"][idx] if lam is None else lam / np.maximum(p["kappa"][z], 1e-12)
            P = np.outer(th, th) * p["omega"][np.ix_(z, z)]
        elif k in ("rdpg", "grdpg"):
            X = p["X"][idx]
            P = (X * p["sign"]) @ X.T
        elif k == "ns":
            P = p["P"][np.ix_(idx, idx)]
        else:
            raise ValueError(k)
        P = np.clip(P, 0, 1)
        np.fill_diagonal(P, 0)
        return P

    def latent(self, n: int, rng) -> dict:
        idx = rng.integers(0, self.n, n)
        out = {"idx": idx}
        if "cdf" in self.params:
            u = rng.random(n)
            cdf = self.params["cdf"][idx]
            g = (cdf < u[:, None]).sum(1)
            out["lam"] = self.params["grid"][np.minimum(g, len(self.params["grid"]) - 1)]
        return out

    def sample(self, n: int | None = None, rng=None, edges: float | None = None, return_P: bool = False):
        rng = np.random.default_rng(rng)
        n = self.n if n is None else n
        idx = self.latent(n, rng)
        P = self.P(idx)
        if edges is None:                                # keep the source's mean degree at any size (sparse scaling)
            edges = self.edges * n / max(self.n, 1)
        if edges is not False:
            P = scale_to_edges(P, min(edges, int((np.triu(P, 1) > 0).sum())))
        U = rng.random((n, n))
        A = np.triu(U < P, 1)
        A = (A | A.T).astype(np.uint8)
        return (A, P) if return_P else A

    def summary(self) -> dict:
        s = {"kind": self.kind, "n": self.n, "edges": self.edges}
        for key in ("K", "d", "signature"):
            if key in self.params:
                s[key] = self.params[key]
        return s


def expected_edges(P) -> float:
    return float(np.triu(P, 1).sum())


def scale_to_edges(P, m: float, iters: int = 80) -> np.ndarray:
    """min(c P, 1) with c chosen so that the expected number of edges (upper triangle) is m. Raises if m exceeds what
    the support of P can hold (the number of pairs with P > 0)."""
    U = np.triu(P, 1)
    support = (U > 0).sum()
    if m > support:
        raise ValueError(f"{m} edges asked of a P with {support} pairs in its support")
    if m <= 0:
        return np.zeros_like(P)
    lo, hi = 0.0, 1.0
    while np.minimum(hi * U, 1).sum() < m:
        hi *= 2
    for _ in range(iters):
        mid = (lo + hi) / 2
        if np.minimum(mid * U, 1).sum() < m:
            lo = mid
        else:
            hi = mid
    c = hi
    Q = np.minimum(c * P, 1)
    np.fill_diagonal(Q, 0)
    return Q


def fit(A, kind: str, seed: int = 0, K: int | None = None, d: int | None = None) -> Fitted:
    A = np.asarray(A, float)
    assert A.ndim == 2 and A.shape[0] == A.shape[1] and (A == A.T).all() and not np.diag(A).any()
    n = len(A)
    m = int(A.sum() / 2)
    deg = A.sum(1)
    if kind == "er":
        return Fitted(kind, n, m, {"p": m / (n * (n - 1) / 2)})
    if kind == "chunglu":
        grid, cdf = degree_posterior(deg)
        return Fitted(kind, n, m, {"w": deg.copy(), "grid": grid, "cdf": cdf})
    if kind in ("sbm", "dcsbm"):
        Ks = [K] if K else range(1, min(K_MAX, max(1, n // 5)) + 1)
        best = None
        for k in Ks:
            z = spectral_blocks(A, k, seed)
            kk = int(z.max()) + 1
            if kind == "sbm":
                ll, B = _sbm_ll(A, z, kk)
                crit = ll - _bic_pen(kk, n)
                par = {"z": z, "B": B, "K": kk}
            else:
                ll, M, kap = _dc_ll(A, z, kk)
                crit = ll - _bic_pen(kk, n)
                theta = np.where(kap[z] > 0, deg / np.maximum(kap[z], 1e-12), 0)
                omega = np.where(M > 0, M, 0)
                par = {"z": z, "theta": theta, "omega": omega, "K": kk, "kappa": kap}
            if best is None or crit > best[0] + 1e-9:
                best = (crit, par)
        if kind == "dcsbm":
            best[1]["grid"], best[1]["cdf"] = degree_posterior(deg)
        return Fitted(kind, n, m, best[1])
    if kind in ("rdpg", "grdpg"):
        w, V = np.linalg.eigh(A)
        if kind == "rdpg":
            pos = np.where(w > 1e-9)[0][::-1]
            dd = d or zhu_ghodsi(w[pos])
            idx = pos[:dd]
        else:
            order = np.argsort(-np.abs(w), kind="stable")
            dd = d or zhu_ghodsi(np.abs(w[order]))
            idx = order[:dd]
        X = V[:, idx] * np.sqrt(np.abs(w[idx]))
        sign = np.sign(w[idx])
        return Fitted(kind, n, m, {"X": X, "sign": sign, "d": int(len(idx)),
                                   "signature": [int((sign > 0).sum()), int((sign < 0).sum())]})
    if kind == "ns":
        A2 = A @ A / n
        D = np.zeros((n, n))
        for i in range(n):
            diff = np.abs(A2[i][None, :] - A2)          # rows i' ; columns k
            diff[:, i] = 0
            diff[np.arange(n), np.arange(n)] = 0        # k != i'
            D[i] = diff.max(1)
        h = math.sqrt(math.log(n) / n)
        P = np.zeros((n, n))
        for i in range(n):
            q = np.quantile(np.delete(D[i], i), h)
            nb = np.where(D[i] <= q)[0]
            P[i] = A[nb].mean(0)
        P = (P + P.T) / 2
        np.fill_diagonal(P, 0)
        return Fitted(kind, n, m, {"P": P, "h": h})
    raise ValueError(kind)


def cap_degree(A, cap: int, rng) -> np.ndarray:
    """Drop edges, visiting them in random order, so that no node exceeds `cap` (graphon_worlds.geometry's rule)."""
    iu = np.array(np.where(np.triu(A, 1))).T
    rng.shuffle(iu)
    d = np.zeros(len(A), int)
    B = np.zeros_like(A)
    for i, j in iu:
        if d[i] < cap and d[j] < cap:
            B[i, j] = B[j, i] = 1
            d[i] += 1
            d[j] += 1
    return B


def sample_edge_matched(f: Fitted, n: int, m: int, rng, cap: int | None = None, max_tries: int = 40):
    """A sample with exactly m edges after an optional degree cap: rescale P upward until the capped sample holds at
    least m edges, then drop random edges down to m. Raises if no rescaling reaches m."""
    rng = np.random.default_rng(rng)
    idx = f.latent(n, rng)
    P0 = f.P(idx)
    support = int((np.triu(P0, 1) > 0).sum())
    target = float(m)
    for _ in range(max_tries):
        P = scale_to_edges(P0, min(target, support))
        A = np.triu(rng.random((n, n)) < P, 1)
        A = (A | A.T).astype(np.uint8)
        if cap is not None:
            A = cap_degree(A, cap, rng)
        e = int(A.sum() // 2)
        if e >= m:
            iu = np.array(np.where(np.triu(A, 1))).T
            drop = rng.choice(len(iu), e - m, replace=False)
            for i, j in iu[drop]:
                A[i, j] = A[j, i] = 0
            return A
        if target >= support:
            break
        target = min(support, target * max(1.05, m / max(e, 1)))
    raise ValueError(f"cannot reach {m} edges (support {support}, cap {cap})")


# ------------------------------------------------------------------------------------------------ several views, one space
# ROSETTA (QUEUE 12; studies/learners/rosetta/METHODS-REVIEW.md 2.1, 2.2, 2.4). Several n x n views of one node set are
# modelled as X_k = a_k + node effects + Z W_k Z^T + U_k D_k U_k^T + noise: a shared configuration Z read with view
# weights W_k (INDSCAL / multiple RDPG), a view-specific part, and noise. A view's SHARE is the R^2 of its double-centred
# off-diagonal entries on Z W_k Z^T with W_k fitted (d weights and an intercept). Invariants (shared/test_structure_worlds.py):
# shared_structure's views are symmetric with a zero diagonal and unit off-diagonal variance; a view planted at share 1
# has true share >= .99 (n >= 25; >= .95 from n = 15, the excluded diagonal) and shares are ordered as planted; sampling is deterministic given the seed; indscal_r2 is
# invariant under relabelling the nodes of the view and Z together; double_centre removes additive node effects.
def _offdiag(n):
    return ~np.eye(n, dtype=bool)


def double_centre(X, M=None, iters: int = 30) -> np.ndarray:
    """Remove a grand mean and additive node effects (X_ij - mu - r_i - r_j) fitted on the observed off-diagonal
    entries (M: boolean mask of observed entries; NaN entries are unobserved), then scale to unit variance. Returns
    the centred matrix with NaN where unobserved and on the diagonal. The symmetric part of X is taken."""
    X = np.asarray(X, float)
    X = (X + X.T) / 2
    n = len(X)
    M = (np.isfinite(X) if M is None else (np.asarray(M, bool) & np.isfinite(X))) & _offdiag(n)
    M = M & M.T
    Y = np.where(M, X, 0.0)
    cnt = M.sum(1)
    mu = Y[M].mean() if M.any() else 0.0
    r = np.zeros(n)
    for _ in range(iters):
        R = np.where(M, Y - mu - r[:, None] - r[None, :], 0.0)
        r = r + .5 * np.where(cnt > 0, R.sum(1) / np.maximum(cnt, 1), 0.0)
        mu = np.where(M, Y - r[:, None] - r[None, :], 0.0).sum() / max(M.sum(), 1)
    out = np.where(M, Y - mu - r[:, None] - r[None, :], np.nan)
    sd = float(np.nanstd(out[M])) if M.any() else 1.0
    return out / (sd if sd > 0 else 1.0)


def indscal_r2(X, Z, adjusted: bool = False):
    """R^2 of a double-centred view X (NaN = unobserved) on the INDSCAL form a + sum_m w_m Z_im Z_jm, fitted by least
    squares over the observed upper-triangle entries. Returns (R^2, [a, w_1..w_d]). adjusted: the adjusted R^2."""
    n = len(X)
    Z = np.asarray(Z, float)
    Z = Z - Z.mean(0)          # the views are double-centred, so the regressors are node-centred too
    iu = np.triu_indices(n, 1)
    x = X[iu]
    ok = np.isfinite(x)
    x = x[ok]
    F = np.column_stack([np.ones(int(ok.sum()))] + [(Z[iu[0], m] * Z[iu[1], m])[ok] for m in range(Z.shape[1])])
    beta = np.linalg.lstsq(F, x, rcond=None)[0]
    ss = float(((x - x.mean()) ** 2).sum())
    r2 = 1 - float(((x - F @ beta) ** 2).sum()) / ss if ss > 0 else 0.0
    if adjusted:
        r2 = 1 - (1 - r2) * (len(x) - 1) / max(len(x) - F.shape[1], 1)
    return float(r2), beta


def mase(views, d: int) -> np.ndarray:
    """Multiple adjacency spectral embedding (Arroyo et al.): each double-centred view (NaN filled with 0) gives its d
    eigenvectors of largest magnitude (signed, as the generalised RDPG); they are concatenated and the d leading left
    singular vectors, scaled by sqrt(n), are the shared configuration Z (n x d)."""
    cols = []
    for X in views:
        Y = np.nan_to_num(np.asarray(X, float), nan=0.0)
        vals, vecs = np.linalg.eigh((Y + Y.T) / 2)
        cols.append(vecs[:, np.argsort(-np.abs(vals))[:d]])
    U = np.linalg.svd(np.hstack(cols), full_matrices=False)[0]
    return U[:, :d] * np.sqrt(len(U))


def shared_structure(n: int, shares: dict, rng, d: int = 4, r: int = 3, Z=None) -> dict:
    """Worlds for ROSETTA's floor: views of one shared configuration with a KNOWN shared fraction each.

    Z (n x d) is the shared configuration (given, e.g. latent positions sampled from a Fitted model of a real graph,
    or N(0, 1) when None). View k's shared signal is Z diag(w_k) Z^T with w_k ~ U(.5, 1.5)^d (weights differ across
    views, as INDSCAL's uniqueness needs); its specific signal is U_k U_k^T with U_k ~ N(0, 1)^(n x r). Both are
    double-centred to unit variance and mixed, V_k = sqrt(s_k) S_k + sqrt(1 - s_k) P_k, and re-standardised. Returns a
    dict with keys Z, views (k -> V_k, diagonal 0), weights (k -> w_k) and true_share (k -> indscal_r2(V_k, Z))."""
    rng = np.random.default_rng(rng)
    Z = rng.normal(size=(n, d)) if Z is None else np.asarray(Z, float)[:, :d]
    d = Z.shape[1]
    out = dict(Z=Z, views={}, weights={}, true_share={})
    for k, s in shares.items():
        assert 0.0 <= s <= 1.0, (k, s)
        w = rng.uniform(.5, 1.5, d)
        S = np.nan_to_num(double_centre(Z @ np.diag(w) @ Z.T))
        U = rng.normal(size=(n, r))
        P = np.nan_to_num(double_centre(U @ U.T))
        V = np.nan_to_num(double_centre(np.sqrt(s) * S + np.sqrt(1 - s) * P))
        out["views"][k] = V
        out["weights"][k] = w
        out["true_share"][k] = indscal_r2(np.where(_offdiag(n), V, np.nan), Z)[0]
    return out
