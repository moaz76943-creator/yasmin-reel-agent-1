"""Matcha-TTS espeak-ng trap guard: grapheme-only, no GPL phonemizer."""
import re
BANNED = ("espeak", "espeak-ng", "phonemizer", "gruut")
DIACRITICS = re.compile(r"[ً-ٰٟ]")

def check_dependencies(names):
    bad = [n for n in names if any(b in n.lower() for b in BANNED)]
    return {"pass": not bad, "banned_found": bad, "mode": "grapheme_diacritized_only"}

def check_text(text, min_diacritic_ratio=0.15):
    letters = [c for c in text if c.isalpha()]
    ratio = len(DIACRITICS.findall(text))/max(1, len(letters))
    return {"pass": ratio >= min_diacritic_ratio, "diacritic_ratio": round(ratio,3),
            "reason": "" if ratio >= min_diacritic_ratio else "undiacritized_arabic_blocked"}
