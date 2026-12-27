import unittest
from matrix import GRID, FPS, INK, PALETTES, ET, fish, sequence, water, build
from pathlib import Path
from tempfile import TemporaryDirectory

class RippleTests(unittest.TestCase):
    def test_story(self):
        frames=list(sequence())
        self.assertEqual(len(frames),int(39.5*FPS))
        self.assertEqual(frames[0],water(GRID,-8))
        self.assertEqual(frames[-1],water(GRID,-8-1/FPS))
        self.assertTrue(all(len(f)==371 and set(f.values())<=set(range(5)) for f in frames))
        for i in range(480):
            frame=frames[372+i]
            self.assertEqual(frame,fish(GRID,i))
            self.assertTrue(set(frame.values())<=set(INK))
        self.assertGreater(sum(frames[372+16*FPS].values()),sum(frames[372].values()))
        self.assertLess(sum(a!=b for a,b in zip(frames[0].values(),frames[-1].values())),60)

    def test_assets(self):
        with TemporaryDirectory() as folder:
            for name,raw in build(Path(folder)).items():
                self.assertEqual(raw,(Path(__file__).parent/'assets'/name).read_bytes())
                svg=ET.fromstring(raw)
                self.assertEqual(len(svg),371)
                for rect in svg:
                    self.assertEqual(len(rect),int(name.startswith('matrix')))
                    for a in rect:
                        self.assertEqual(a.get('dur'),'39.5s')
                        self.assertEqual(a.get('repeatCount'),'indefinite')
                        self.assertEqual(a.get('attributeName'),'fill')
                        values=a.get('values').split(';')
                        times=list(map(float,a.get('keyTimes').split(';')))
                        self.assertEqual(values[0],values[-1])
                        self.assertEqual(len(times),len(values))
                        self.assertEqual(times,sorted(set(times)))
                        self.assertEqual((times[0],times[-1]),(0,1))
