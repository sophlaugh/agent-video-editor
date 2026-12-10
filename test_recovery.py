import tempfile,unittest,threading,json
from pathlib import Path
from urllib.request import urlopen
from unittest.mock import patch
from http.server import ThreadingHTTPServer
import app
from storage import Store

class RecoveryTests(unittest.TestCase):
    def test_recovered_media_and_history(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            job="a"*32
            p=root/job
            p.mkdir()
            (p/"input.mp4").write_bytes(b"source")
            (p/"output.mp4").write_bytes(b"export")
            store=Store(root/"db.sqlite")
            store.append(job,{"agent":"System","state":"done"})
            store.snapshot(job,{"version":3})
            with patch.object(app,"ROOT",root),patch.object(app,"STORE",Store(root/"db.sqlite")),patch.object(app,"JOBS",{}):
                server=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
                thread=threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    base="http://127.0.0.1:"+str(server.server_port)
                    def get(path):
                        with urlopen(base+path,timeout=5) as response: return response.read()
                    self.assertEqual(json.loads(get("/projects"))[0]["id"],job)
                    self.assertEqual(json.loads(get("/timeline/"+job))["version"],3)
                    self.assertEqual(get("/source/"+job),b"source")
                    self.assertEqual(get("/output/"+job),b"export")
                finally:
                    server.shutdown()
                    thread.join()
                    server.server_close()
