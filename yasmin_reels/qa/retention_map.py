"""Retention map validator: 5 viewer segments, dead gaps, one CTA (670 Q167-214)."""
from __future__ import annotations
SEGMENTS = ["teen", "muted", "science", "passerby", "sharer"]

def check(retention: dict):
    problems = []
    segs = retention.get("segments", {})
    for s in SEGMENTS:
        if s not in segs or not segs[s].get("exit_risk"):
            problems.append(f"segment_missing_{s}")
    events = sorted(retention.get("events_sec", []))
    if not events or events[0] > 1.0: problems.append("hook_event_late")
    gaps = [b - a for a, b in zip(events, events[1:])]
    if gaps and max(gaps) > 3.5: problems.append(f"dead_gap_{max(gaps):.1f}s")
    if retention.get("options_shown_sec", 99) > 3.0: problems.append("options_after_3s")
    if retention.get("cta_count", 0) != 1: problems.append("cta_not_exactly_one")
    if retention.get("reveal_spoiled_before_sec"): problems.append("spoiler")
    return {"pass": not problems, "problems": problems}
