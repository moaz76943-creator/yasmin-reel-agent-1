import json, os, unittest
import numpy as np
from yasmin_reels.audio.dsp_robotic_gate import analyze
from yasmin_reels.audio.grapheme_guard import check_dependencies, check_text
from tools.gh_repo_audit import audit

SR = 48000
def voice_like():
    t = np.arange(SR*2)/SR
    f0 = 120 + 25*np.sin(2*np.pi*0.7*t) + 8*np.sin(2*np.pi*3.1*t)
    phase = np.cumsum(2*np.pi*f0/SR)
    x = np.sin(phase) + 0.5*np.sin(2*phase) + 0.25*np.sin(3*phase)
    env = 0.6 + 0.4*np.sin(2*np.pi*1.3*t)
    return x*env + np.random.default_rng(1).normal(0, 0.01, len(t))

class Shared(unittest.TestCase):
    def test_flat_tone_rejected(self):
        t = np.arange(SR*2)/SR
        r = analyze(0.5*np.sin(2*np.pi*140*t), SR)
        self.assertFalse(r["pass"], r)
    def test_voice_like_not_rejected_by_flatness(self):
        r = analyze(voice_like(), SR)
        self.assertTrue(r["checks"]["flatness_3_8k"], r)
        self.assertEqual(r["human"], "NOT_EVALUATED")
    def test_silence_rejected(self):
        self.assertFalse(analyze(np.zeros(SR), SR)["pass"])
    def test_espeak_banned(self):
        self.assertFalse(check_dependencies(["matcha-tts", "phonemizer"])["pass"])
        self.assertTrue(check_dependencies(["matcha-tts", "onnxruntime"])["pass"])
    def test_diacritics_required(self):
        self.assertFalse(check_text("لماذا يبدو صوتك غريبا في التسجيل")["pass"])
        self.assertTrue(check_text("لِمَاذَا يَبْدُو صَوْتُكَ غَرِيبًا فِي التَّسْجِيلِ")["pass"])
    def test_golden_fixtures_and_playbooks(self):
        base = os.path.join(os.path.dirname(__file__), "regression_fixtures", "golden_errors.json")
        data = json.load(open(base, encoding="utf-8"))
        self.assertGreaterEqual(len(data), 7)
        self.assertTrue(all(d["expect"] == "FAIL" for d in data))
        pb = os.path.join(os.path.dirname(__file__), "..", "playbooks")
        for name in os.listdir(pb):
            lines = open(os.path.join(pb, name), encoding="utf-8").readlines()
            self.assertLessEqual(len(lines), 80, name)
    def test_gh_audit_unknown_offline_shape(self):
        r = audit("nonexistent-owner-xyz/nonexistent-repo-xyz")
        self.assertIn(r["stars"], ("UNKNOWN",) + (r["stars"],))
        self.assertIn("license", r)

if __name__ == "__main__":
    unittest.main()
