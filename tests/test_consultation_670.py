import math, tempfile, unittest
from pathlib import Path
import numpy as np
from PIL import Image
from yasmin_reels.qa.caption_frame_contrast import check_frame, contrast_ratio
from yasmin_reels.audio.lexicon import prepare, number_to_words
from yasmin_reels.audio.f0_gate import check as f0_check
from yasmin_reels.rights.internal_only import mark, publish_allowed
from yasmin_reels.render.phenomenon_contract import check_sequence
from yasmin_reels.qa.retention_map import check as retention_check
from yasmin_reels.config import ENABLE_SFX, SCALING_FROZEN

class T(unittest.TestCase):
    def test_contrast_actual_frame(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"f.png"; Image.new("RGB",(200,200),(240,240,240)).save(p)
            self.assertFalse(check_frame(p,(0,0,200,200))["pass"])  # white on light
            Image.new("RGB",(200,200),(10,10,20)).save(p)
            self.assertTrue(check_frame(p,(0,0,200,200))["pass"])
            self.assertFalse(check_frame(p,(0,0,999,200))["pass"])  # fail closed
    def test_lexicon(self):
        r = prepare("المرآة تخدعك 3 مرات في 45 ثانية")
        self.assertTrue(r["pass"]); self.assertNotIn("3", r["text"])
        self.assertEqual(number_to_words(45), "خمسة وأربعون")
    def test_f0_high_and_flat_rejected(self):
        sr=16000; t=np.arange(sr*2)/sr
        high=np.sin(2*np.pi*192*t); self.assertFalse(f0_check(high,sr)["pass"])
        flat=np.sin(2*np.pi*120*t); self.assertFalse(f0_check(flat,sr)["pass"])  # robotic flat
        varied=np.concatenate([np.sin(2*np.pi*f*np.arange(sr//2)/sr) for f in (100,130,110,140)])
        self.assertTrue(f0_check(varied,sr)["pass"])
    def test_internal_only_blocks_publish(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"v.wav"; p.write_bytes(b"RIFFtest")
            mark(p,"supertonic-m3","NOT_CLEARED")
            self.assertFalse(publish_allowed(p)["pass"])
            q=Path(d)/"w.wav"; q.write_bytes(b"RIFFok")
            m=mark(q,"owned","CLEARED")
            self.assertTrue(publish_allowed(q,m["sha256"])["pass"])
            self.assertFalse(publish_allowed(q,"wrong")["pass"])
    def test_phenomenon_and_retention(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.png"; Image.new("RGBA",(1080,1080),(0,0,0,0)).save(p)
            self.assertTrue(check_sequence([p])["pass"])
            q=Path(d)/"b.png"; Image.new("RGB",(800,800)).save(q)
            self.assertFalse(check_sequence([q])["pass"])
        good={"segments":{s:{"exit_risk":"x"} for s in ["teen","muted","science","passerby","sharer"]},
              "events_sec":[0,2,5,8,11],"options_shown_sec":2.5,"cta_count":1}
        self.assertTrue(retention_check(good)["pass"])
        bad=dict(good, events_sec=[0,9], cta_count=3)
        self.assertFalse(retention_check(bad)["pass"])
    def test_flags(self):
        self.assertFalse(ENABLE_SFX); self.assertTrue(SCALING_FROZEN)
if __name__=="__main__": unittest.main()
