"""Blind independent evaluation contract.

Builder scores never reach the evaluator: the asset is renamed to a UUID,
scoring is negative deduction from 100 with killer vetoes, spread is capped
at 85 before 20 published assets calibrate it, and the voice section is
capped at 79 until a human has listened.
"""
import uuid

VETOES = ("paid_tool", "rights_unknown", "content_rule_break",
          "music", "female_voice", "spoiler_before_reveal")
SECTIONS = ("hook", "words_accuracy", "visual", "motion", "voice",
            "pronunciation", "directing", "cover", "platform")


def blind_package(asset_path, builder_scores=None):
    """Strip builder identity/scores; evaluator sees only a UUID asset."""
    return {"blind_id": uuid.uuid4().hex, "asset": str(asset_path),
            "builder_scores_visible": False}


def score(deductions, vetoes=(), published_assets=0, human_listened=False):
    """deductions: {section: points_lost}. Every section must end >80."""
    hit = [v for v in vetoes if v in VETOES]
    sections = {s: max(0, 100 - deductions.get(s, 0)) for s in SECTIONS}
    if not human_listened:
        sections["voice"] = min(sections["voice"], 79)
        sections["pronunciation"] = min(sections["pronunciation"], 79)
    spread_cap = 85 if published_assets < 20 else 100
    return {"sections": sections, "vetoes": hit,
            "spread_cap": spread_cap,
            "pass": not hit and all(v > 80 for v in sections.values())}


def style_decision(failed_repairs, worst_section, veto=False, owner_rejected=False):
    """Delete a style instead of repairing it forever."""
    if owner_rejected or veto or worst_section < 70 or failed_repairs >= 3:
        return "DELETE_STYLE_RECORD_BAD"
    return "REPAIR"
