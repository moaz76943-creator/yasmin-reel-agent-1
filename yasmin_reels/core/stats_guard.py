"""Experiment statistics guard: no winner without evidence.

One variable per experiment, minimum sample, Wilson intervals and Fisher
exact test. Declaring a winner at p>=0.05 or n<30 is refused.
"""
import math
from math import comb


def wilson(success, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = success / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4))


def fisher_p(a, b, c, d):
    """Two-sided Fisher exact p for [[a,b],[c,d]] via hypergeometric sums."""
    n = a + b + c + d
    def prob(x):
        return comb(a + c, x) * comb(b + d, a + b - x) / comb(n, a + b)
    lo = max(0, a + b - (b + d)); hi = min(a + b, a + c)
    p_obs = prob(a)
    return round(sum(prob(x) for x in range(lo, hi + 1)
                     if prob(x) <= p_obs + 1e-12), 6)


def declare_winner(a_succ, a_n, b_succ, b_n, variables_changed=1):
    p = fisher_p(a_succ, a_n - a_succ, b_succ, b_n - b_succ)
    ok = variables_changed == 1 and min(a_n, b_n) >= 30 and p < 0.05
    return {"winner_declared": ok, "p": p,
            "wilson_a": wilson(a_succ, a_n), "wilson_b": wilson(b_succ, b_n),
            "reason": "ok" if ok else "sample/variables/significance gate"}
