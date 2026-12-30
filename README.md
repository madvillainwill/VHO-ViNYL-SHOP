# VHO Vinyl Shop

**Turn a transparent PNG into one editable vinyl group.** Choose where the detail goes, preview the actual layers and export a single JSON file. Created by **madvillainwill**.

**[Download the Windows preview](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip)** · [Illustrated guide](desktop.md) · [Interactive sample](https://madvillainwill.github.io/VHO-Vinyl-Shop/) · [Changelog](CHANGELOG.md)

**Build 25** adds artwork preparation, versioned effects and paused recovery. The library checks each preview against its layers and remembers confirmed imports after a restart.

**First try** — Extract the ZIP, open **VHOVS.exe** and choose **Sample → Quick → 100 layers → Generate vinyl**. Check the edges before increasing the budget. CPU mode works without a dedicated NVIDIA card.

## Help test ViBECHECK Painter before launch

Vinyl Shop’s ViBECHECK Painter is designed for low-end, midrange and high-end PCs. **If you help test before the full release, you’ll get a credit in the Painter launcher.** Tell us the name you’d like us to use, or let us know if you’d prefer to stay anonymous.

Every bug report helps, even if it only happened once. Tell us which version, layer budget and CPU or GPU mode you used. PC specs and screenshots are welcome.

**[Report a Painter bug](https://github.com/madvillainwill/VHO-Vinyl-Shop/issues/new?template=bug-report.yml)** · [Join the Discord](https://discord.gg/JWDcbVCrRS)

## One design, one layer budget

I used to split the artwork in Photoshop, render the pieces separately and line them back up in the game. I built Vinyl Shop to keep those decisions in one place.

![The heat map shows two suggested faces, three hands and a hand-drawn upper body region sharing 2,500 layers](docs/examples/jojo-heatmap.png)

**Start with the suggestions.** Here the app found both faces and three hands. I drew one more outline around the upper body. The faces got 1,000 layers, hands and upper body got 1,000, and 500 went to the rest. [See how to change the split](desktop.md#layer-heat-map).

## Watch the render in real time

![Actual Vinyl Shop progress from Generate through the finished 2,500-layer illustration at 20.76 seconds](docs/examples/jojo-live.gif)

**20.76 seconds for this 1,716 × 800 image.** The app recorded its preview at real speed on a GeForce RTX 4070 Ti with 12 GB VRAM, Ryzen 7 5800X and 32 GB RAM on Windows 11. The clock covers generation, 12 detail passes and saving. Selecting areas and importing into the game are separate. [See CPU results, timing and limitations](desktop.md#performance).

**For FH6 import**, first save a disposable copy of your template. The importer changes the open group and has no automatic rollback. [Follow the import steps](desktop.md#optional-fh6-import). A live save and reload still needs verification.

## Run the CPU painter

**For command-line users.** The source here includes the CPU generator and preview renderer. Use the Windows download for the heat map, optional CUDA and FH6 import. Use Python 3.10 or newer with NumPy and Pillow. From the repository folder on Windows, run the following in PowerShell.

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

The first image uses the CPU painter’s usual sample positions. The second moves the samples by half a pixel on both axes. Compare small lettering and gaps between strokes. If a detail disappears, give it a little more width in the artwork. The second image is a sensitivity check. The game's sampling still needs a live comparison.

## What the tests cover

**For contributors.** The tests use generated fixtures to check transparency, geometry, repeatability and export behavior. Run them with the same environment.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [2,500-layer desktop comparison](benchmarks/README.md) breaks down time, edge detail and missed pixels for two GPU presets on an RTX 4070 Ti. The timings apply to those desktop builds. The command-line tool runs on the CPU, stops at file export and has no game dependency. The Windows preview is distributed separately through Releases.

## Credits

I built VHO Vinyl Shop to make vinyl creation easier at every skill level. [AE (A-Dawg)](https://github.com/forza-painter/forza-painter) showed me what was possible with the original Forza Painter and laid the groundwork for this project.

- **bvzrays and contributors** maintain [Forza Painter FH6](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). Vinyl Shop uses its standard import workflow and unmodified v1.9.7 backend.
- **Sam Twidale** created geometrize-lib and **Michael Fogleman** created [Primitive](https://github.com/fogleman/primitive). Both are part of Painter’s history.
- **神龟** created the GPU/OpenCL generator in the upstream project. **heyitshestia / Kloudy** created its custom importer. Vinyl Shop uses the standard import path.
- **DeepGHS** provides the [anime face](https://huggingface.co/deepghs/anime_face_detection) and [hand](https://huggingface.co/deepghs/anime_hand_detection) models. They run locally with ONNX Runtime.

The Windows ZIP includes the software and model notices in `THIRD-PARTY-NOTICES.txt`.
