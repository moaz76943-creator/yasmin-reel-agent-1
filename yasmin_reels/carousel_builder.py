"""Carousel 1080x1350 + poster 1080x1080 via Pillow+Raqm (HTML twin in templates/)."""
from pathlib import Path
from PIL import Image, ImageDraw
from .config import CAROUSEL, POSTER
from .fallback_render import font, _wrap, PALETTES

def _slide(title: str, body: str, size, idx: int) -> Image.Image:
    img = Image.new("RGB", size, PALETTES[idx % len(PALETTES)])
    d = ImageDraw.Draw(img)
    y = 140
    for line in _wrap(d, title, font(84), size[0] - 160):
        d.text((size[0] / 2, y), line, font=font(84), fill="white",
               anchor="ma", direction="rtl", language="ar"); y += 115
    y += 60
    for line in _wrap(d, body, font(52), size[0] - 180):
        d.text((size[0] / 2, y), line, font=font(52), fill=(235, 240, 245),
               anchor="ma", direction="rtl", language="ar"); y += 78
    return img

def build_carousel(slides: list[tuple[str, str]], out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, (title, body) in enumerate(slides):
        p = out_dir / f"slide-{i + 1:02d}.png"
        _slide(title, body, CAROUSEL, i).save(p); paths.append(p)
    poster = out_dir / "poster.png"
    _slide(slides[0][0], slides[0][1], POSTER, 0).save(poster)
    paths.append(poster)
    return paths

PLATFORM_COPY = {
    "instagram": "{hook}\n{body}\n#تعلم #معرفة",
    "tiktok": "{hook} {body}",
    "youtube": "{hook}\n{body} #Shorts",
    "facebook": "{hook}\n{body}",
    "x": "{hook} {body}",
    "linkedin": "{hook}\n{body}",
}
def platform_posts(hook: str, body: str) -> dict[str, str]:
    return {k: v.format(hook=hook, body=body) for k, v in PLATFORM_COPY.items()}
