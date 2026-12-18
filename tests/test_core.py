import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from yasmin_reels.aligner import align_proportional, caption_html
from yasmin_reels.config import check_tool, check_text, safe_box
from yasmin_reels.fallback_render import scene_plan
from yasmin_reels.tts_router import PROVIDERS, synthesize
from yasmin_reels.postiz import schedule_post
from bots.telegram_approval_bot import approval_keyboard, handle_callback

class Core(unittest.TestCase):
    def test_banned_tools(self):
        for t in ["remotion", "xtts-v2", "flux.2-dev", "fish-audio"]:
            with self.assertRaises(ValueError):
                check_tool(t)
    def test_piper_disabled_a5(self):
        self.assertFalse(PROVIDERS["piper"].enabled)
        with self.assertRaises(RuntimeError):
            synthesize("مرحبا", Path("/tmp/x.wav"), provider="piper")
    def test_align_rtl(self):
        words = align_proportional("كلمة على طرف اللسان", 4.0)
        self.assertEqual(len(words), 4)
        self.assertLessEqual(words[-1].end, 4.01)
        self.assertIn('dir="rtl"', caption_html(words))
    def test_pacing_safe(self):
        self.assertEqual(scene_plan(10), [0.0, 3.0, 6.0, 9.0])
        x0, y0, x1, y1 = safe_box()
        self.assertGreaterEqual(y0, 268); self.assertLessEqual(y1, 1498)
    def test_family_filter(self):
        self.assertTrue(check_text("مشروب كحول"))
        self.assertFalse(check_text("تعلم كلمة جديدة"))
    def test_no_publish_without_approval(self):
        with self.assertRaises(PermissionError):
            schedule_post("hi", approved=False)
    def test_bot_buttons(self):
        kb = approval_keyboard("j1")["inline_keyboard"][0]
        self.assertEqual(len(kb), 3)
        self.assertEqual(handle_callback("approve:j1"), "approved:j1")

if __name__ == "__main__":
    unittest.main()
