"""Safe Arabic pronunciation lexicon + digits-to-words before TTS (670 Q46-51).
Fail closed: any remaining digit or dangerous word blocks generation."""
from __future__ import annotations
import json, re
from pathlib import Path

LEXICON = {"المرآة": "زجاج المرآة", "مرآتك": "صورتك في المرآة",
           "الشرنقة": "الشرنقة", "مفارقة": "مفارقة"}
ONES = ["صفر","واحد","اثنان","ثلاثة","أربعة","خمسة","ستة","سبعة","ثمانية","تسعة"]
TENS = {10:"عشرة",20:"عشرون",30:"ثلاثون",40:"أربعون",50:"خمسون",60:"ستون",70:"سبعون",80:"ثمانون",90:"تسعون"}

def number_to_words(n: int) -> str:
    if n < 10: return ONES[n]
    if n in TENS: return TENS[n]
    if n < 20: return ONES[n-10] + " عشر"
    if n < 100: return ONES[n % 10] + " و" + TENS[n - n % 10]
    if n == 100: return "مئة"
    raise ValueError(f"number {n} needs manual spoken form")

def prepare(text: str) -> dict:
    out = text
    for k, v in LEXICON.items():
        out = out.replace(k, v)
    out = re.sub(r"\d+", lambda m: number_to_words(int(m.group())), out)
    problems = []
    if re.search(r"\d", out): problems.append("digit_remaining")
    if "المرأة" in out: problems.append("dangerous_word_woman")
    words = out.split()
    if words and not (5 <= len(words) <= 140): problems.append("length_out_of_range")
    return {"text": out, "pass": not problems, "problems": problems,
            "words": len(words)}

def write_lexicon(path="audio/lexicon_ar.json"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(LEXICON, ensure_ascii=False, indent=1), encoding="utf-8")
    return path
