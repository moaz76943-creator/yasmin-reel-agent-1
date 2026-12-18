"""Deterministic renderer. Primary: HyperFrames/Playwright HTML templates.
Fallback here: Pillow+Raqm frames (correct Arabic shaping) + FFmpeg."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from .aligner import Word
from .config import W, H, safe_box

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
PALETTES = [(16, 42, 67), (10, 80, 70), (90, 40, 110), (150, 70, 20)]

def font(size: int):
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def _wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def scene_plan(duration: float) -> list[float]:
    cuts, t = [0.0], 0.0
    while t + 3.0 < duration:
        t += 3.0; cuts.append(t)
    return cuts

def render_frames(hook: str, words: list[Word], duration: float,
                  out_dir: Path, fps: int = 30) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = safe_box()
    total = int(duration * fps)
    for i in range(total):
        t = i / fps
        scene = int(t // 3.0)
        img = Image.new("RGB", (W, H), PALETTES[scene % len(PALETTES)])
        d = ImageDraw.Draw(img)
        zoom = 1 + 0.04 * ((t % 3.0) / 3.0)
        r = int(260 * zoom)
        d.ellipse([W // 2 - r, 620 - r, W // 2 + r, 620 + r], fill=(255, 210, 80))
        title = hook if t < 2.0 else f"مشهد {scene + 1}"
        fnt = font(92 if t < 2.0 else 72)
        y = y0 + 60
        for line in _wrap(d, title, fnt, x1 - x0):
            d.text(((x0 + x1) / 2, y), line, font=fnt, fill="white",
                   anchor="ma", direction="rtl", language="ar")
            y += 120
        active = [w for w in words if w.start <= t < w.end]
        if active:
            d.rounded_rectangle([x0, y1 - 190, x1, y1 - 40], 36, fill=(0, 0, 0))
            d.text(((x0 + x1) / 2, y1 - 165), active[0].text, font=font(84),
                   fill=(255, 220, 90), anchor="ma", direction="rtl", language="ar")
        img.save(out_dir / f"f{i:05d}.png")
    return total

def encode(frames: Path, audio: Path, out: Path, fps: int = 30) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-framerate", str(fps), "-i",
                    str(frames / "f%05d.png"), "-i", str(audio),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps),
                    "-c:a", "aac", "-shortest", "-movflags", "+faststart",
                    str(out)], check=True, capture_output=True)
    return out
