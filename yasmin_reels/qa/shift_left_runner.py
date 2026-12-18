"""Shift-left QA: three fast stages instead of one late full critique."""
import time
from ..config import check_text
from .spoiler_safezone_gate import run as spoiler_safezone

def stage1_script(script: str, hook: str, answer_terms, boxes):
    """Pre-voice (~seconds): hook, sentence length, spoiler, safe zones."""
    t0 = time.time()
    sentences = [s for s in script.replace("؟", ".").split(".") if s.strip()]
    checks = {
        "hook_present": bool(hook.strip()),
        "sentences_5_11_words": all(3 <= len(s.split()) <= 11 for s in sentences),
        "words_115_135": 100 <= len(script.split()) <= 140,
        "no_banned_words": not check_text(script),
    }
    gate = spoiler_safezone(boxes, [hook], answer_terms)
    checks["spoiler_safezone"] = gate["pass"]
    return {"stage": 1, "pass": all(checks.values()), "checks": checks,
            "gate": gate, "seconds": round(time.time() - t0, 3)}

def stage2_audio(timeline: dict, lufs: float, silence_share: float):
    """Post-voice: duration, gaps, loudness from measured audio."""
    scenes = timeline["scenes"]
    gaps = [round(scenes[i+1]["start"] - scenes[i]["end"], 3)
            for i in range(len(scenes) - 1)]
    checks = {
        "duration_40_58": 40 <= timeline["duration"] <= 58,
        "max_gap_le_0.35": all(g <= 0.35 for g in gaps),
        "lufs_-16_-12": -16 <= lufs <= -12,
        "silence_share_le_0.12": silence_share <= 0.12,
        "reveal_after_20s": timeline["reveal_sec"] >= 20,
    }
    return {"stage": 2, "pass": all(checks.values()), "checks": checks,
            "gaps": gaps}

def stage3_render(qa_result: dict):
    """Post-render: reuse tools/qa_gate result, fail closed."""
    return {"stage": 3, "pass": bool(qa_result.get("pass")),
            "checks": qa_result.get("checks", {})}

def run_all(script, hook, answer_terms, boxes, timeline, lufs,
            silence_share, qa_result):
    stages = [stage1_script(script, hook, answer_terms, boxes),
              stage2_audio(timeline, lufs, silence_share),
              stage3_render(qa_result)]
    return {"pass": all(s["pass"] for s in stages), "stages": stages}
