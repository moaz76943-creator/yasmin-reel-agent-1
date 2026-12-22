import tempfile
import subprocess
import unittest
from pathlib import Path
from tools.qa_gate import check, stream_timing


class TrackTiming(unittest.TestCase):
    def test_unmeasurable(self):
        track = dict(start_time='0', duration='10')
        for value in ('N/A', None, 'nan', '-1'):
            self.assertIsNone(stream_timing(track, dict(track, duration=value)))

    def test_late_audio_in_real_export(self):
        with tempfile.TemporaryDirectory() as temp:
            for offset in (0, .45):
                path = Path(temp) / f'{offset}.mp4'
                subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',
                    'testsrc2=s=90x160:r=30:d=2','-itsoffset',str(offset),
                    '-f','lavfi','-i','sine=d=2:r=48000','-c:v','libx264','-c:a','aac',str(path)],
                    check=True)
                result = check(path)
                self.assertTrue(result['checks']['av_duration_match'])
                self.assertEqual(result['checks']['av_boundaries'],offset==0)
                self.assertAlmostEqual(result['audio_minus_video']['start_s'],offset,delta=.03)
