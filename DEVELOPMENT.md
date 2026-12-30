# VHOVS command-line tools

For the Windows app, [download VHO Vinyl Shop](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip) and open **VHOVS.exe** after extraction. The steps below are only for developers running the CPU tools from source.

The source here includes the CPU generator and preview renderer. Use the Windows download for the heat map, optional CUDA and FH6 import. Use Python 3.10 or newer with NumPy and Pillow. From the repository folder on Windows, run the following in PowerShell.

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

**Use this for small lettering and narrow gaps.** The preview redraws the exported layers on a clear canvas.

To see exactly what the layer file contributes, redraw it without the original PNG. Use a new output name each time.

```powershell
.\.venv\Scripts\python.exe src/art.py out/layers.json replay.png
.\.venv\Scripts\python.exe src/art.py out/layers.json replay-half.png --offset 0.5
```

The first image uses the CPU renderer’s usual sample positions. The second moves the samples by half a pixel on both axes. Compare small lettering and gaps between strokes. If a detail disappears, give it a little more width in the artwork. The second image is a sensitivity check. The game's sampling still needs a live comparison.

## What the tests cover

**For contributors.** The tests use generated fixtures to check transparency, geometry, repeatability and export behavior. Run them with the same environment.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [2,500-layer desktop comparison](benchmarks/README.md) breaks down time, edge detail and missed pixels for two GPU presets on an RTX 4070 Ti. The timings apply to those desktop builds. The command-line tool runs on the CPU, stops at file export and has no game dependency. The Windows preview is distributed separately through Releases.
