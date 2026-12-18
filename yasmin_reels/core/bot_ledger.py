"""Bot invocation ledger: paper bots are archived, critical bots measured.

A bot counts only when invoked live on a real asset. Bots with zero live
invocations are paper and leave the active count; a critical bot must
reject >=95% of adversarial witnesses and accept clean ones.
"""
import sqlite3
import time
from pathlib import Path


class BotLedger:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self._c() as c:
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("""CREATE TABLE IF NOT EXISTS bot_invocations(
              bot TEXT, asset TEXT, ok INTEGER, ts REAL)""")

    def _c(self):
        c = sqlite3.connect(self.path, timeout=30)
        c.execute("PRAGMA busy_timeout=30000")
        return c

    def record(self, bot, asset, ok):
        with self._c() as c:
            c.execute("INSERT INTO bot_invocations VALUES(?,?,?,?)",
                      (bot, asset, int(bool(ok)), time.time()))

    def paper_bots(self, declared):
        with self._c() as c:
            live = {r[0] for r in c.execute(
                "SELECT DISTINCT bot FROM bot_invocations")}
        return sorted(set(declared) - live)


def adversarial_rate(rejected_bad, total_bad, accepted_clean, total_clean):
    rate = rejected_bad / total_bad if total_bad else 0.0
    return {"reject_rate": round(rate, 3),
            "pass": rate >= 0.95 and accepted_clean == total_clean}
