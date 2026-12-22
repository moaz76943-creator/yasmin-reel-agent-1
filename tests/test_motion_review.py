import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.qa_gate import contact_sheet, freeze_starts


class MotionReview(unittest.TestCase):
    def test_end_freeze_and_last_row(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'late.mkv'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',
                'testsrc2=s=90x160:r=10:d=11','-vf','tpad=stop_mode=clone:stop_duration=2',
                '-c:v','ffv1',str(path)], check=True)
            starts = freeze_starts(path)
            self.assertEqual(len(starts),1)
            self.assertAlmostEqual(starts[0],11,delta=.2)
            sheet = contact_sheet(path, path.with_suffix('.png'))
            pixels = subprocess.check_output(['ffmpeg','-v','error','-i',str(sheet),
                '-vf','crop=216:384:864:768','-pix_fmt','gray','-f','rawvideo','-'])
            self.assertGreater(max(pixels), 100)

    def test_continuous(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'move.mkv'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',
                'testsrc2=s=90x160:r=10:d=2','-c:v','ffv1',str(path)], check=True)
            self.assertEqual(freeze_starts(path), [])
