"""Spoiler-lock + safe-zone gate (shift-left, pre-render).

Checks declared text boxes against the unified safe polygon and scans all
pre-reveal caption/cover/title text for answer leakage. OCR on rendered
frames remains a post-render stage; this gate catches it before render.
"""
import re

W, H = 1080, 1920
# top 14%, bottom 22%, right 15%, left 6% stay free of important text
SAFE = (int(W * 0.06), int(H * 0.14), int(W * 0.85), int(H * 0.78))

def _norm(s):
    return re.sub(r"[\u064b-\u0652\u0640]", "", s).strip()

def check_boxes(boxes):
    bad = []
    for b in boxes:
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        if x < SAFE[0] or y < SAFE[1] or x + w > SAFE[2] or y + h > SAFE[3]:
            bad.append(b.get("label", "box"))
    return bad

def check_spoiler(texts_before_reveal, answer_terms):
    leaks = []
    for text in texts_before_reveal:
        for term in answer_terms:
            if _norm(term) and _norm(term) in _norm(text):
                leaks.append({"text": text, "term": term})
    return leaks

def run(boxes, texts_before_reveal, answer_terms):
    bad_boxes = check_boxes(boxes)
    leaks = check_spoiler(texts_before_reveal, answer_terms)
    return {"pass": not bad_boxes and not leaks,
            "safezone_violations": bad_boxes, "spoiler_leaks": leaks,
            "safe_box": SAFE}
