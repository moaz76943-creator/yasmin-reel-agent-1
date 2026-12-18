"""One heavy render at a time + RAM ceiling (670 Q665). stdlib fcntl."""
from __future__ import annotations
import fcntl, os
from contextlib import contextmanager

@contextmanager
def heavy_render_lock(path="/tmp/yasmin-heavy-render.lock"):
    f = open(path, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close(); raise RuntimeError("heavy_render_already_running")
    try:
        yield
    finally:
        fcntl.flock(f, fcntl.LOCK_UN); f.close()

def ram_ok(ceiling=0.75):
    try:
        import psutil
        return psutil.virtual_memory().percent / 100.0 <= ceiling
    except Exception:
        return None  # UNKNOWN, never claimed ok
