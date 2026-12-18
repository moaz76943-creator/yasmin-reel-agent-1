"""Male F0 + robotic-flatness gate with numpy autocorrelation (670 Q7-9,37-39,64-66).
librosa/SwiftF0 not installed / data undocumented -> stdlib+numpy only.
ASR/F0 never prove human naturalness; owner listening still required."""
from __future__ import annotations
import numpy as np

def estimate_f0(samples, sr=16000, lo=70, hi=300):
    x = np.asarray(samples, dtype=float)
    x = x - x.mean()
    if len(x) < sr // 4 or np.sqrt((x ** 2).mean()) < 1e-4:
        return None
    corr = np.correlate(x, x, mode="full")[len(x)-1:]
    corr[: sr // hi] = 0
    lag = int(np.argmax(corr[: sr // lo])) if sr // lo > sr // hi else 0
    return sr / lag if lag else None

def check(samples, sr=16000):
    # per-0.25s windows
    win = sr // 4
    f0s = [f for i in range(0, max(1, len(samples)-win), win)
           if (f := estimate_f0(samples[i:i+win], sr))]
    if not f0s:
        return {"pass": False, "reason": "no_voiced_f0", "median": None}
    med, std = float(np.median(f0s)), float(np.std(f0s))
    problems = []
    if med > 155: problems.append("f0_too_high_not_deep_male")
    if med < 80: problems.append("f0_too_low")
    if std < 12: problems.append("flat_robotic_pitch")
    return {"pass": not problems, "median": round(med, 1),
            "std": round(std, 1), "problems": problems,
            "human_listening": "NOT_EVALUATED"}
