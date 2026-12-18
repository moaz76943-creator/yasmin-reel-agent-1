"""Text-fit guard without a browser: tofu + overflow + overlap + density.

uharfbuzz/pyclipper are not installed in this environment (measured), so
the guard uses fontTools cmap (tofu), Pillow/Raqm text length (overflow),
rectangle intersection (overlap, pyclipper analog) and per-third ink
density. It must reject 10/10 corrupt witnesses before any render.
"""
from PIL import Image, ImageDraw, ImageFont
from ..render.engine import unknown_glyphs, FONT


def _overlap(a, b):
    x = max(0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
    y = max(0, min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]))
    return x * y


def check_boxes(boxes, frame=(1080, 1920)):
    """boxes: [{label,text,size,x,y,w,h}]"""
    problems = []
    img = Image.new("RGB", (8, 8))
    d = ImageDraw.Draw(img)
    for b in boxes:
        missing = unknown_glyphs(b["text"])
        if missing:
            problems.append(f"{b['label']} tofu {missing}")
        width = d.textlength(b["text"], font=ImageFont.truetype(FONT, b["size"]))
        if width > b["w"]:
            problems.append(f"{b['label']} overflow {round(width)}>{b['w']}")
        if b["x"] < 0 or b["y"] < 0 or b["x"] + b["w"] > frame[0] \
                or b["y"] + b["h"] > frame[1]:
            problems.append(f"{b['label']} outside frame")
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if _overlap(boxes[i], boxes[j]) > 0:
                problems.append(f"{boxes[i]['label']} overlaps {boxes[j]['label']}")
    return {"pass": not problems, "problems": problems}


def thirds_density(image):
    """No empty third: ink share per horizontal third within 0.02..0.75."""
    gray = image.convert("L")
    w, h = gray.size
    shares = []
    for k in range(3):
        crop = gray.crop((0, k * h // 3, w, (k + 1) * h // 3))
        px = list(crop.getdata())
        bg = px[0]
        shares.append(round(sum(1 for p in px if abs(p - bg) > 24) / len(px), 4))
    return {"shares": shares,
            "pass": all(0.02 <= s <= 0.75 for s in shares)}
