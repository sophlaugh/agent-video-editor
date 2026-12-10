import unittest
from edit_history import EditHistory

class EditHistoryTests(unittest.TestCase):
    def test_approval_undo_redo(self):
        h=EditHistory({"a":10})
        tracks=[{"kind":"video","clips":[{"id":"v","asset":"a","at":0,"start":1,"duration":3}]},{"kind":"audio","clips":[{"id":"a","asset":"a","at":0,"start":1,"duration":3}]}]
        h.propose(tracks,0)
        self.assertEqual(h.tracks,[])
        h.approve(0)
        self.assertEqual(h.tracks,tracks)
        with self.assertRaises(ValueError): h.undo(0)
        h.undo(1)
        self.assertEqual(h.tracks,[])
        h.redo(2)
        self.assertEqual(h.tracks,tracks)
        h.propose([],3)
        h.reject(3)
        self.assertEqual(h.tracks,tracks)
    def test_invalid_bounds(self):
        h=EditHistory({"a":2})
        with self.assertRaises(ValueError):
            h.propose([{"kind":"video","clips":[{"id":"v","asset":"a","at":0,"start":1,"duration":3}]}],0)
