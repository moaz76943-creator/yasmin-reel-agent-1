import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.qa_gate import check
from yasmin_reels.postiz import schedule_post
from yasmin_reels.rights.internal_only import mark, publish_allowed


class ReleaseBoundary(unittest.TestCase):
    def test_replacement_invalidates_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'sample.mp4'
            p.write_bytes(b'first')
            sha = mark(p, 'human', 'CLEARED')['sha256']
            self.assertTrue(publish_allowed(p, sha)['pass'])
            p.write_bytes(b'second')
            self.assertFalse(publish_allowed(p, sha)['pass'])
            p.unlink()
            self.assertFalse(publish_allowed(p, sha)['pass'])

    def test_no_implicit_schedule(self):
        with patch.dict(os.environ, {'AUTOPILOT': '1'}), patch('urllib.request.urlopen') as send:
            with self.assertRaises(PermissionError):
                schedule_post('test', approved=False)
            send.assert_not_called()

    def test_no_voice_track(self):
        probe = {'format': {'duration': '10'}, 'streams': [
            dict(codec_type='video', width=1080, height=1920, avg_frame_rate='0/0')]}
        with patch('tools.qa_gate.probe', return_value=probe), patch('tools.qa_gate.contact_sheet'):
            report = check(Path('test.mp4'))
        self.assertFalse(report['pass'])
        self.assertFalse(report['publish_approved'])
        self.assertIsNone(report['lufs'])
