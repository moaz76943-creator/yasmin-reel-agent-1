"""Claim/hook guard: formal gates are blind to linguistic/logical truth.

Lesson transferred from the Deep Focus consultation (general method only):
every on-screen/spoken claim needs a dated source field, absolute wording
is banned, near-duplicate claims are flagged, and a hook must not resemble
its answer. Stdlib guard over any generator output (parsers/generators are
tolerant by nature, so a strict checker sits above them).
"""
import difflib
import re

ABSOLUTE = ("never say", "always", "everyone", "no one", "100%",
            "دائمًا", "دائما", "أبدًا", "ابدا", "كل الناس", "لا أحد", "مستحيل")
NUMBER = re.compile(r"\d")
FILLER = ("في هذا الفيديو", "سوف نتعرف", "مرحبًا", "اهلا", "تابعنا", "اشترك")


def check_claims(claims):
    """claims: [{text, fact_source, source_date}] -> fail-closed result."""
    problems = []
    for i, c in enumerate(claims):
        text = (c.get("text") or "").strip()
        if not text:
            problems.append(f"claim[{i}] empty")
            continue
        if not c.get("fact_source") or not c.get("source_date"):
            problems.append(f"claim[{i}] missing fact_source/source_date: {text[:40]}")
        low = text.lower()
        for w in ABSOLUTE:
            if w in low:
                problems.append(f"claim[{i}] absolute wording '{w}'")
        if NUMBER.search(text) and not c.get("fact_source"):
            problems.append(f"claim[{i}] numeric claim without source")
    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):
            a, b = claims[i].get("text", ""), claims[j].get("text", "")
            if a and b and difflib.SequenceMatcher(None, a, b).ratio() >= 0.85:
                problems.append(f"claims[{i}]~claims[{j}] semantic duplicate")
    return {"pass": not problems, "problems": problems}


def hook_score(hook, answer):
    """5 axes x20: length, no filler, answer dissimilarity, question, contrast.
    Deletes weak hooks only; never proves virality."""
    words = hook.split()
    sim = difflib.SequenceMatcher(None, hook, answer).ratio() if answer else 0.0
    axes = {
        "length_le_8_words": 20 if len(words) <= 8 else max(0, 20 - 4 * (len(words) - 8)),
        "no_filler": 0 if any(f in hook for f in FILLER) else 20,
        "answer_dissimilarity_lt_0.25": 20 if sim < 0.25 else 0,
        "curiosity_question": 20 if ("؟" in hook or "?" in hook) else 5,
        "contrast_or_challenge": 20 if any(w in hook for w in
            ("أم", "ولا", "ليش", "لماذا", "كيف", "تحدي", "ثوان")) else 8,
    }
    return {"score": sum(axes.values()), "axes": axes,
            "answer_similarity": round(sim, 3),
            "pass": sum(axes.values()) >= 70 and sim < 0.25}
