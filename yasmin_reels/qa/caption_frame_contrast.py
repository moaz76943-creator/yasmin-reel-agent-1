"""WCAG contrast of caption text against the ACTUAL rendered frame (670 Q135-152,666).
No coloraide dependency: relative luminance per WCAG 2.x with numpy/Pillow."""
from __future__ import annotations
import numpy as np
from PIL import Image

def _lin(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def luminance(rgb) -> float:
    r, g, b = _lin(rgb)
    return float(0.2126 * r + 0.7152 * g + 0.0722 * b)

def contrast_ratio(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def check_frame(frame_path, box, text_rgb=(255, 255, 255), minimum=7.0):
    """box=(x0,y0,x1,y1) caption box on rendered frame. Background = median
    of box pixels far from text colour (robust to glyphs). Fail closed."""
    img = Image.open(frame_path).convert("RGB")
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= img.width and 0 <= y0 < y1 <= img.height):
        return {"pass": False, "reason": "box_out_of_frame", "ratio": 0.0}
    px = np.asarray(img.crop(box)).reshape(-1, 3).astype(float)
    dist = np.abs(px - np.asarray(text_rgb)).sum(axis=1)
    far = px[dist > 60]  # pixels clearly not glyph colour
    bg_px = far if len(far) >= max(10, len(px) // 20) else px
    bg = tuple(np.median(bg_px, axis=0)) if len(bg_px) else (0, 0, 0)
    ratio = contrast_ratio(text_rgb, bg)
    return {"pass": ratio >= minimum, "ratio": round(ratio, 2),
            "background": [round(float(v), 1) for v in bg],
            "fix": None if ratio >= minimum else "add_semitransparent_plate_behind_caption"}
