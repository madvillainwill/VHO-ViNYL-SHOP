"""Synthetic renderer regression tests."""
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import art

BG = {"type": 1, "data": [0, 0, 16, 16], "color": [65, 120, 35, 0], "score": 1}
RED = [255, 0, 0, 128]
BLUE = [0, 0, 255, 128]


def ellipse(data=(8, 8, 3, 3, 0), color=RED):
    return {"type": 16, "data": list(data), "color": color, "score": 0.1}


class Renderer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.json = Path(tmp.name) / "混合 test layer.JSON"

    def stack(self, *shapes):
        self.json.write_text(json.dumps({"shapes": shapes}), encoding="utf-8-sig")
        return art.load_json(self.json)

    def test_no_layers_no_leak(self):
        for rgb in [[255] * 3, [0] * 3, [3, 255, 25]]:
            w, h, body = self.stack(dict(BG, color=rgb + [0]))
            self.assertEqual((w, h, body), (16, 16, []))
            self.assertFalse(np.asarray(art.raster(w, h, body)).any())

    def test_opaque_black(self):
        black = ellipse(color=[0, 0, 0, 255])
        result = art.raster(*self.stack(BG, black))
        self.assertEqual(result.getpixel((8, 8)), (0, 0, 0, 255))

    def test_single_alpha(self):
        for c in [[0, 0, 0, 0], [255, 255, 255, 0]]:
            result = art.raster(*self.stack(dict(BG, color=c), ellipse()))
            self.assertEqual(result.getpixel((8, 8)), tuple(RED))
            car = Image.new("RGBA", result.size, (128, 128, 128, 255))
            self.assertEqual(Image.alpha_composite(car, result).getpixel((8, 8)), (192, 64, 64, 255))

    def test_background_rect_alpha_and_pad(self):
        bg = dict(BG, color=BLUE)
        result = art.raster(*self.stack(bg, ellipse()), pad=3)
        self.assertEqual(result.size, (22, 22))
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0, 0))
        self.assertEqual(result.getpixel((3, 3)), tuple(BLUE))
        self.assertEqual(result.getpixel((11, 11)), (170, 0, 85, 192))

    def test_order_transparency_and_incremental(self):
        body = [ellipse(), ellipse(color=BLUE), ellipse(color=[1, 2, 3, 0])]
        canvas = np.zeros((16, 16, 4), np.float32)
        for s in body:
            art.draw(canvas, s)
        self.assertLessEqual(float(canvas.max()), 1)
        self.assertGreaterEqual(float(canvas.min()), 0)
        orig = canvas.copy()
        result = art.rgba(canvas)
        np.testing.assert_array_equal(orig, canvas)
        self.assertEqual(result.tobytes(), art.raster(16, 16, body).tobytes())
        self.assertEqual(result.getpixel((8, 8)), (85, 0, 170, 192))
        self.assertEqual(art.raster(16, 16, body[::-1]).getpixel((8, 8)), (170, 0, 85, 192))

    def test_rotation_and_grids(self):
        for angle in tuple(range(360)) + (0.1, 57.73, -401.5):
            e = ellipse([8, 8, 1, 1, angle])
            for off, count in ((0, 5), (.5, 4)):
                plane = np.asarray(art.raster(16, 16, [e], offset=off))[..., 3]
                self.assertEqual(int(np.count_nonzero(plane)), count)

    def test_precise_boundary(self):
        e = ellipse([10, 114, 7, 11, 45])
        self.assertEqual(art.raster(32, 128, [e]).getpixel((12, 105)), tuple(RED))

    def test_fractional_geometry(self):
        e = ellipse([8.625, 8.375, 2.65, .9, 78.9])
        self.assertEqual(self.stack(BG, e)[2], [e])

    def test_rotated_extents(self):
        e = ellipse([8, 8, 12, 2, 90])
        self.assertEqual(art.bounds(16, 16, [e]), (1, 5))
        self.assertEqual(art.bounds(16, 16, [ellipse(), dict(e, color=[1,2,3,0])]), (0, 0))
        im = art.raster(16, 16, [e], pad=5)
        self.assertEqual(im.getpixel((13, 25)), tuple(RED))
        self.assertEqual(im.crop((5, 5, 21, 21)).tobytes(), art.raster(16, 16, [e]).tobytes())

    def test_randomized_against_independent_reference(self):
        rng = np.random.default_rng(170)
        for off in (0.0, 0.5):
            rows, cols = np.mgrid[:96, :128]
            for i in range(80):
                x, y, a, b, angle = rng.uniform([-75, -60, .4, .4, -360], [177, 120, 130, 80, 360])
                dx, dy = cols + off - x, rows + off - y
                c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
                expected = (((dx*c + dy*s)/a)**2 + ((dy*c-dx*s)/b)**2 <= 1 + 1e-12)
                e = ellipse([float(k) for k in [x, y, a, b, angle]])
                arr = np.asarray(art.raster(128, 96, [e], offset=off))
                np.testing.assert_array_equal(arr[..., 3] > 0, expected)

    def test_large_clipped_ellipse(self):
        im = art.raster(800, 600, [ellipse([400, 300, 1000000, 999999, 90])])
        self.assertEqual(im.getextrema(), tuple((v, v) for v in RED))
        im = art.raster(800, 600, [ellipse([-900000, -900000, 12, 12, 0])])
        self.assertFalse(im.getbbox())

    def test_reject_shapes(self):
        e = ellipse()
        for shape in (
            None, {}, dict(e, type=0), dict(e, type=2), dict(e, type=True),
            dict(e, data=[1,2,3,4]), dict(e, data=[1,2,3,4,float("inf")]),
            dict(e, data=[1,2,0,4,5]), dict(e, data=[1,2,-1,4,5]),
            dict(e, data=[1,2,4,4,1e20]), dict(e, score=float("nan")),
            dict(e, color=[0,0,0,256]), dict(e, color=[0,0,0,0.5]), dict(e, color=[0,0,0]),
            dict(BG, data=[3, 2, 5, 7]),
        ):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                self.stack(BG, shape)

    def test_corrupt_files(self):
        for data in [b"", b"[]", b'{"shapes": [', b'{"shapes":[],"shapes":[]}', b'{', b"["*3000, b"\xff\xfe\x00", b" "*(art.MAX_BYTES+1)]:
            self.json.write_bytes(data)
            with self.assertRaises(ValueError):
                art.load_json(self.json)

    def test_reject_canvas(self):
        for w, h in ((0, 0), (999999, 4), (1.5, 1), (8192, 8192), (1, 9000), (True, 10), ("5", 4)):
            with self.assertRaises(ValueError):
                self.stack(dict(BG, data=[0, 0, w, h]))
        with self.assertRaises(ValueError):
            self.stack(ellipse())
        with self.assertRaises(ValueError):
            self.stack(BG, *([ellipse()] * (art.MAX_LAYERS+1)))
        for pad, offset in ((-1, 0), (5, 1), (999999, .5)):
            with self.assertRaises(ValueError):
                art.raster(2, 2, [], pad, offset)

    def test_interrupted_checkpoint(self):
        self.assertIsNone(self.stack(BG, dict(ellipse(), score=None))[2][0]["score"])

    def test_replay_command_from_json_alone(self):
        self.stack(BG, ellipse([8, 8, 1, 1, 0]))
        original = self.json.read_bytes()
        for args, pixels in [([], 5), (["--offset", "0.5"], 4)]:
            png = self.json.with_name(f"test {pixels}.png")
            result = subprocess.run(
                [sys.executable, "-B", str(ROOT / "src" / "art.py"), str(self.json), str(png), *args],
                cwd=self.json.parent, capture_output=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(png) as image:
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((8, 8)), tuple(RED))
                self.assertEqual(np.count_nonzero(np.asarray(image)[..., 3]), pixels)
            self.assertEqual(self.json.read_bytes(), original)

    def test_replay_refuses_bad_stack_and_existing_output(self):
        png = self.json.with_suffix(".png")
        self.json.write_bytes(b'{"shapes": [')
        with self.assertRaises(ValueError):
            art.replay(self.json, png)
        self.assertFalse(png.exists())
        self.stack(BG)
        with self.assertRaises(ValueError):
            art.replay(self.json, self.json)
        png.write_bytes(b"other artwork")
        with self.assertRaises(FileExistsError):
            art.replay(self.json, png)
        self.assertEqual(png.read_bytes(), b"other artwork")

    def test_failed_replay_keeps_original_and_discards_partial_png(self):
        self.stack(BG, ellipse())
        original = self.json.read_bytes()
        png = self.json.with_suffix(".png")
        with patch.object(Image.Image, "save", side_effect=OSError("full disk")):
            with self.assertRaisesRegex(OSError, "full disk"):
                art.replay(self.json, png)
        self.assertEqual(self.json.read_bytes(), original)
        self.assertFalse(png.exists())


if __name__ == "__main__":
    unittest.main()
