"""Regression checks for the portable fitting engine. Does not touch user data."""
import json
from pathlib import Path
import sys
import unittest
import math
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from cpu import Engine
import art


def fixture(n=64):
    y,x = np.mgrid[:n,:n]
    t = np.zeros((n,n,4), np.uint8)
    t[...,0] = (x*17)%256
    t[...,1] = (y*6)%256
    t[...,2] = ((x+y)*19)%256
    t[...,3] = np.where((x-n*.5)**2+(y-n*.5)**2 < (n*.45)**2, 255, 0)
    t[(x>n*.6) & (y>n*.6),3] = 127
    t[(x==15) & (y==29),3] = 128
    t[n//2,n//2] = [0,0,0,0]
    return t


def fit(e, n=20, start=0):
    body = []
    for j in range(start, n):
        a = e.propose(j)
        if a is None:
            break
        prev = e.error.sum()
        e.apply(a)
        if prev <= e.error.sum():
            raise AssertionError("Non-improving stroke")
        body.append(a)
    return body


class CpuTests(unittest.TestCase):
    def test_replay(self):
        t = fixture()
        for mode in ('Balanced','Quick'):
            make = lambda: Engine(t, seed=7, quality=mode)
            e = make()
            self.assertEqual(e.propose(0),e.propose(0))
            original = fit(e, 64)
            self.assertEqual(len(original), 64)
            self.assertEqual(fit(make(),64), original)
            other = make()
            for a in json.loads(json.dumps(original[:25])):
                other.apply(a)
            self.assertEqual(fit(other,64,25), original[25:])
            np.testing.assert_array_equal(e.error,other.error)
            self.assertTrue(np.all(e.error>=0))

    def test_masks(self):
        t = fixture()
        w = np.ones((64,64))
        w[18:33,9:19] = 0
        w[30:,47:] = 4
        e = Engine(t, seed=0, weight=w)
        body = fit(e,80)
        self.assertEqual(art.bounds(64,64,body), (0,0))
        out = np.asarray(art.raster(64,64,body))
        self.assertFalse(out[(t[...,3] < 128)|(w == 0),3].any())
        self.assertTrue(set(np.unique(out[...,3]))=={0,255})
        self.assertEqual([a['score'] for a in body],sorted([a['score'] for a in body], reverse=True))
        for a in body:
            self.assertTrue(all(type(i) is int for i in a['color']+a['data']))

    def test_empty_and_tiny(self):
        for n in (1,2,3,8):
            blank = np.zeros((n,n,4),np.uint8)
            self.assertIsNone(Engine(blank).propose(0))
            blank[...,3] = 255
            self.assertIsNone(Engine(blank,weight=np.zeros((n,n))).propose(0))
            if n<3:
                self.assertIsNone(Engine(blank).propose(0))
            if n==3:
                e = Engine(blank)
                a=e.propose(0)
                self.assertEqual(a['color'],[0,0,0,255])
                e.apply(a)
                self.assertIsNone(e.propose(1))
        t=np.zeros((500,600,4),np.uint8)
        t[:,200,3]=255
        self.assertIsNone(Engine(t).propose(0))
        t[11,199:202,3]=255
        a=Engine(t).propose(0)
        self.assertEqual(a['data'][:2], [200,11])

    def test_transparent_rgb_independence(self):
        t=fixture()
        alt=t.copy()
        alt[t[...,3]<128,:3]=255
        self.assertEqual(fit(Engine(t,quality='Quick')),fit(Engine(alt,quality='Quick')))

    def test_rotated_stroke_preserves_a_single_clear_pixel(self):
        # Both ellipses have the same bounding box. Only one covers the gap.
        target = np.full((21, 21, 4), 255, dtype=np.uint8)
        target[14, 14, 3] = 127
        engine = Engine(target)
        across, beside = [10, 10, 8, 1, 45], [10, 10, 8, 1, 135]
        gains, _ = engine._score(np.array([across, beside]))
        self.assertEqual(gains[0], -np.inf)
        self.assertGreater(gains[1], 0)
        error, prefix = engine.error.copy(), engine.prefix.copy()
        stroke = dict(type=16, color=[255] * 4, data=across)
        with self.assertRaisesRegex(ValueError, "silhouette"):
            engine.apply(stroke)
        np.testing.assert_array_equal(engine.error, error)
        np.testing.assert_array_equal(engine.prefix, prefix)
        engine.apply(dict(stroke, data=beside))
        self.assertAlmostEqual(float((error - engine.error).sum()), float(gains[1]))

    def test_validation(self):
        t=fixture()
        for w in [np.full((64,64),np.nan),np.zeros((20,64)),np.full((64,64),-1)]:
            with self.assertRaises(ValueError): Engine(t,weight=w)
        for target in (None,np.zeros((1,1)),t[:,:,:3],t.astype(float)):
            with self.assertRaises(ValueError): Engine(target)
        e=Engine(t)
        for data in [[20,20,200,1,45],[31,31,2,2,60],[40,40,0,1,20],[21.,21.,3,3,0]]:
            with self.assertRaises(ValueError):e.apply(dict(type=16,color=[0,0,0,255],data=data))
        with self.assertRaises(ValueError):e.apply(dict(type=16,color=[0,0,0,140],data=[21,21,3,3,0]))

    def test_exact_gain(self):
        t=fixture()
        e=Engine(t)
        fit(e,30)
        rng=np.random.default_rng(24)
        p=rng.integers([0,0,1,1,0],[64,64,21,21,180],size=(3000,5))
        gain,rgb=e._score(p)
        for row,g,c in zip(p,gain,rgb):
            try:
                iy,ix,m=e._mask(row.tolist())
            except ValueError:
                self.assertFalse(math.isfinite(g))
                continue
            if not e.visible[iy,ix][m].all():
                self.assertFalse(math.isfinite(g))
                continue
            tgt=t[iy,ix,:3][m].astype(float)
            d = ((tgt-c)**2 * np.array([.30,.45,.25])).sum()
            self.assertAlmostEqual(float(g),float(e.error[iy,ix][m].sum()-d),places=5)


if __name__ == '__main__':
    unittest.main(verbosity=2)
