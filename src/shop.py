"""Fit a PNG with opaque ellipses and render the saved layer stack on the CPU."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, UnidentifiedImageError

import art
from cpu import Engine

MAX_PIXELS = 4_194_304
MAX_LAYERS = 2_996
QUALITIES = ("Quick", "Balanced")


def read_target(path):
    with Path(path).open("rb") as stream:
        with Image.open(stream, formats=("PNG",)) as image:
            w, h = image.size
            if max(w, h) > art.MAX_SIDE or w * h > MAX_PIXELS:
                raise ValueError(f"Use a PNG up to {art.MAX_SIDE} pixels per side and {MAX_PIXELS:,} pixels total.")
            if image.is_animated:
                raise ValueError("Choose a single-frame PNG.")
            image.verify()
        # Pillow verifies IDAT checksums but stops at the IEND chunk header.
        stream.seek(-12, os.SEEK_END)
        if stream.read(12) != b"\0\0\0\0IEND\xaeB\x60\x82":
            raise ValueError("Missing or damaged PNG end marker. Export the artwork again.")
        stream.seek(0)
        with Image.open(stream, formats=("PNG",)) as image:
            return np.asarray(image.convert("RGBA"))


def fit(target, layers, quality):
    engine = Engine(target, quality=quality)
    body = []
    for index in range(layers):
        shape = engine.propose(index)
        if shape is None:
            break
        engine.apply(shape)
        body.append(shape)
    if not body:
        raise ValueError("No ellipse fits. Use thicker artwork with alpha of at least 128.")
    return body


def render(path, target, expected):
    w, h, body = art.load_json(path)
    if (h, w) != target.shape[:2] or body != expected:
        raise ValueError("Saved layers differ from the fitted image.")
    if art.bounds(w, h, body) != (0, 0):
        raise ValueError("A saved ellipse crosses the canvas edge.")
    preview = art.raster(w, h, body)
    alpha = np.asarray(preview)[..., 3]
    if not alpha.any() or np.any((alpha != 0) & (alpha != 255)):
        raise ValueError("Expected a visible preview made of opaque strokes.")
    if np.any((alpha > 0) & (target[..., 3] < 128)):
        raise ValueError("A saved ellipse crosses the artwork silhouette.")
    return preview


def generate(source, destination, layers=100, quality="Balanced"):
    if type(layers) is not int or not 1 <= layers <= MAX_LAYERS:
        raise ValueError(f"Choose a layer budget from 1 to {MAX_LAYERS}.")
    if quality not in QUALITIES:
        raise ValueError("Choose Quick or Balanced quality.")
    destination = Path(destination)
    stack, png = destination / "layers.json", destination / "preview.png"
    for path in (stack, png):
        if os.path.lexists(path):
            raise FileExistsError(f"Refusing to overwrite {path}. Choose a fresh output folder.")

    target = read_target(source)
    body = fit(target, layers, quality)
    h, w = target.shape[:2]
    header = {"type": 1, "data": [0, 0, w, h], "color": [0, 0, 0, 0], "score": 1}
    destination.mkdir(parents=True, exist_ok=True)
    created = {}
    try:
        # Exclusive creation also protects files that appear during fitting.
        with stack.open("x", encoding="utf-8") as output:
            created[stack] = os.fstat(output.fileno())
            json.dump({"shapes": [header, *body]}, output, allow_nan=False, separators=(",", ":"))
        preview = render(stack, target, body)
        with png.open("xb") as output:
            created[png] = os.fstat(output.fileno())
            preview.save(output, format="PNG")
    except BaseException:
        for path, original in created.items():
            try:
                if os.path.samestat(original, path.lstat()):
                    path.unlink()
            except FileNotFoundError:
                pass
        raise
    return len(body)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, metavar="INPUT.png")
    parser.add_argument("destination", type=Path, metavar="OUTPUT_DIR",
                        help="Folder without an existing layers.json or preview.png")
    parser.add_argument("--layers", type=int, default=100,
                        help=f"Maximum drawable ellipses, 1 to {MAX_LAYERS} (default 100)")
    parser.add_argument("--quality", choices=QUALITIES, default="Balanced",
                        help="Search effort per layer (default Balanced)")
    args = parser.parse_args(argv)
    start = perf_counter()
    try:
        count = generate(args.source, args.destination, args.layers, args.quality)
    except UnidentifiedImageError:
        parser.error("Choose a readable PNG image.")
    except (ValueError, OSError, Image.DecompressionBombError, SyntaxError) as error:
        parser.error(str(error))
    except MemoryError:
        parser.error("Insufficient memory. Try a smaller image.")
    print(f"Saved layers.json and preview.png with {count}/{args.layers} layers "
          f"in {perf_counter() - start:.2f}s on CPU.")


if __name__ == "__main__":
    main()
