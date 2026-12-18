"""SQLite WAL job state: lease + checkpoint, no concurrent Markdown writes."""
import json, sqlite3, time
from pathlib import Path

class StateDB:
    def __init__(self, path):
        self.path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self._c() as c:
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("""CREATE TABLE IF NOT EXISTS jobs(
              id TEXT PRIMARY KEY, status TEXT, lease_owner TEXT,
              lease_until REAL, checkpoint TEXT, updated REAL)""")
    def _c(self):
        c = sqlite3.connect(self.path, timeout=30)
        c.execute("PRAGMA busy_timeout=30000")
        return c
    def claim(self, job_id, owner, ttl=900):
        now = time.time()
        with self._c() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT lease_until FROM jobs WHERE id=?", (job_id,)).fetchone()
            if row and row[0] and row[0] > now:
                return False
            c.execute("""INSERT INTO jobs VALUES(?,?,?,?,?,?)
              ON CONFLICT(id) DO UPDATE SET status='running',lease_owner=excluded.lease_owner,
              lease_until=excluded.lease_until,updated=excluded.updated""",
              (job_id, "running", owner, now + ttl, None, now))
            return True
    def checkpoint(self, job_id, owner, data: dict):
        with self._c() as c:
            cur = c.execute("""UPDATE jobs SET checkpoint=?,updated=?
              WHERE id=? AND lease_owner=?""",
              (json.dumps(data, ensure_ascii=False), time.time(), job_id, owner))
            if cur.rowcount != 1:
                raise RuntimeError("checkpoint without lease")
    def finish(self, job_id, owner, status="done"):
        with self._c() as c:
            cur = c.execute("""UPDATE jobs SET status=?,lease_until=0,updated=?
              WHERE id=? AND lease_owner=?""", (status, time.time(), job_id, owner))
            if cur.rowcount != 1:
                raise RuntimeError("finish without lease")
    def get(self, job_id):
        with self._c() as c:
            r = c.execute("SELECT status,lease_owner,checkpoint FROM jobs WHERE id=?",
                          (job_id,)).fetchone()
        if not r: return None
        return {"status": r[0], "lease_owner": r[1],
                "checkpoint": json.loads(r[2]) if r[2] else None}
