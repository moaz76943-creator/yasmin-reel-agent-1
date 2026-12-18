"""Adversarial tests for lessons transferred from Deep Focus consultation."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from yasmin_reels.qa.claim_guard import check_claims, hook_score
from yasmin_reels.qa.blind_eval import blind_package, score, style_decision
from yasmin_reels.qa.text_fit_guard import check_boxes, thirds_density
from yasmin_reels.core.capacity import daily_capacity, task_budget, cycle_close, wip_ok
from yasmin_reels.core.bot_ledger import BotLedger, adversarial_rate
from yasmin_reels.core.stats_guard import declare_winner, wilson
from yasmin_reels.rights.voice_audit import audit_voice, production_gate, dual_asr_cer
from yasmin_reels.rights.sbom import build_sbom, BlockedRegistry
from yasmin_reels.rights.asset_manifest import CURRENT

GOOD_CLAIM = {"text": "العين تثبت على الهدف قبل قراءة الساعة",
              "fact_source": "primary-study", "source_date": "2026-12-18"}
OWNED_VOICE = {"code_license": "MIT", "weights_license": "OWNED",
               "training_datasets": [{"name": "owned", "license": "OWNED"}],
               "speaker_consent": "OWNED"}


class TestLessons(unittest.TestCase):
    def test_claim_guard_rejects_unsourced_absolute_duplicate(self):
        self.assertTrue(check_claims([GOOD_CLAIM])["pass"])
        bad = [{"text": "دائمًا ينسى كل الناس 90%"},
               dict(GOOD_CLAIM), dict(GOOD_CLAIM)]
        r = check_claims(bad)
        self.assertFalse(r["pass"])
        self.assertGreaterEqual(len(r["problems"]), 3)

    def test_hook_must_not_resemble_answer(self):
        self.assertTrue(hook_score("ليش أول ثانية بتطول؟", "كرونوستاسيس")["pass"])
        self.assertFalse(hook_score("هذا هو الكرونوستاسيس؟", "كرونوستاسيس")["pass"])

    def test_blind_eval_caps_and_veto(self):
        pkg = blind_package("reel.mp4", {"hook": 99})
        self.assertFalse(pkg["builder_scores_visible"])
        r = score({}, published_assets=0, human_listened=False)
        self.assertEqual(r["sections"]["voice"], 79)
        self.assertEqual(r["spread_cap"], 85)
        self.assertFalse(r["pass"])  # no human listening, no pass
        self.assertTrue(score({}, published_assets=25, human_listened=True)["pass"])
        self.assertFalse(score({}, vetoes=["rights_unknown"],
                               human_listened=True)["pass"])
        self.assertEqual(style_decision(3, 90), "DELETE_STYLE_RECORD_BAD")
        self.assertEqual(style_decision(0, 65), "DELETE_STYLE_RECORD_BAD")
        self.assertEqual(style_decision(1, 85), "REPAIR")

    def test_capacity_owner_listening_is_bottleneck(self):
        r = daily_capacity(0.5, 24, 5, owner_listen_minutes=20,
                           listen_seconds_per_reel=45)
        self.assertEqual(r["bottleneck"], "owner_listening")
        self.assertLess(r["capacity_per_day"], 100)
        self.assertEqual(task_budget(15)["execute_max_min"], 9.0)
        self.assertEqual(cycle_close("BLOCKED_ON_OWNER")["next_interval_min"], 60)
        self.assertFalse(cycle_close("invented_work")["pass"])
        self.assertFalse(wip_ok(8)["pass"])

    def test_bot_ledger_paper_bots(self):
        with tempfile.TemporaryDirectory() as d:
            led = BotLedger(Path(d) / "b.db")
            led.record("claim_guard", "reel-001", True)
            self.assertEqual(led.paper_bots(["claim_guard", "vcard_bot"]),
                             ["vcard_bot"])
        self.assertTrue(adversarial_rate(25, 25, 10, 10)["pass"])
        self.assertFalse(adversarial_rate(20, 25, 10, 10)["pass"])

    def test_voice_audit_fail_closed(self):
        self.assertEqual(audit_voice(OWNED_VOICE)["status"], "CLEARED")
        self.assertEqual(audit_voice({"code_license": "MIT"})["status"], "BLOCKED")
        self.assertFalse(production_gate({}, True)["pass"])
        self.assertTrue(production_gate(OWNED_VOICE, True)["pass"])
        self.assertFalse(production_gate({}, False, "experimental")["pass"])
        self.assertTrue(production_gate({}, False, "experimental", True)["pass"])
        self.assertFalse(dual_asr_cer("مرآتك", ["مرآتك"], primed=True)["pass"])
        self.assertTrue(dual_asr_cer("مرآتك", ["مرآتك", "مرآتك"])["pass"])

    def test_text_fit_ten_corrupt_witnesses(self):
        clean = [{"label": "t", "text": "ليش الثانية بتطول؟", "size": 60,
                  "x": 140, "y": 300, "w": 800, "h": 120}]
        self.assertTrue(check_boxes(clean)["pass"])
        corrupt = [
            [{"label": "a", "text": "نص طويل جدًا جدًا جدًا جدًا", "size": 120,
              "x": 100, "y": 100, "w": 200, "h": 100}],                      # overflow
            [{"label": "a", "text": "سلام", "size": 60, "x": -5, "y": 0,
              "w": 300, "h": 100}],                                          # outside
            clean + [dict(clean[0], label="b")],                             # overlap
            [{"label": "a", "text": "𐍈𐍈", "size": 60, "x": 100, "y": 100,
              "w": 400, "h": 100}],                                          # tofu
        ]
        for boxes in corrupt:
            self.assertFalse(check_boxes(boxes)["pass"], boxes)

    def test_thirds_density_empty_third_fails(self):
        img = Image.new("RGB", (90, 90), (10, 10, 10))
        self.assertFalse(thirds_density(img)["pass"])
        d = ImageDraw.Draw(img)
        for y in (10, 40, 70):
            d.rectangle([10, y, 80, y + 8], fill=(240, 240, 240))
        self.assertTrue(thirds_density(img)["pass"])

    def test_stats_no_winner_without_evidence(self):
        self.assertFalse(declare_winner(9, 10, 1, 10)["winner_declared"])
        self.assertFalse(declare_winner(90, 100, 10, 100, 2)["winner_declared"])
        self.assertTrue(declare_winner(60, 100, 30, 100)["winner_declared"])
        lo, hi = wilson(50, 100)
        self.assertLess(lo, 0.5); self.assertGreater(hi, 0.5)

    def test_sbom_and_blocked_registry(self):
        self.assertFalse(build_sbom(CURRENT)["cleared"])  # voice UNKNOWN
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.mp4"; bad.write_bytes(b"failed final")
            reg = BlockedRegistry(Path(d) / "blocked.json")
            self.assertTrue(reg.block(bad, 55, "below 70")["blocked"])
            self.assertTrue(reg.is_blocked(bad))
            self.assertFalse(reg.block(bad, 85, "ok")["blocked"])


if __name__ == "__main__":
    unittest.main()
