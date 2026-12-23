"""
Evaluator day-end wrapper for sizing (QUEUE (r6e5), 19 Dec 2026). Diagnostic only; no LearnerSim file is edited.

LearnerSim's evaluator (`model/evaluator/evaluate.run_arm`) reads each delayed check on a branch after
`W.decay_to(c, cal_end + lag)`, without ending the arm's last day (the day of its last session, when the design's
end_day is that day). The gain made on that day never enters `peak`, the floor `decay_to` forgets towards
(studies/LS-CLOCK-DAYEND-AUDIT.md section 3b).

de_instr(root, spec, seed, params) is any clone_lab custom readout (params["inner"], e.g. "tt_instr:tt_instr") run with
W.decay_to wrapped. Only the call evaluate.run_arm makes for a delayed check (found, as tt_instr finds it, by walking up
to run_arm with `lag` in its frame) is changed, and only when params["dayend"] is true:
  1. the end-of-day updates of the arm's last day (helplessness decay, peak = max(peak, theta), chunking, TWO_STORE
     day_end), in school_day's order (shared/ls_clock._end_of_school_day without the clock move);
  2. while the next school day is in the same school year and on or before the check's calendar day: the clock moves to
     it (EXT_TRANSIENT give-back) and its start runs (shared/ls_clock._start_of_school_day: decay_to that day), and that
     day is ended as in 1 unless it is the check day;
  3. decay_to(check day), as before.
Mode "last" (params["dayend"] == "last") does 1 and then 3 only: the last day is ended and the gap is one decay_to, which
isolates the floor (peak) from the daily stepping of 2. With dayend the school days between the end of the design and the check pass with no lessons and no draws (no random
generator is touched), as shared/ls_clock.advance_to(..., day_end=True) moves them; past the year's last school day the
rest of the gap is one decay_to, as before. With dayend false every call passes through unchanged, so the readout is
the stored record's (checked per job by run_*.py).
"""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[5]
if str(_REPO) not in sys.path:
    sys.path.append(str(_REPO))
from shared import ls_clock  # noqa: E402

STATS = {"calls": 0, "dayend_calls": 0, "days_stepped": 0}


def _end_state(W, c):
    """school_day's end-of-day updates on day c.day, without moving the clock (ls_clock._end_of_school_day's body)."""
    if getattr(W, "HELP_DAY", 0):
        c.helpless[:] = 0.0
    else:
        c.helpless *= W.HELP_DECAY
    import numpy as np
    c.peak = np.maximum(c.peak, c.theta)
    new = (c.pK >= 0.5) & ~c.chunked
    c.chunked |= new
    c.chunk_day[new] = c.day
    if getattr(W, "TWO_STORE", False):
        W.day_end(c, W.calendar(c.day))


def advance_dayend(W, c, cal, orig, last_only=False):
    if last_only:  # mode "last": only the last day's end-of-day updates, then one jump, as before
        _end_state(W, c)
        return orig(c, cal)
    first = True
    while True:
        nxt = c.day + 1
        can = nxt < W.SCHOOL_DAYS and W.calendar(nxt) <= cal
        if first or can:
            _end_state(W, c)
        first = False
        if not can:
            break
        c.day = nxt
        if getattr(W, "EXT_TRANSIENT", 0):
            back = (1 - W.EXT_RETAIN) * c.ext_out
            c.value += back
            c.ext_out -= back
        ls_clock._start_of_school_day(W, c)
        STATS["days_stepped"] += 1
    return orig(c, cal)


def de_instr(root, spec, seed, params):
    os.environ["OVERRIDE"] = ",".join(spec.get("override", []))  # before world is imported, as fs_instr does
    import evaluate as E  # noqa: F401
    import world as W
    mode = params.get("dayend")
    on = bool(mode)
    orig = W.decay_to
    busy = [False]

    def decay_to(w, cal):
        STATS["calls"] += 1
        if busy[0] or not on:
            return orig(w, cal)
        fr = sys._getframe(1)
        for _ in range(4):
            if fr is None or (fr.f_code.co_name == "run_arm" and "lag" in fr.f_locals):
                break
            fr = fr.f_back
        if fr is None or fr.f_code.co_name != "run_arm" or "lag" not in fr.f_locals:
            return orig(w, cal)
        STATS["dayend_calls"] += 1
        busy[0] = True  # ls_clock's start of day calls W.decay_to (any outer wrapper, then this one): passed through
        try:
            return advance_dayend(W, w, cal, orig, last_only=(mode == "last"))
        finally:
            busy[0] = False

    W.decay_to = decay_to
    try:
        mod, fn = params["inner"].split(":")
        inner = {k: v for k, v in params.items() if k not in ("dayend", "inner", "func")}
        r = getattr(importlib.import_module(mod), fn)(root, spec, seed, inner)
    finally:
        W.decay_to = orig
    r.setdefault("stats", {})["dayend"] = {"mode": mode, **STATS}
    return r
