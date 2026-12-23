"""E3's forgetting term as flown in flight 1, the re-flight and flight 2, as laws for estimator.set_forgetting.

The flown E3 discounted each (learner, component)'s evidence by r = (1 + V0 t)^(-D0), t the days since the
component's last update, V0 = 0.1 and D0 = 0.5, and r = 1 where the time is zero, negative or unknown (variant `cur`).
The flights' sensitivity variants swapped the curve: `none` (r = 1) and `fast` (exponent 2 D0 = 1.0). These are the
expressions the flights evaluated, written in the same order of operations, so the predictions are the same to the
bit; e3_forgetting_laws.Power(u=10, b=0.5) is the same curve but divides where the flown code multiplied, which can
differ in the last bit.

model/estimator.py's own default (ACT-R's law, from the later forgetting comparison) is not what the flights flew;
the flight scripts in this folder install one of these before E3 is calibrated.
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # model/
import e3_forgetting_laws as FL  # noqa: E402

DAY = 86_400.0
V0, D0 = 0.1, 0.5


class Flown(FL.Law):
    """r = (1 + V0 t)^(-exponent), t in days; 1 where dt <= 0 or unknown (nan)."""
    name = "flown"

    def __init__(self, exponent=D0):
        self.exponent = float(exponent)

    def r(self, dt):
        dt = np.nan_to_num(dt, nan=0.0)
        return np.where(dt > 0, (1.0 + V0 * np.maximum(dt, 0) / DAY) ** (-self.exponent), 1.0)

    def describe(self):
        return {"law": self.name, "V0_per_day": V0, "exponent": self.exponent}


class FlownNone(FL.Law):
    """The `none` variant: r = 1."""
    name = "flown-none"

    def r(self, dt):
        return np.ones_like(np.nan_to_num(np.asarray(dt, float)))


def law(variant: str):
    """The law for a flown variant: `cur` (the registered curve), `none` or `fast`."""
    if variant == "cur":
        return Flown(D0)
    if variant == "none":
        return FlownNone()
    if variant == "fast":
        return Flown(2 * D0)
    raise ValueError(variant)
