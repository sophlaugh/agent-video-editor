import unittest
from timeline import Project, plan

class TimelineTests(unittest.TestCase):
    def test_revision_and_undo(self):
        p=Project(30)
        s=p.apply("Editor",{"start":2,"duration":10},0)
        self.assertEqual(s.version,1)
        with self.assertRaises(ValueError): p.apply("Audio",{"audio":False},0)
        with self.assertRaises(ValueError): p.apply("Audio",{"duration":3},1)
        with self.assertRaises(ValueError): p.apply("Colorist",{"saturation":float("nan")},1)
        self.assertEqual(p.undo(1).duration,30)
        self.assertEqual(p.state.version,2)
    def test_parallel_plan(self):
        events=[]
        s=plan(30,25,20,0.8,True,lambda *e:events.append(e))
        self.assertEqual((s.start,s.duration,s.saturation,s.audio,s.version),(25,5,0.8,True,3))
        self.assertEqual({e[0] for e in events if e[1]=="applied"},{"Editor","Colorist","Audio"})
    def test_invalid_trim(self):
        with self.assertRaises(ValueError): plan(5,5,1,1,False,lambda *e:None)
