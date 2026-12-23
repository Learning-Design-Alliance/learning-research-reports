"""
The LearnerSim half of the KTL observing-system simulation experiment (`osse.py`'s docstring is the registration).
This module decides nothing: it runs one family's protocol on a branch of a warmed LearnerSim world under one world
setting and returns, per learner, every design's observed statistics and the world's target values.

WORLD. LearnerSim dev d8f9dce (PINNED), release defaults. A warm world is `build(seed)` run through school days to day
START_DAY (the curriculum then teaching MATHS position 1, as readback-designs). Components are MATHS positions:
c0, c1 (taught and practised by day 50), c2, c3 (not yet taught). HYPER edge 0 is (c0, c1), edge 1 is (c1, c2, c3).

FAMILIES (the protocol's practice phase; four sessions on school days 0-3, `school_day()` between them):
  DUR       six attempts a session on c1's three practised items (no lessons; as paired-worlds and readback-designs).
  ROUTE     as DUR; in world A a share AI_SHARE of the practice attempts (each learner and attempt drawn from the
            study's own stream) is answered by an external route (support ANSWER_AI: right .95, no learning), unlogged.
  XFER      as DUR; world A has LearnerSim's direct transfer on (XFER 1): gains on c1 pass to c1's HYPER partners.
  PRE-DIR   a targeted lesson on c2 (session 0) and six attempts on c2's practised items (sessions 0, 1), then a lesson on
            c3 (session 2) and six attempts on c3's (sessions 2, 3); PREREQ_GATE 2 with one link (A: c2 before c3).
  PRE-GATE  as PRE-DIR; c3 has two prerequisites, c1 and c2, weight 1 each; A: P2 (conjunctive soft minimum,
            PREREQ_GATE 2); B: P1r (the weighted share, compensatory, PREREQ_GATE 1).
Every attempt is unaided (support NONE, hints off) except where a design or world says otherwise.

DESIGNS (each adds B_PROBE = 12 answers per learner to the practice log's 24; a probe is an attempt with learning on,
so a probe also teaches, which the laws compared here include: the dx/ finding):
  LOG      two more practice sessions (school days 4, 5) exactly like the practice phase's (PRE-*: one on each
           component, in the taught order): the status-quo channel, extended.
  DELAY    after a week with no school (+7 calendar days: decay, then the clock moved), 12 attempts cycling the target
           components' three fixed items (the practised ones where the family practised that component).
  NOVEL    the same week later, 12 never-seen items of the target components (split evenly).
  PAIRED   the same week later, 6 unaided and 6 assisted (support HINT) never-seen items, alternating, split evenly.
  INTEG    the same week later, 12 composite (integrated) items of the family's HYPER edge.
  PREPOST  6 never-seen items of the target components before the first practice session (day 0) and 6 more the
           week after the practice phase.
  ORDER    (PRE-* only) LOG with the two lessons' order assigned at random: half the learners (a fixed permutation)
           are taught c3 first, then c2; the record carries the learner's order group.
Target components: DUR, ROUTE {c1}; XFER {c2}; PRE-DIR {c2, c3}; PRE-GATE {c3}. HYPER edge: DUR, ROUTE 0; others 1.

TARGETS (per learner, read from the world's state, never from the record): T_dur, theta/L of c1 a week after the
practice phase (DUR, ROUTE); T_xfer, theta/L of c2 then (XFER; spillover is its difference from the twin's own
start-to-end gain); T_c2, T_c3 likewise (PRE-*). The structural targets (direction, gate form) are world-level.

The world's own random stream drives the learners; the ROUTE draw has its own stream ([seed, 9311]). Each run is
written to its own file by osse.py and a rerun skips it.
"""
from __future__ import annotations

import os
import pickle
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

PINNED = "d8f9dce9d0c2115601ed06729a6a58fd74da0a66"   # LearnerSim dev, after #548 (KTL Lean observation ties)
START_DAY, S, J, B_PROBE, WEEK = 50, 4, 6, 12, 5     # WEEK: school days in a calendar week (calendar +7)
SPLIT_SEED = 20261218
AI_SHARE = 0.30
FAMILIES = ("DUR", "ROUTE", "XFER", "PRE-DIR", "PRE-GATE")
DESIGNS = ("LOG", "DELAY", "NOVEL", "PAIRED", "INTEG", "PREPOST", "ORDER")
POS = {"c0": 0, "c1": 1, "c2": 2, "c3": 3}


def designs_of(fam: str):
    return DESIGNS if fam.startswith("PRE") else DESIGNS[:-1]


def learnersim_dir() -> Path:
    p = os.environ.get("LEARNERSIM_MODEL")
    if not p:
        raise SystemExit("set LEARNERSIM_MODEL to <a LearnerSim checkout at %s>/model" % PINNED[:9])
    return Path(p)


def load():
    ls = learnersim_dir()
    sys.path.insert(0, str(ls))
    import release_base as RB  # noqa: E402
    import world as W  # noqa: E402
    assert RB.WORLD_DEFAULTS_ARE_REL, "world.py's defaults are not LearnerSim's release base"
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ls, capture_output=True, text=True).stdout.strip()
    assert commit == PINNED, f"LearnerSim at {commit}, registered {PINNED}"
    dirty = subprocess.run(["git", "status", "--porcelain", "model"], cwd=ls.parent, capture_output=True,
                           text=True).stdout.strip()
    assert not dirty, f"LearnerSim checkout has local changes:\n{dirty}"
    return W, commit


def warm(W, seed: int, cache: Path):
    cache.mkdir(parents=True, exist_ok=True)
    p = cache / f"warm-s{seed}-d{START_DAY}-{PINNED[:7]}.pkl"
    if p.exists():
        return pickle.loads(p.read_bytes())
    w = W.build(seed)
    while w.day < START_DAY:
        W.school_day(w)
    tmp = p.with_suffix(f".{os.getpid()}.tmp")   # workers may warm the same seed at once
    tmp.write_bytes(pickle.dumps(w))
    tmp.replace(p)
    return w


def comps(W):
    return {k: W.comp(W.MATHS, q) for k, q in POS.items()}


def item_sets(W, k: int):
    """Component k's 20 items in a fixed order: 3 fixed (repeated) items, then 12 never-seen probe items."""
    its = np.arange(k * W.ITEMS_PER_COMP, (k + 1) * W.ITEMS_PER_COMP)
    its = np.random.default_rng([SPLIT_SEED, int(k)]).permutation(its)
    return its[:3], its[3:15]


def family_spec(W, fam: str) -> dict:
    c = comps(W)
    if fam in ("DUR", "ROUTE", "XFER"):
        sessions = [(c["c1"], False)] * S
        log_extra = [c["c1"], c["c1"]]
    else:
        sessions = [(c["c2"], True), (c["c2"], False), (c["c3"], True), (c["c3"], False)]
        log_extra = [c["c2"], c["c3"]]
    target = {"DUR": ["c1"], "ROUTE": ["c1"], "XFER": ["c2"], "PRE-DIR": ["c2", "c3"], "PRE-GATE": ["c3"]}[fam]
    edge = 0 if fam in ("DUR", "ROUTE") else 1
    touched = sorted({k for k, _ in sessions} | {c[t] for t in target})
    return {"sessions": sessions, "log_extra": log_extra, "target": [c[t] for t in target], "edge": edge,
            "touched": touched}


@contextmanager
def constants(W, **kv):
    old = {k: getattr(W, k) for k in kv}
    try:
        for k, v in kv.items():
            setattr(W, k, v)
        yield
    finally:
        for k, v in old.items():
            setattr(W, k, v)


class Runner:
    """One family's protocol under one world setting on one warm world."""

    def __init__(self, W, w0, seed: int, fam: str, setting: dict):
        self.W, self.w0, self.seed, self.fam, self.st = W, w0, seed, fam, setting
        self.spec = family_spec(W, fam)
        self.n = w0.theta.shape[0]
        self.idx = np.arange(self.n)
        self.route_rng = np.random.default_rng([seed, 9311])
        self.learn_probes = setting.get("learn_probes", True)
        perm = np.random.default_rng([SPLIT_SEED, 77]).permutation(self.n)
        self.group = (perm < self.n // 2).astype(np.int8)   # ORDER: group 1 is taught c3 first

    # -- world settings ------------------------------------------------------------------------------------------
    def module_constants(self) -> dict:
        st, W = self.st, self.W
        out = {}
        if "G_PRACTICE_X" in st:
            out["G_PRACTICE"] = W.G_PRACTICE * st["G_PRACTICE_X"]
        if "MEM_DUR" in st:
            out["MEM_DUR"] = float(st["MEM_DUR"])
        if "XFER" in st:
            out["XFER"] = int(st["XFER"])
        if "PREREQ_GATE" in st:
            out["PREREQ_GATE"] = int(st["PREREQ_GATE"])
        return out

    def new_branch(self):
        W, st = self.W, self.st
        b = W.branch(self.w0)
        c = comps(W)
        if "links" in st:   # the prerequisite graph: only these links (every other component keeps the release anchor)
            W.set_prereq_graph(b, [{"pair": [a, z], "status": "hard", "state": "a>b", "weight": 1.0}
                                   for a, z in st["links"]], c)
        for name, sh in st.get("delta_shift", {}).items():   # item difficulty shift on one component's items
            k = c[name]
            b.delta_item[k * W.ITEMS_PER_COMP:(k + 1) * W.ITEMS_PER_COMP] += sh
        if st.get("plant"):   # the floor's plant: every item the family touches, composites of its edge included
            for k in self.spec["touched"]:
                b.delta_item[k * W.ITEMS_PER_COMP:(k + 1) * W.ITEMS_PER_COMP] += st["plant"]
            e = self.spec["edge"]
            a0 = W.K * W.ITEMS_PER_COMP + e * W.COMPOSITE_ITEMS
            b.delta_item[a0:a0 + W.COMPOSITE_ITEMS] += st["plant"]
        if "theta_x" in st:   # ROUTE's twin: c1 known better at the start, capped below the limit
            k = c["c1"]
            L = b.limit()[:, k]
            b.theta[:, k] = np.minimum(b.theta[:, k] * st["theta_x"], 0.98 * L)
        if "theta_add" in st:  # XFER's twin: the spillover A realised, present from the start (a common cause)
            b.theta = np.minimum(b.theta + st["theta_add"], 0.98 * b.limit())
        if st.get("reseed") is not None:   # the null pair: the same law on another stream
            b.rng = np.random.default_rng([self.seed, int(st["reseed"])])
        return b

    # -- answers --------------------------------------------------------------------------------------------------
    def ask(self, b, idx, k: int, item: int, learn=True, support=None):
        W = self.W
        short = W.short_item
        W.short_item = lambda w, kk, idx=None, _it=item: np.full(len(kk), _it)
        try:
            n = len(idx)
            sup = np.full(n, W.NONE) if support is None else support
            y = W.attempt(b, idx, W.MATHS, np.full(n, k), np.full(n, -1), cued=np.full(n, True), fmt="cr",
                          log=False, hints=False, learn=learn, support=sup)
            return np.asarray(y, np.float32)
        finally:
            W.short_item = short

    def ask_composite(self, b, idx, learn=True):
        W = self.W
        n = len(idx)
        y = W.attempt(b, idx, W.MATHS, np.full(n, -1), np.full(n, self.spec["edge"]), cued=np.full(n, True),
                      log=False, hints=False, learn=learn, support=np.full(n, W.NONE))
        return np.asarray(y, np.float32)

    def practice_session(self, b, idx, k: int, lesson: bool, s_key):
        W = self.W
        if lesson:
            W.lessons(b, idx, [k])
        rep, _ = item_sets(W, k)
        acc = np.zeros(len(idx), np.float32)
        for j in range(J):
            sup = None
            if self.st.get("ai_share"):
                u = np.random.default_rng([self.seed, 9311, *s_key, j]).random(self.n)[idx]
                sup = np.where(u < self.st["ai_share"], W.ANSWER_AI, W.NONE)
            acc += self.ask(b, idx, k, int(rep[j % 3]), True, sup)
        return acc / J

    def holiday(self, b):
        W = self.W
        b.day += WEEK
        W.decay_to(b, W.calendar(b.day))
        if hasattr(b, "wd_t"):
            b.wd_t[:] = W.WD_DAY_START

    def probes_new(self, b, idx, first: int, count: int, assisted_every: int = 0):
        """count never-seen items of the target components from probe position `first`, split evenly. With
        assisted_every 2, every second answer is assisted (support HINT). Returns {stat: per-learner accuracy}."""
        W, T = self.W, self.spec["target"]
        out = {}
        per = count // len(T)
        for t in T:
            _, new = item_sets(W, t)
            ys = {"u": [], "a": []}
            for j in range(per):
                assisted = assisted_every and (j % assisted_every == 1)
                sup = np.full(len(idx), W.HINT if assisted else W.NONE)
                ys["a" if assisted else "u"].append(self.ask(b, idx, t, int(new[first + j]), self.learn_probes, sup))
            for key, v in ys.items():
                if v:
                    out[f"{key}{t}"] = np.mean(v, 0)
        return out

    def targets(self, b) -> dict:
        L = b.limit()
        c = comps(self.W)
        return {f"T_{name}": (b.theta[:, k] / L[:, k]).astype(np.float32) for name, k in c.items()}

    # -- the protocol ---------------------------------------------------------------------------------------------
    def practice(self, b, order_group: np.ndarray | None = None, pre=None):
        """The four sessions. order_group: per learner 0 (taught order) or 1 (c3 first; PRE-* only)."""
        W, ses = self.W, self.spec["sessions"]
        acc = np.zeros((self.n, S), np.float32)
        for s in range(S):
            if s:
                W.school_day(b)
            if order_group is None:
                k, les = ses[s]
                acc[:, s] = self.practice_session(b, self.idx, k, les, (s,))
            else:
                for g in (0, 1):
                    ix = self.idx[order_group == g]
                    k, les = ses[s] if g == 0 else ses[(s + 2) % S]
                    acc[ix, s] = self.practice_session(b, ix, k, les, (s, g))
        return acc

    def run(self, designs=None) -> dict:
        W = self.W
        designs = list(designs or designs_of(self.fam))
        out = {}
        with constants(W, **self.module_constants()):
            post = [d for d in designs if d not in ("PREPOST", "ORDER")]
            if post:
                b = self.new_branch()
                t_start = self.targets(b)
                prac = self.practice(b)
                out["prac"] = prac
                t_end = self.targets(b)
                if "LOG" in post:
                    c = W.branch(b)
                    extra = np.zeros((self.n, 2), np.float32)
                    for s, k in enumerate(self.spec["log_extra"]):
                        W.school_day(c)
                        extra[:, s] = self.practice_session(c, self.idx, k, False, (S + s,))
                    out["LOG"] = {"x0": extra[:, 0], "x1": extra[:, 1]}
                c = W.branch(b)
                self.holiday(c)
                t_week = self.targets(c)
                for d in post:
                    if d == "LOG":
                        continue
                    e = W.branch(c)
                    if d == "DELAY":
                        o = {}
                        for t in self.spec["target"]:
                            rep, _ = item_sets(W, t)
                            per = B_PROBE // len(self.spec["target"])
                            o[f"u{t}"] = np.mean([self.ask(e, self.idx, t, int(rep[j % 3]), self.learn_probes)
                                                  for j in range(per)], 0)
                    elif d == "NOVEL":
                        o = self.probes_new(e, self.idx, 0, B_PROBE)
                    elif d == "PAIRED":
                        o = self.probes_new(e, self.idx, 0, B_PROBE, assisted_every=2)
                    elif d == "INTEG":
                        o = {"cmp": np.mean([self.ask_composite(e, self.idx, self.learn_probes)
                                             for _ in range(B_PROBE)], 0)}
                    out[d] = o
                for key, v in t_start.items():
                    out.setdefault("targets", {})[key + "_start"] = v
                for key, v in t_end.items():
                    out["targets"][key + "_end"] = v
                for key, v in t_week.items():
                    out["targets"][key + "_week"] = v
            if "PREPOST" in designs:
                b = self.new_branch()
                pre = self.probes_new(b, self.idx, 0, B_PROBE // 2)
                prac = self.practice(b)
                self.holiday(b)
                post_ = self.probes_new(b, self.idx, B_PROBE // 2, B_PROBE // 2)
                out["PREPOST"] = {**{"pre_" + k: v for k, v in pre.items()}, **{"post_" + k: v for k, v in post_.items()}}
                out["prac_PREPOST"] = prac
            if "ORDER" in designs:
                b = self.new_branch()
                prac = self.practice(b, order_group=self.group)
                extra = np.zeros((self.n, 2), np.float32)
                for s in range(2):
                    W.school_day(b)
                    for g in (0, 1):
                        ix = self.idx[self.group == g]
                        k = self.spec["log_extra"][s] if g == 0 else self.spec["log_extra"][1 - s]
                        extra[ix, s] = self.practice_session(b, ix, k, False, (S + s, g))
                out["ORDER"] = {"x0": extra[:, 0], "x1": extra[:, 1]}
                out["prac_ORDER"] = prac
                out["group"] = self.group
        return out


def flatten(r: dict) -> dict:
    """A run's nested output as flat arrays for np.savez."""
    flat = {}
    for k, v in r.items():
        if isinstance(v, dict):
            for k2, v2 in v.items():
                flat[f"{k}|{k2}"] = np.asarray(v2)
        else:
            flat[k] = np.asarray(v)
    return flat


def unflatten(z) -> dict:
    out = {}
    for key in z.files:
        if "|" in key:
            a, b = key.split("|", 1)
            out.setdefault(a, {})[b] = z[key]
        elif key not in ("commit", "setting"):
            out[key] = z[key]
    return out


def channel(r: dict, design: str) -> tuple[np.ndarray, np.ndarray | None]:
    """The per-learner statistics a design's record carries: the practice log's session accuracies plus the design's
    own (LOG and ORDER: the two extra sessions). Returns (units x statistics, strata or None)."""
    if design == "PREPOST":
        prac = r["prac_PREPOST"]
    elif design == "ORDER":
        prac = r["prac_ORDER"]
    else:
        prac = r["prac"]
    own = r[design]
    X = np.column_stack([prac] + [own[k] for k in sorted(own)]).astype(np.float64)
    return X, (r["group"] if design == "ORDER" else None)
