import tempfile, unittest
from pathlib import Path
from storage import Store

class EditorialStorageTests(unittest.TestCase):
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db"
            s=Store(path)
            s.snapshot("j",dict(version=3,source_duration=10,start=0,duration=5,audio=True))
            initial=s.edit("j")
            self.assertEqual(len(initial["tracks"]),2)
            tracks=initial["tracks"][:1]
            s.edit("j","propose",0,tracks)
            s=Store(path)
            self.assertEqual(len(s.edit("j")["tracks"]),2)
            self.assertEqual(s.edit("j","approve",0)["tracks"],tracks)
            with self.assertRaises(ValueError): s.edit("j","undo",0)
            self.assertEqual(len(s.edit("j","undo",1)["tracks"]),2)
            self.assertEqual(s.edit("j","redo",2)["tracks"],tracks)
            self.assertEqual(Store(path).edit("j")["revision"],3)
