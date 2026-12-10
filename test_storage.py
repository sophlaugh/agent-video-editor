import tempfile,unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from storage import Store

class StorageTests(unittest.TestCase):
    def test_reopen_and_concurrent_events(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"project.sqlite"
            s=Store(path)
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda n:s.append("job",{"value":n}),range(16)))
            s.snapshot("job",{"version":1,"duration":5})
            s.snapshot("job",{"version":2,"duration":3})
            s=Store(path)
            self.assertEqual([e["seq"] for e in s.events("job")],list(range(1,17)))
            self.assertEqual(s.latest("job")["duration"],3)
            self.assertIsNone(s.latest("missing"))
