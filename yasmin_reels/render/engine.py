"""Causal motion engine on CPU: Pillow + Raqm (HarfBuzz shaping).

Playwright/Chromium is the primary path in CI (.github/workflows/render.yml);
this engine is the measured local fallback with correct Arabic RTL shaping,
unknown-glyph detection, and per-frame causal motion (no static cards).
"""
import math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from ..config import W, H

FONT = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
BG = (13, 27, 46); INK = (245, 247, 250); ACCENT = (255, 199, 64)
TEAL = (52, 184, 138); MUTED = (148, 170, 196)

def unknown_glyphs(text: str, font_path: str = FONT) -> list[str]:
    from fontTools.ttLib import TTFont
    cmap = TTFont(font_path).getBestCmap()
    return sorted({c for c in text if ord(c) not in cmap and not c.isspace() and c not in ".,!?؟"})

_FONTS = {}
def _font(size):
    if size not in _FONTS:
        _FONTS[size] = ImageFont.truetype(FONT, size)
    return _FONTS[size]
_WRAP_CACHE = {}
_OVERLAY_CACHE = {}

def _text(d, xy, s, size, fill=INK, anchor="ma"):
    d.text(xy, s, font=_font(size), fill=fill, anchor=anchor,
           direction="rtl", language="ar")

def _wrap(d, s, size, max_w):
    key = (s, size, max_w)
    if key in _WRAP_CACHE:
        return _WRAP_CACHE[key]
    lines, cur = [], ""
    for w in s.split():
        trial = f"{cur} {w}".strip()
        if d.textlength(trial, font=_font(size)) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    _WRAP_CACHE[key] = lines
    return lines

def draw_frame(t, timeline, hook, options, reveal_text):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img, "RGBA")
    scenes = timeline["scenes"]; reveal = timeline["reveal_sec"]
    scene = next((s for s in scenes if s["start"] <= t < s["end"]), scenes[-1])
    idx = scene["index"]
    # causal hero: a clock whose second hand freezes on first fixation
    cx, cy, r = W // 2, 840, 295
    pulse = 1 + 0.015 * math.sin(t * 2.2)
    d.ellipse([cx-r*pulse, cy-r*pulse, cx+r*pulse, cy+r*pulse],
              outline=TEAL, width=14)
    for k in range(12):
        a = k * math.pi / 6
        d.line([cx+math.cos(a)*(r-46), cy+math.sin(a)*(r-46),
                cx+math.cos(a)*(r-14), cy+math.sin(a)*(r-14)],
               fill=MUTED, width=8)
    # second hand: moves, freezes during hook fixation, resumes after reveal
    if t < 2.0:
        ang = -math.pi/2 + 0.12 * math.sin(t * 9)  # trembling, stuck
    elif t < reveal:
        ang = -math.pi/2 + (t - 2.0) * 0.35  # unnaturally slow
    else:
        ang = -math.pi/2 + (reveal - 2.0) * 0.35 + (t - reveal) * (2*math.pi/6)
    d.line([cx, cy, cx+math.cos(ang)*(r-70), cy+math.sin(ang)*(r-70)],
           fill=ACCENT, width=16)
    d.ellipse([cx-22, cy-22, cx+22, cy+22], fill=ACCENT)
    # eye-fixation marker sweeping to the clock in scene 2+
    if 2.0 <= t < reveal:
        ex = int(180 + (cx - 180) * min(1, (t - 2.0) / 3.0))
        d.ellipse([ex-46, 560-30, ex+46, 560+30], outline=INK, width=7)
        d.ellipse([ex-14, 560-14, ex+14, 560+14], fill=ACCENT)
    # cached text overlay (title/options/caption) composited per frame
    title = hook if t < reveal else reveal_text
    show_opts = 1.2 <= t < reveal
    key = (title, show_opts, scene["text"])
    if key not in _OVERLAY_CACHE:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        y = 300
        for line in _wrap(od, title, 84, 820):
            _text(od, (W//2, y), line, 84); y += 118
        if show_opts:
            for i, opt in enumerate(options):
                x = 190 + i * 300
                od.rounded_rectangle([x-135, 1140, x+135, 1270], 34,
                                    fill=(24, 48, 78, 255), outline=TEAL, width=5)
                _text(od, (x, 1172), opt, 62)
        cap_y = 1330
        for line in _wrap(od, scene["text"].rstrip("."), 66, 840):
            _text(od, (W//2, cap_y), line, 66); cap_y += 92
        _OVERLAY_CACHE[key] = ov
    img.paste(_OVERLAY_CACHE[key], (0, 0), _OVERLAY_CACHE[key])
    span = max(scene["end"] - scene["start"], 0.01)
    prog = min(1, max(0, (t - scene["start"]) / span))
    d.rounded_rectangle([150, 1300, 150 + int(780 * prog), 1316], 8, fill=ACCENT)
    return img

def render_video(timeline, hook, options, reveal_text, audio, out_tmp, fps=30):
    """Pipe raw frames to ffmpeg; caller publishes atomically."""
    dur = timeline["duration"]
    # draw at half resolution, upscale Lanczos: measured CPU necessity
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W//2}x{H//2}", "-r", str(fps), "-i", "-", "-i", str(audio),
           "-vf", f"scale={W}:{H}:flags=lanczos",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps),
           "-c:a", "aac", "-ar", "48000", "-movflags", "+faststart",
           "-t", f"{dur:.3f}", str(out_tmp)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for i in range(int(dur * fps)):
            frame = draw_frame(i / fps, timeline, hook, options, reveal_text).resize((W//2, H//2))
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
    except BrokenPipeError as e:
        raise RuntimeError("ffmpeg pipe broke during render") from e
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg render failed")
    return Path(out_tmp)
