"""CPU reference renderer for rotated ellipse layer JSON.

Colors stay in byte-encoded RGB space. Canvas storage is premultiplied float32
RGBA in [0,1]. The transparent header contributes no pixels and only the output
conversion produces straight RGBA. No car color, source image or mask is baked in.
"""
import argparse
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image

MAX_SIDE = 8192
MAX_PIXELS = 16_777_216
MAX_LAYERS = 10_000
MAX_BYTES = 8 * 1024 * 1024
_MAX_COORD = 1_000_000
_EPS = 1e-9


def _number(n):
    return type(n) in (int, float) and -_MAX_COORD <= n <= _MAX_COORD


def _dimensions(w, h, pad=0):
    if (not _number(w) or not _number(h) or int(w) != w or int(h) != h
            or min(w, h) < 1 or type(pad) is not int or pad < 0):
        raise ValueError("Canvas dimensions must be positive integers and padding nonnegative.")
    w, h = int(w) + 2 * pad, int(h) + 2 * pad
    if max(w, h) > MAX_SIDE or w * h > MAX_PIXELS:
        raise ValueError(f"Canvas exceeds {MAX_SIDE} pixels per side or {MAX_PIXELS:,} total pixels.")
    return w, h


def _validate(shape, w, h, header=False):
    if not isinstance(shape, dict):
        raise ValueError("Expected a shape object.")
    typ, data, color = shape.get("type"), shape.get("data"), shape.get("color")
    if type(typ) is not int or typ not in (1, 16):
        raise ValueError("Unsupported shape type. Use a canvas rectangle and rotated ellipses.")
    if header and typ != 1:
        raise ValueError("The first shape must describe the canvas.")
    if (not isinstance(color, (list, tuple)) or len(color) != 4
            or any(not _number(x) or not 0 <= x <= 255 or x != int(x) for x in color)):
        raise ValueError("Expected four RGBA bytes.")
    if (not isinstance(data, (list, tuple)) or len(data) != (4 if typ == 1 else 5)
            or not all(_number(x) for x in data)):
        raise ValueError("Invalid shape coordinates or rotation.")
    if typ == 1:
        if tuple(data) != (0, 0, w, h):
            raise ValueError("Only full-canvas background rectangles are supported.")
    elif min(data[2:4]) < 1e-6:
        raise ValueError("Ellipse radii must be positive.")
    # A null score is present in legacy checkpoints that were saved mid-run.
    if shape.get("score") is not None and not _number(shape["score"]):
        raise ValueError("Invalid shape score.")


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("Duplicate JSON field.")
        result[k] = v
    return result


def _invalid(_):
    raise ValueError("JSON contains a non-finite number.")


def load_json(path):
    """Read a size-limited shape stack. Include a visible background in the body."""
    with Path(path).open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Layer JSON exceeds 8 MiB.")
    try:
        doc = json.loads(data.decode("utf-8-sig"), parse_constant=_invalid,
                         object_pairs_hook=_unique)
    except RecursionError as e:
        raise ValueError("JSON nesting is too deep.") from e
    shapes = doc.get("shapes") if isinstance(doc, dict) else None
    if not isinstance(shapes, list) or not shapes:
        raise ValueError("Expected a shapes array with a canvas rectangle.")
    if len(shapes) > MAX_LAYERS + 1:
        raise ValueError(f"Limit is {MAX_LAYERS:,} layers.")
    header = shapes[0]
    dims = header.get("data") if isinstance(header, dict) else None
    if not isinstance(dims, list) or len(dims) != 4:
        raise ValueError("Missing canvas rectangle [0, 0, width, height].")
    w, h = _dimensions(*dims[2:])
    _validate(header, w, h, header=True)
    body = shapes[1:] if header["color"][3] == 0 else shapes
    if len(body) > MAX_LAYERS:
        raise ValueError(f"Limit is {MAX_LAYERS:,} visible or stored layers.")
    for i, shape in enumerate(body, 1):
        try:
            _validate(shape, w, h)
        except ValueError as exc:
            raise ValueError(f"Layer {i}. {exc}") from exc
    return w, h, body


def _ellipse(data):
    cx, cy, rx, ry, angle = data
    theta = math.radians(angle % 360)
    c, s = math.cos(theta), math.sin(theta)
    hx, hy = math.hypot(rx * c, ry * s), math.hypot(rx * s, ry * c)
    return cx, cy, rx, ry, c, s, hx, hy


def bounds(w, h, body):
    """Count visible ellipses reaching outside the integer center grid, before clipping."""
    w, h = _dimensions(w, h)
    count, maximum = 0, 0.0
    for shape in body:
        _validate(shape, w, h)
        if shape["type"] == 1 or not shape["color"][3]:
            continue
        x, y, _, _, _, _, hx, hy = _ellipse(shape["data"])
        delta = max(hx - x, x + hx - (w - 1), hy - y, y + hy - (h - 1))
        if delta > _EPS:
            count += 1
            maximum = max(maximum, delta)
    return count, math.ceil(maximum - _EPS)


def _blend(tile, mask, src):
    if src[3] == 1:
        tile[mask] = src
    else:
        tile[mask] = tile[mask] * (1.0 - src[3]) + src


def _draw(canvas, shape, offset, pad):
    r, g, b, alpha = shape["color"]
    if not alpha:
        return
    a = alpha / 255
    src = np.array([a * (r / 255), a * (g / 255), a * (b / 255), a], dtype=np.float32)
    height, width = canvas.shape[:2]
    if shape["type"] == 1:
        tile = canvas[pad:height-pad, pad:width-pad]
        tile *= 1 - a
        tile += src
        return
    cx, cy, rx, ry, c, s, hx, hy = _ellipse(shape["data"])
    cx += pad - offset
    cy += pad - offset
    x0, x1 = max(0, math.ceil(cx-hx-_EPS)), min(width, math.floor(cx+hx+_EPS)+1)
    y0, y1 = max(0, math.ceil(cy-hy-_EPS)), min(height, math.floor(cy+hy+_EPS)+1)
    if x0 >= x1 or y0 >= y1:
        return
    # Solve the rotated ellipse equation in scanlines. Form the half width
    # from its projected height to avoid cancellation on very thin ellipses.
    ys = np.arange(y0, y1, dtype=np.float64) - cy
    mid = cx + ys * (((rx * rx - ry * ry) * c * s) / (hy * hy))
    half = (rx * ry / hy) * np.sqrt(np.maximum(0, 1 - (ys / hy) ** 2))
    left, right = mid - half - _EPS, mid + half + _EPS
    xs = np.arange(x0, x1, dtype=np.float64)
    # Chunk large masks so a single canvas-sized layer cannot exhaust memory.
    rows = max(1, 131072 // len(xs))
    for start in range(0, len(ys), rows):
        end = min(start + rows, len(ys))
        mask = ((xs >= left[start:end, None]) & (xs <= right[start:end, None]))
        _blend(canvas[y0+start:y0+end, x0:x1], mask, src)


def draw(canvas, shape, offset=0.0, pad=0):
    """Composite a single shape into premultiplied float32 RGBA, in place."""
    if offset not in (0, 0.5) or type(pad) is not int or pad < 0:
        raise ValueError("Use offset 0 or 0.5 and nonnegative integer padding.")
    if canvas.ndim != 3 or canvas.shape[2] != 4 or canvas.dtype != np.float32:
        raise ValueError("Expected a float32 premultiplied RGBA canvas.")
    w, h = canvas.shape[1] - 2 * pad, canvas.shape[0] - 2 * pad
    _dimensions(w, h, pad)
    _validate(shape, w, h)
    _draw(canvas, shape, offset, pad)


def rgba(canvas):
    """Convert premultiplied accumulation to a straight-alpha PIL image."""
    h, w = canvas.shape[:2]
    out = np.empty((h, w, 4), dtype=np.uint8)
    for y in range(0, h, 128):
        block = canvas[y:y+128].copy()
        a = block[:, :, 3:]
        np.divide(block[:, :, :3], a, out=block[:, :, :3], where=a > 0)
        block *= 255
        np.clip(block, 0, 255, out=block)
        np.rint(block, out=block)
        out[y:y+128] = block
    return Image.fromarray(out)


def raster(w, h, body, pad=0, offset=0.0):
    """Render a stack into a transparent PIL image. Padding is outside the canvas."""
    if offset not in (0, 0.5):
        raise ValueError("Use offset 0 or 0.5.")
    width, height = _dimensions(w, h, pad)
    if len(body) > MAX_LAYERS:
        raise ValueError(f"Limit is {MAX_LAYERS:,} layers.")
    for shape in body:
        _validate(shape, w, h)
    canvas = np.zeros((height, width, 4), dtype=np.float32)
    for shape in body:
        _draw(canvas, shape, offset, pad)
    return rgba(canvas)


def replay(source, destination, offset=0.0):
    """Redraw a saved stack into a new PNG without opening the original artwork."""
    destination = Path(destination)
    if destination.suffix.lower() != ".png":
        raise ValueError("Choose a .png output file.")
    if os.path.lexists(destination):
        raise FileExistsError("Choose a new PNG name. The output already exists.")
    w, h, body = load_json(source)
    preview = raster(w, h, body, offset=offset)
    created = None
    try:
        with destination.open("xb") as output:
            created = os.fstat(output.fileno())
            preview.save(output, format="PNG")
    except BaseException:
        try:
            if created and os.path.samestat(created, destination.lstat()):
                destination.unlink()
        except FileNotFoundError:
            pass
        raise
    return w, h, len(body)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Redraw saved vinyl layers as an RGBA PNG.")
    parser.add_argument("source", type=Path, metavar="LAYERS.json")
    parser.add_argument("destination", type=Path, metavar="OUTPUT.png",
                        help="New PNG name in an existing folder")
    parser.add_argument("--offset", type=float, choices=(0.0, 0.5), default=0.0,
                        help="Sample at integer coordinates (default) or half a pixel farther on both axes")
    args = parser.parse_args(argv)
    try:
        w, h, count = replay(args.source, args.destination, args.offset)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    except MemoryError:
        parser.error("Insufficient memory. Try a smaller canvas.")
    print(f"Saved {w} x {h} PNG from {count} layers.")


if __name__ == "__main__":
    main()
