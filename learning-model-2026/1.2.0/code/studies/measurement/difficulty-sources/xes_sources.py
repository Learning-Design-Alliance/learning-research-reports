"""The two helpers exposure.py imports from the program's item-difficulty study, which is not published.

is_train is the learner split (80% training learners, by a hash of the learner's id) and ci a coefficient's
95% interval. Both are copied unchanged. The rest of that study is not used by exposure.py and is left out.
"""

from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

E2E = Path(__file__).resolve().parents[2] / "end-to-end/xes3g5m-build"
sys.path.insert(0, str(E2E))
import e2e  # noqa: E402,F401


def is_train(u: str) -> bool:
    return int(hashlib.sha256(u.encode()).hexdigest()[:8], 16) % 5 != 0


def ci(b, V, i):
    se = math.sqrt(V[i, i])
    return {"coef": float(b[i]), "lo": float(b[i] - 1.96 * se), "hi": float(b[i] + 1.96 * se)}
