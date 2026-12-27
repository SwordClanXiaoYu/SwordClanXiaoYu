import unittest
from matrix import *
from benchmark import scenes

class GridTests(unittest.TestCase):
    def test_descent(self):
        for a,b in scenes(sample()):
            trace=optimize(a,b)
            self.assertEqual(trace,optimize(a,b,"scan"))
            adj=graph(a)
            state=a.copy()
            last=energy(state,b,adj)
            for p,v,loss in trace:
                state[p]=v
                self.assertLess(loss,last)
                self.assertEqual(loss,energy(state,b,adj))
                last=loss
            self.assertEqual(state,b)

    def test_cycle(self):
        base=sample()
        for g in [base,dict.fromkeys(base,4),dict.fromkeys(base,0),
                  dict(list(base.items())[3:-3])]:
            frames=[f for f,*_ in timeline(g)]
            self.assertEqual(len(frames),38*FPS)
            self.assertEqual(frames[0],g)
            self.assertEqual(frames[2*FPS-1],water(g,0))
            self.assertEqual(frames[9*FPS-1],fish(g,0))
            self.assertEqual(frames[22*FPS-1],g)
            self.assertTrue(all(f==g for f in frames[22*FPS:]))
            self.assertNotEqual(frames[1],g)
            for f in frames[9*FPS:17*FPS]:
                self.assertTrue(set(f.values())<=set(INK))
            paths=list(story(g))
            for theme in PALETTES:
                root=ET.fromstring(render(paths,53,theme,38))
                self.assertEqual(len(root),len(g))
                for cell in root:
                    for attr in cell:
                        self.assertEqual(attr.get("attributeName"),"fill")
                        self.assertEqual(attr.get("dur"),"38s")

