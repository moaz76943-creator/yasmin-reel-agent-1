import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image
from yasmin_reels.pipeline import run_demo
from tools.qa_gate import check

class Pipeline(unittest.TestCase):
    def test_demo_reel_and_carousel_pass_qa(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "demo"
            result = run_demo(out, duration=10.0)
            qa = check(Path(result["reel"]), out / "script.txt")
            self.assertTrue(qa["pass"], qa)
            self.assertTrue(Path(qa["contact_sheet"]).exists())
            sizes = [Image.open(s).size for s in result["slides"]]
            self.assertIn((1080, 1350), sizes)
            self.assertIn((1080, 1080), sizes)

if __name__ == "__main__":
    unittest.main()
