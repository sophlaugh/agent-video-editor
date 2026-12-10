import unittest, subprocess, tempfile, shutil, json
from pathlib import Path
from unittest.mock import patch
import app

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class RenderTest(unittest.TestCase):
    def test_render(self):
        with tempfile.TemporaryDirectory() as d, patch.object(app,"ROOT",Path(d)), patch.object(app,"JOBS",{"test":[]}):
            p=Path(d)/"test"; p.mkdir()
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=red:s=160x120:r=24","-f","lavfi","-i","sine=frequency=440","-t","3","-c:v","libx264","-c:a","aac",str(p/"input.mp4")],check=True)
            app.run("test",0.5,1.5,0.8)
            self.assertEqual(app.JOBS["test"][-1]["state"],"done",app.JOBS["test"])
            meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p/"output.mp4")]))
            self.assertEqual({s["codec_type"] for s in meta["streams"]},{"video","audio"})
            self.assertAlmostEqual(float(meta["format"]["duration"]),1.5,delta=0.15)
    def test_invalid_media(self):
        with tempfile.TemporaryDirectory() as d, patch.object(app,"ROOT",Path(d)), patch.object(app,"JOBS",{"test":[]}):
            p=Path(d)/"test"; p.mkdir(); (p/"input.mp4").write_bytes(b"invalid")
            app.run("test",0,1,1)
            self.assertEqual(app.JOBS["test"][-1]["state"],"error")
if __name__=="__main__": unittest.main()
