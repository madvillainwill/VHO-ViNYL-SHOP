"""End-to-end checks with generated pixels and temporary output folders."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import art
import shop


class ShopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "input image.png"
        self.out = self.root / "test output"
        self.stack = self.out / "layers.json"
        self.png = self.out / "preview.png"
        y, x = np.mgrid[:32, :48]
        self.target = np.stack([x * 5, y * 7, (x + y) * 3,
                                np.where((x - 24)**2 + (y - 16)**2 < 180, 128, 127)],
                               axis=2).astype(np.uint8)
        Image.fromarray(self.target).save(self.source)

    def test_command_line_roundtrip(self):
        original = self.source.read_bytes()
        result = subprocess.run(
            [sys.executable, "-B", str(SRC / "shop.py"), str(self.source),
             str(self.out), "--layers", "12", "--quality", "Quick"],
            cwd=self.root, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("12/12", result.stdout)
        self.assertEqual(self.source.read_bytes(), original)
        self.assertEqual(set(self.out.iterdir()), {self.stack, self.png})
        self.assertEqual(json.loads(self.stack.read_text())["shapes"][0]["color"], [0] * 4)
        w, h, body = art.load_json(self.stack)
        self.assertEqual((w, h, len(body)), (48, 32, 12))
        self.assertEqual(art.bounds(w, h, body), (0, 0))
        with Image.open(self.png) as image:
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.size, (w, h))
            self.assertEqual(image.tobytes(), art.raster(w, h, body).tobytes())
            alpha = np.asarray(image)[..., 3]
            self.assertEqual(set(np.unique(alpha)), {0, 255})
            self.assertFalse(alpha[self.target[..., 3] < 128].any())

    def test_budget_can_stop_early(self):
        Image.new("RGBA", (3, 3), (0, 0, 0, 255)).save(self.source)
        self.assertEqual(shop.generate(self.source, self.out), 1)
        self.assertEqual(len(art.load_json(self.stack)[2]), 1)

    def test_existing_outputs_survive(self):
        self.out.mkdir()
        for path in (self.stack, self.png):
            with self.subTest(path=path):
                path.write_bytes(b"existing data")
                with self.assertRaises(FileExistsError):
                    shop.generate(self.source, self.out, 1)
                self.assertEqual(list(self.out.iterdir()), [path])
                self.assertEqual(path.read_bytes(), b"existing data")
                path.unlink()

    def test_new_preview_during_render_survives(self):
        def competing_writer(*args):
            self.png.write_bytes(b"other output")
            return render(*args)

        render = shop.render
        with patch.object(shop, "render", competing_writer), self.assertRaises(FileExistsError):
            shop.generate(self.source, self.out, 1)
        self.assertEqual(self.png.read_bytes(), b"other output")
        self.assertFalse(self.stack.exists())

    def test_failed_save_cleans_own_files(self):
        with patch.object(Image.Image, "save", side_effect=OSError("full disk")):
            with self.assertRaisesRegex(OSError, "full disk"):
                shop.generate(self.source, self.out, 1)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_corrupt_saved_stack_is_rejected(self):
        with patch.object(art, "load_json", return_value=(48, 32, [])):
            with self.assertRaisesRegex(ValueError, "differ"):
                shop.generate(self.source, self.out, 1)
        self.assertEqual(list(self.out.iterdir()), [])

    def test_no_pixels_leak(self):
        with patch.object(art, "raster", return_value=Image.new("RGBA", (48, 32), "black")):
            with self.assertRaisesRegex(ValueError, "silhouette"):
                shop.generate(self.source, self.out, 1)
        self.assertEqual(list(self.out.iterdir()), [])

    def check_rejection(self, *options):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as exit_code:
            shop.main([str(self.source), str(self.out), *options])
        self.assertEqual(exit_code.exception.code, 2)
        self.assertIn("error:", errors.getvalue())
        self.assertFalse(self.out.exists())

    def test_bad_arguments(self):
        for value in ("-1", "0", "1.5", str(shop.MAX_LAYERS + 1)):
            self.check_rejection("--layers", value)
        self.check_rejection("--quality", "invalid")

    def test_bad_images(self):
        self.source.unlink()
        self.check_rejection()
        self.source.write_bytes(b"not a PNG")
        self.check_rejection()
        for size in ((1, 1), (32, 32), (8193, 1), (2049, 2048)):
            Image.new("RGBA", size).save(self.source)
            self.check_rejection()
        Image.new("RGBA", (32, 32), "red").save(
            self.source, save_all=True, append_images=[Image.new("RGBA", (32, 32), "blue")])
        self.check_rejection()

    def test_damaged_chunks_stop_before_fitting(self):
        png = self.source.read_bytes()
        # Corrupt the CRC after IDAT without changing the compressed pixels.
        tag = png.index(b"IDAT")
        crc = tag + 4 + int.from_bytes(png[tag-4:tag], "big")
        bad_crc = png[:crc] + bytes([png[crc] ^ 1]) + png[crc+1:]
        for data in (png[:-12], png[:-1], png[:-1] + b"\x00", bad_crc):
            with self.subTest(length=len(data)), patch.object(shop, "fit") as fit:
                self.source.write_bytes(data)
                self.check_rejection("--layers", "1")
                fit.assert_not_called()
                self.assertEqual(self.source.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
