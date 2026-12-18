"""Word-level timing. WhisperX optional; proportional fallback is explicit."""
from dataclasses import dataclass

@dataclass
class Word:
    text: str; start: float; end: float

def align_proportional(text: str, duration: float, start: float = 0.0) -> list[Word]:
    words = text.split()
    if not words:
        return []
    weights = [max(len(w), 2) for w in words]
    total = sum(weights); t = start; out = []
    for w, wt in zip(words, weights):
        d = duration * wt / total
        out.append(Word(w, round(t, 3), round(t + d, 3))); t += d
    return out

def align_whisperx(audio: str, language: str = "ar") -> list[Word]:
    try:
        import whisperx  # optional, BSD-2; diarization model excluded
    except ImportError as e:
        raise RuntimeError("whisperx not installed; use align_proportional") from e
    raise RuntimeError("whisperx path requires pinned model + rights check before use")

def caption_html(words: list[Word]) -> str:
    spans = "".join(
        f'<span class="w" data-start="{w.start}" data-end="{w.end}">{w.text}</span> '
        for w in words)
    return f'<div dir="rtl" lang="ar" class="captions">{spans}</div>'
