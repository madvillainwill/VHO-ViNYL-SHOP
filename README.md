# VHO Vinyl Shop

Turn a transparent PNG into a stack of opaque, rotated ellipses. The painter exports editable JSON and redraws the preview from that file on a transparent canvas. If a stroke misses part of your artwork, the gap stays visible.

**[Download the Windows preview](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v0.3.0-experimental.1/VHO-Vinyl-Shop-0.3.0-experimental.1-win-x64.zip)** · [Interactive sample](https://madvillainwill.github.io/VHO-Vinyl-Shop/) · [Changelog](CHANGELOG.md)

Extract the ZIP and run **ViBECHECK Painter.exe**. Choose **Sample** for a first pass. The desktop app adds a visual preview, pause and resume, optional CUDA generation and **Import to FH6**. Import affects the open group and has no automatic rollback. Use a disposable template copy and read the [Windows test guide](desktop.md) before trying it. A live save and reload still needs verification.

## Run the CPU painter

This repository includes the CPU generator and preview renderer. Use Python 3.10 or newer with NumPy and Pillow. From the repository folder on Windows, run the following in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/shop.py artwork.png out --layers 100 --quality Quick
```

Replace `artwork.png` with your own PNG. Open `out/preview.png` and inspect the edges against both light and dark backgrounds. The corresponding `out/layers.json` contains the canvas record followed by the drawable layers. The tool keeps existing exports intact, so choose a fresh folder for each pass.

Use Balanced to spend more search time on a detailed pass.

```powershell
.\.venv\Scripts\python.exe src/shop.py artwork.png out/detail --layers 500 --quality Balanced
```

| Setting | What to expect |
| --- | --- |
| Artwork | Bold shapes and clear gaps work well. For a transparent background, start with a PNG that already has one. |
| Transparency | Source alpha below 128 stays clear. The generator uses fully opaque strokes, so soft shadows and gradients can change. |
| Layer budget | Choose 1–2,996 ellipses. Fitting can finish early when it finds no useful stroke. |
| Image size | Up to 4,194,304 pixels in total and 8,192 pixels per side. |

## Check a saved design

To see exactly what the layer file contributes, redraw it without the original PNG. Use a new output name each time.

```powershell
.\.venv\Scripts\python.exe src/art.py out/layers.json replay.png
.\.venv\Scripts\python.exe src/art.py out/layers.json replay-half.png --offset 0.5
```

The first image uses the CPU painter’s usual sample positions. The second moves the samples by half a pixel on both axes. Compare small lettering and gaps between strokes. If a detail disappears, give it a little more width in the artwork. The second image is a sensitivity check. The game's sampling still needs a live comparison.

## What the tests cover

The tests use generated fixtures to check transparency, geometry, repeatability and export behavior. Run them with the same environment.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [2,500-layer desktop comparison](benchmarks/README.md) breaks down time, edge detail and missed pixels for two GPU presets on an RTX 4070 Ti. The timings apply to those desktop builds. The command-line tool runs on the CPU, stops at file export and has no game dependency. The Windows preview is distributed separately through Releases.
