"""Phenomenon-layer contract (670 Q662): every simulation tool exports
1080x1080 transparent PNG sequence at 30fps with unified palette, or is rejected."""
from __future__ import annotations
from PIL import Image

PALETTE = {"bg": "#F7F3EA", "ink": "#14213D", "accent": "#E4572E", "teal": "#17877B"}

def check_sequence(paths, fps=30):
    problems = []
    if fps != 30: problems.append("fps_not_30")
    if not paths: problems.append("empty_sequence")
    for p in paths:
        im = Image.open(p)
        if im.size != (1080, 1080): problems.append(f"size_{im.size}_{p}")
        if im.mode not in ("RGBA", "LA"): problems.append(f"not_transparent_{p}")
    return {"pass": not problems, "problems": problems, "frames": len(paths)}
