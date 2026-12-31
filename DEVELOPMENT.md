# Running it from source

Most people want the Windows app. [Download it here](https://github.com/madvillainwill/VHO-ViNYL-SHOP/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip) and open **VHOVS.exe**. This page is for anyone who wants to run or change the CPU version from the command line.

You get the CPU generator and the preview renderer. The heat map, GPU mode and FH6 import are only in the Windows app. You need Python 3.10 or newer. Open PowerShell in the repo folder and run this. It installs NumPy and Pillow for you.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/shop.py artwork.png out --layers 100 --quality Quick
```

Replace `artwork.png` with your own PNG. Open `out/preview.png` and check the edges on a light and a dark background. The layers are in `out/layers.json`, with the canvas record first. It won’t overwrite an old export, so use a new folder each time.

Balanced takes longer and finds better shapes.

```powershell
.\.venv\Scripts\python.exe src/shop.py artwork.png out/detail --layers 500 --quality Balanced
```

| | What to expect |
| --- | --- |
| Artwork | Bold shapes and clear gaps work well. For a transparent background, start with a PNG that already has one. |
| Transparency | Source alpha below 128 stays clear. The generator uses fully opaque strokes, so soft shadows and gradients can change. |
| Layer budget | Choose 1–2,996 ellipses. It can stop early if nothing else would improve the picture. |
| Image size | Up to 4,194,304 pixels in total and 8,192 pixels per side. |

## Check a saved design

This is worth doing if you have small lettering or narrow gaps. It redraws the saved layers without your original PNG, so you see exactly what is in the file. Use a new output name each time.

```powershell
.\.venv\Scripts\python.exe src/art.py out/layers.json replay.png
.\.venv\Scripts\python.exe src/art.py out/layers.json replay-half.png --offset 0.5
```

The second image is shifted half a pixel each way. Compare the lettering and gaps in both. If something disappears in one, make it a little wider in your artwork. This won’t match the game exactly, but it shows you which details are fragile.

## Run the tests

If you change something, run these first. They cover transparency, geometry, exports and getting the same result twice.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

I also compared an early build with Forza Painter at 2,500 layers. [See how that went](benchmarks/README.md).
