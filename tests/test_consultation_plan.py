import tempfile, threading, unittest
from pathlib import Path
from yasmin_reels.core.state_db import StateDB
from yasmin_reels.render.atomic_io import probe_ok, atomic_publish
from yasmin_reels.rights.asset_manifest import check_manifest, CURRENT
from yasmin_reels.qa.spoiler_safezone_gate import run as gate
from yasmin_reels.audio.voice_benchmark_45 import load, cer, evaluate
from yasmin_reels.render.engine import unknown_glyphs

class TestPlan(unittest.TestCase):
    def test_state_db_lease_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            db = StateDB(Path(d) / "s.db")
            self.assertTrue(db.claim("j1", "a"))
            self.assertFalse(db.claim("j1", "b"))
            db.checkpoint("j1", "a", {"step": 3})
            self.assertEqual(db.get("j1")["checkpoint"]["step"], 3)
            db.finish("j1", "a")
            self.assertTrue(db.claim("j1", "b"))
    def test_state_db_concurrent_claims_one_winner(self):
        with tempfile.TemporaryDirectory() as d:
            db = StateDB(Path(d) / "s.db"); wins = []
            ts = [threading.Thread(target=lambda i=i: wins.append(db.claim("j", f"w{i}")))
                  for i in range(20)]
            [t.start() for t in ts]; [t.join() for t in ts]
            self.assertEqual(sum(wins), 1)
    def test_atomic_rejects_corrupt(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.mp4"; bad.write_bytes(b"not a video")
            self.assertFalse(probe_ok(bad))
            with self.assertRaises(RuntimeError):
                atomic_publish(bad, Path(d) / "final.mp4")
    def test_rights_fail_closed_on_unknown_voice(self):
        r = check_manifest(CURRENT)
        self.assertFalse(r["pass"])
        self.assertTrue(any("arabic-voice" in p for p in r["problems"]))
    def test_spoiler_and_safezone_negative_controls(self):
        ok = gate([{"label": "t", "x": 90, "y": 300, "w": 810, "h": 200}],
                  ["ليش الثانية بتطول؟"], ["كرونوستاسيس"])
        self.assertTrue(ok["pass"])
        leak = gate([], ["هذا هو الكرونوستاسيس"], ["كرونوستاسيس"])
        self.assertFalse(leak["pass"])
        out = gate([{"label": "x", "x": 0, "y": 0, "w": 1080, "h": 100}], [], [])
        self.assertFalse(out["pass"])
    def test_voice_benchmark_45(self):
        bench = load()
        self.assertEqual(bench["count"], 45)
        self.assertEqual(cer("مرآتك", "مرآتك"), 0.0)
        self.assertGreater(cer("مرآتك", "المرأة"), 0.03)
        perfect = [{"id": s["id"], "transcript": s["text"], "f0_hz": 120,
                    "wpm": 155, "lufs": -14} for s in bench["sentences"]]
        self.assertTrue(evaluate(perfect)["pass"])
        self.assertFalse(evaluate(perfect[:10])["pass"])
    def test_unknown_glyphs_arabic_clean(self):
        self.assertEqual(unknown_glyphs("ليش أول ثانية بالساعة بتطول؟"), [])

if __name__ == "__main__":
    unittest.main()
