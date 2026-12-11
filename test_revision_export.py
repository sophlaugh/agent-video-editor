import tempfile,unittest,subprocess,threading
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import app
from storage import Store
from revision_export import render_revision

class RevisionExportTests(unittest.TestCase):
    def test_approved_revision(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); job="a"*32; folder=root/job; folder.mkdir()
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=red:s=160x120:d=2","-c:v","libx264",str(folder/"input.mp4")],check=True,timeout=30)
            store=Store(root/"db.sqlite")
            store.snapshot(job,dict(version=3,source_duration=2,start=0,duration=2,saturation=1,audio=False))
            store.append(job,dict(agent="System",state="done"))
            (folder/"output.mp4").write_bytes(b"old")
            state=store.edit(job)
            tracks=state["tracks"]; tracks[0]["clips"][0]["duration"]=1
            store.edit(job,"propose",0,tracks)
            state=store.edit(job,"approve",0)
            with patch.object(app,"ROOT",root),patch.object(app,"STORE",store),patch.object(app,"JOBS",{}):
                server=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
                thread=threading.Thread(target=server.serve_forever); thread.start()
                url=f"http://127.0.0.1:{server.server_port}/output/{job}"
                try:
                    with self.assertRaises(HTTPError) as err: urlopen(url,timeout=5)
                    self.assertEqual(err.exception.code,409)
                    result=render_revision(folder,state)
                    self.assertEqual(result.name,"revision-1.mp4")
                    with urlopen(url,timeout=5) as response: self.assertEqual(response.read(),result.read_bytes())
                    store.edit(job,"undo",1)
                    with self.assertRaises(HTTPError) as err: urlopen(url,timeout=5)
                    self.assertEqual(err.exception.code,409)
                finally:
                    server.shutdown(); thread.join(); server.server_close()
