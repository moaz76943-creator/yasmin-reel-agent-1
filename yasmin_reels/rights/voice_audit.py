"""Voice 4-layer audit + fail-closed production mode.

Any UNKNOWN layer = BLOCKED. Production mode refuses a language that is
not CLEARED + human_approved; experimental output must carry a watermark
that physically prevents publishing. CER is measured by two independent
ASR passes with NO initial_prompt (no priming the transcript).
"""
LAYERS = ("code_license", "weights_license", "training_datasets",
          "speaker_consent")
CLEARED = {"MIT", "Apache-2.0", "BSD-2", "BSD-3", "ISC", "CC0-1.0",
           "OWNED", "PUBLIC-DOMAIN"}


def audit_voice(card):
    problems = []
    for layer in LAYERS:
        v = card.get(layer, "UNKNOWN")
        if layer == "training_datasets":
            if not isinstance(v, list) or not v or any(
                    not isinstance(d, dict)
                    or d.get("license", "UNKNOWN") not in CLEARED for d in v):
                problems.append("training_datasets not fully CLEARED")
        elif v not in CLEARED:
            problems.append(f"{layer}={v}")
    return {"status": "CLEARED" if not problems else "BLOCKED",
            "problems": problems}


def production_gate(card, human_approved, mode="production", watermark=False):
    status = audit_voice(card)["status"]
    if mode == "production":
        ok = status == "CLEARED" and human_approved
        return {"pass": ok, "status": status,
                "route": "reel" if ok else "carousel_or_blocked"}
    return {"pass": bool(watermark), "status": status,
            "route": "experimental_watermarked" if watermark else "blocked"}


def dual_asr_cer(reference, transcripts, primed=False):
    """transcripts: two independent ASR outputs, never primed with script."""
    if primed:
        return {"pass": False, "problems": ["ASR primed with initial_prompt"]}
    if len(transcripts) < 2:
        return {"pass": False, "problems": ["need two independent ASR passes"]}
    from ..audio.voice_benchmark_45 import cer
    cers = [round(cer(reference, t), 4) for t in transcripts]
    return {"pass": max(cers) <= 0.05, "cers": cers}
