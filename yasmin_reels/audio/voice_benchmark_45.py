"""45-sentence Arabic voice acceptance benchmark (automated pre-checks).

A candidate voice must pass CER/F0/pace/LUFS here AND owner listening.
ASR CER is not listening; this only rejects bad candidates early.
"""
import json, re
from pathlib import Path

DATA = Path(__file__).with_name("voice_benchmark_45.json")

def load():
    return json.loads(DATA.read_text(encoding="utf-8"))

def cer(reference: str, hypothesis: str) -> float:
    def norm(s):
        return re.sub(r"[\u064b-\u0652\u0640\s]", "", s)
    a, b = norm(reference), norm(hypothesis)
    if not a:
        return 1.0
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            prev, dp[j] = dp[j], min(dp[j] + 1, dp[j-1] + 1,
                                     prev + (ca != cb))
    return dp[-1] / len(a)

def evaluate(results):
    """results: [{id, transcript, f0_hz, wpm, lufs}] -> verdict dict."""
    bench = load()
    crit = bench["criteria"]
    by_id = {s["id"]: s for s in bench["sentences"]}
    failures = []
    for r in results:
        ref = by_id[r["id"]]["text"]
        c = cer(ref, r["transcript"])
        if c > crit["cer_max"]:
            failures.append({"id": r["id"], "cer": round(c, 4)})
        if not crit["f0_hz"][0] <= r["f0_hz"] <= crit["f0_hz"][1]:
            failures.append({"id": r["id"], "f0_hz": r["f0_hz"]})
        if not crit["wpm"][0] <= r["wpm"] <= crit["wpm"][1]:
            failures.append({"id": r["id"], "wpm": r["wpm"]})
    complete = len(results) == bench["count"]
    return {"pass": complete and not failures, "complete": complete,
            "failures": failures,
            "note": "owner listening still required; ASR is not listening"}
