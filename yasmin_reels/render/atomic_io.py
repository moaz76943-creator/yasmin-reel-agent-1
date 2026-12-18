"""Atomic render publish: temp file -> ffprobe moov check -> os.replace."""
import json, os, subprocess
from pathlib import Path

def probe_ok(path) -> bool:
    p = Path(path)
    if not p.exists() or p.stat().st_size == 0:
        return False
    r = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json",
                        "-show_streams", "-show_format", str(p)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return False
    try:
        info = json.loads(r.stdout)
    except json.JSONDecodeError:
        return False
    kinds = {s.get("codec_type") for s in info.get("streams", [])}
    return "video" in kinds and float(info.get("format", {}).get("duration", 0)) > 0

def atomic_publish(tmp, final) -> Path:
    tmp, final = Path(tmp), Path(final)
    if not probe_ok(tmp):
        raise RuntimeError(f"refusing to publish invalid render: {tmp}")
    final.parent.mkdir(parents=True, exist_ok=True)
    os.replace(tmp, final)  # same filesystem: atomic, never half-written final
    return final

def temp_path(final) -> Path:
    final = Path(final)
    return final.with_name(final.stem + ".tmp" + final.suffix)
