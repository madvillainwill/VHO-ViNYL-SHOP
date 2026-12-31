# VHO - ViNYL SHOP

![CJ and Big Smoke ride past ViBECHECK Customs, with the Skyline parked out front](docs/examples/pay-n-spray.gif)

Turn a picture into one editable vinyl group for Forza Horizon 6. A detailed 2,500-layer design takes **under a minute** on my desktop, even without the graphics card.

**[Download for Windows · v1.0 build25](https://github.com/madvillainwill/VHO-ViNYL-SHOP/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip)** · [Guide](desktop.md) · [Try the sample in your browser](https://madvillainwill.github.io/VHO-ViNYL-SHOP/)

## Why it's fast

- **It works where the picture is still wrong.** Each new shape starts in an area that doesn't match your artwork yet, so little time goes to parts that already look right.
- **It checks a shape without reading every pixel.** Running totals for each row let it score a shape and find its best color with a few quick lookups per row.
- **It narrows down fast.** It tries hundreds of shapes, keeps the best few and fine-tunes those.
- **Every layer is solid.** Only the rows a new shape touches need updating, and nothing spills past the edge of your artwork.

## How long it takes

Plan on about this long for a detailed illustration. I rounded up, so yours may finish sooner on similar hardware.

| Setting | Laptop CPU<br>Lenovo LOQ | Desktop CPU<br>Ryzen 7 5800X | Desktop GPU<br>RTX 4070 Ti |
| --- | ---: | ---: | ---: |
| Quick, 100 layers | 5 seconds | 5 seconds | 2 seconds |
| Balanced, 1,000 layers | 35 seconds | 20 seconds | 10 seconds |
| Balanced, 2,500 layers | 1 min 15 sec | 1 minute | 25 seconds |

| Laptop CPU | Desktop CPU | Desktop GPU |
| --- | --- | --- |
| ![2,500 layers on a Lenovo LOQ laptop, with a running clock](docs/examples/laptop-cpu-balanced-2500.gif) | ![2,500 layers on a Ryzen 7 5800X, with a running clock](docs/examples/desktop-cpu-balanced-2500.gif) | ![2,500 layers on an RTX 4070 Ti, with a running clock](docs/examples/desktop-cuda-balanced-2500.gif) |

The clock shows real time. Playback is sped up.

**CPU or GPU?** Each design uses one or the other. CPU mode works on any 64-bit Windows PC with nothing else to install. GPU mode currently supports the RTX 4070 Ti and needs a separate PyTorch install. There it tries more shapes per layer and still finishes sooner than the CPU. My laptop's RTX 4050 isn't supported yet, and in my trial runs it took about as long as the laptop's CPU, or longer. [GPU setup](desktop.md#performance)

## Put the detail where it counts

![Artwork, its layer heat map and the finished vinyl](docs/examples/heatmap.gif)

The layer heat map gives faces, hands and lettering more of your layers. It suggests areas for anime-style art, and you can draw your own. Warmer colors mean more layers per visible pixel. [How to use the heat map](desktop.md#layer-heat-map)

## Make your first vinyl

1. Right-click the ZIP and choose **Extract All**. Open **VHOVS.exe**. The publisher should be **vibecheck, LLC**.
2. Choose **Open artwork**, or **Sample** to try it out.
3. If the picture has a background, choose **Prepare**, then **Remove edge background**. This works best on a plain background. Choose **Use for render** when it looks right.
4. Pick **Quick** with **100 layers** for a preview or **Balanced** for the finished design. Choose **Generate vinyl**.
5. Choose **Finish** to add an outline or drop shadow. Both start black, and you can change the colors.
6. **Save JSON** keeps the layers. **Save PNG** saves a picture of the design.

## Bring it into the game

Importing replaces the vinyl group you have open, and it can't be undone. Save a copy of your template first, then follow the [import steps](desktop.md#optional-fh6-import).

## Help

[Guide](desktop.md) · [What changed](CHANGELOG.md) · [Discord](https://discord.gg/JWDcbVCrRS) · [Report a bug](https://github.com/madvillainwill/VHO-ViNYL-SHOP/issues/new?template=bug-report.yml)

## Credits

I built VHO Vinyl Shop to make vinyl creation easier at every skill level. [AE (A-Dawg)](https://github.com/forza-painter/forza-painter) showed me what was possible with the original Forza Painter and laid the groundwork for this project.

- **bvzrays and contributors** maintain [Forza Painter FH6](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). VHOVS uses its standard import workflow and unmodified v1.9.7 backend.
- **Sam Twidale** created geometrize-lib and **Michael Fogleman** created [Primitive](https://github.com/fogleman/primitive). Both influenced the original Forza Painter.
- **神龟** created the GPU/OpenCL generator in the upstream project. **heyitshestia / Kloudy** created its custom importer. VHOVS uses the standard import path.
- **DeepGHS** provides the [anime face](https://huggingface.co/deepghs/anime_face_detection) and [hand](https://huggingface.co/deepghs/anime_hand_detection) models. They run locally with ONNX Runtime.

The Windows ZIP includes the software and model notices in `THIRD-PARTY-NOTICES.txt`.

[Developer guide](DEVELOPMENT.md) · [Benchmarks](benchmarks/README.md)
