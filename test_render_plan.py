"""Exercise the actual FFmpeg composition, not just command construction."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from render_plan import command

class RenderPlanTests(unittest.TestCase):
    def test_positioned_clips_and_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.mp4"
            output = Path(directory) / "output.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                            "-i", "color=red:s=160x120:r=30:d=2", "-f", "lavfi",
                            "-i", "sine=frequency=440:duration=2", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", str(source)],
                           check=True, timeout=30)
            def clip(id, at, start, duration):
                return dict(id=id, asset="source", at=at, start=start, duration=duration)
            state = dict(assets={"source": 2}, tracks=[
                dict(kind="video", clips=[clip("v1", 0, 0, .5), clip("v2", 1, .5, .5)]),
                dict(kind="audio", clips=[clip("a1", 0, 0, 1.5)])])
            subprocess.run(command(source, output, state), check=True, timeout=60)
            probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error",
                "-show_streams", "-show_format", "-of", "json", str(output)], timeout=15))
            self.assertEqual({s["codec_type"] for s in probe["streams"]}, {"video", "audio"})
            self.assertAlmostEqual(float(probe["format"]["duration"]), 1.5, delta=.12)
            for t, red in [(0.2, True), (0.75, False), (1.2, True)]:
                pixel = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(t),
                    "-i", str(output), "-frames:v", "1", "-vf", "crop=2:2:640:360,scale=1:1",
                    "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], timeout=15)
                self.assertEqual(len(pixel), 3)
                self.assertEqual(pixel[0] > 150, red)

    def test_rejects_render_duration_over_limit(self):
        state = dict(assets={"source": 200}, tracks=[dict(kind="video", clips=[
            dict(id="v", asset="source", at=0, start=0, duration=121)])])
        with self.assertRaises(ValueError):
            command("source.mp4", "output.mp4", state)
