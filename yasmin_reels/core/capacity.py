"""Measured capacity, WIP limits and adaptive backoff.

100 reels/day is arithmetically incompatible with owner listening to every
final (100 x 20s = 33.3 min/day before reviews). Capacity is therefore the
minimum of compute, first-pass QA rate and owner-listening ceiling, and
cycles back off instead of inventing work while blocked on the owner.
"""

def daily_capacity(first_pass_rate, hours, avg_minutes_per_reel,
                   owner_listen_minutes=20, listen_seconds_per_reel=45,
                   channel_cap=None):
    if avg_minutes_per_reel <= 0 or listen_seconds_per_reel <= 0:
        raise ValueError("positive times required")
    compute = first_pass_rate * (hours * 60 / avg_minutes_per_reel)
    listening = owner_listen_minutes * 60 / listen_seconds_per_reel
    caps = {"compute_first_pass": round(compute, 2),
            "owner_listening": round(listening, 2)}
    if channel_cap is not None:
        caps["channels"] = channel_cap
    return {"capacity_per_day": int(min(caps.values())), "caps": caps,
            "bottleneck": min(caps, key=caps.get)}


def task_budget(cycle_minutes=15):
    """60% rule: execute <=9 min, checkpoint 6 min before cycle end."""
    return {"execute_max_min": round(cycle_minutes * 0.6, 1),
            "checkpoint_by_min": cycle_minutes - 6}


def cycle_close(outcome):
    """A cycle closes with exactly one verified outcome, or honest waiting."""
    allowed = {"published_live", "asset_over_80", "defect_closed_with_test",
               "library_decision_15min", "BLOCKED_ON_OWNER"}
    return {"pass": outcome in allowed, "outcome": outcome,
            "next_interval_min": 60 if outcome == "BLOCKED_ON_OWNER" else 15}


def wip_ok(open_items, limit=7):
    return {"pass": open_items <= limit, "open": open_items, "limit": limit}
