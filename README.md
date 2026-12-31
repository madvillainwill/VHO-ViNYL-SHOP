# VHO Vinyl Shop

![ViBECHECK Customs retro automotive garage, featuring the Skyline, Altezza and GReddy 240SX](docs/examples/vibecheck-customs.png)

Turn a transparent PNG into one editable vinyl group for Forza Horizon 6. Preview the layers and save your design with the game closed.

**[Download for Windows · Build 25](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip)** · [Illustrated guide](desktop.md) · [Try the interactive sample](https://madvillainwill.github.io/VHO-Vinyl-Shop/) · [What changed](CHANGELOG.md)

1. Right-click the ZIP and choose **Extract All**.
2. Open **VHOVS.exe**. Check that the publisher is **vibecheck, LLC**. The app sets itself up on the first launch.
3. Choose **Sample** or **Open artwork**, then **Generate vinyl**. Try **Quick** with **100 layers** for a fast preview.

**Save JSON** keeps the layers. **Save PNG** saves a preview. CPU mode works out of the box. No extra installs.

![VHO Vinyl Shop rendering a 2,500-layer design in real time](docs/examples/jojo-live.gif)

[Give faces or lettering more detail](desktop.md#layer-heat-map) · [Compare render times](desktop.md#performance) · [Resume a project](desktop.md#save-and-recover)

**Before importing into FH6**, save a spare copy of your template. Import changes the open group and has no automatic undo. [Follow the import and recovery steps](desktop.md#optional-fh6-import). Saving and reopening a live import still needs testing.

## Help test VHO Vinyl Shop

[Report a VHOVS bug](https://github.com/madvillainwill/VHO-Vinyl-Shop/issues/new?template=bug-report.yml) or [join the Discord](https://discord.gg/JWDcbVCrRS). Include your build, layer count and CPU or GPU mode. Keep account details and saves private. **Pre-launch testers get a credit in the VHOVS launcher.** Tell us which name to use or ask to stay anonymous.

## Credits

I built VHO Vinyl Shop to make vinyl creation easier at every skill level. [AE (A-Dawg)](https://github.com/forza-painter/forza-painter) showed me what was possible with the original Forza Painter and laid the groundwork for this project.

- **bvzrays and contributors** maintain [Forza Painter FH6](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). VHOVS uses its standard import workflow and unmodified v1.9.7 backend.
- **Sam Twidale** created geometrize-lib and **Michael Fogleman** created [Primitive](https://github.com/fogleman/primitive). Both influenced the original Forza Painter.
- **神龟** created the GPU/OpenCL generator in the upstream project. **heyitshestia / Kloudy** created its custom importer. VHOVS uses the standard import path.
- **DeepGHS** provides the [anime face](https://huggingface.co/deepghs/anime_face_detection) and [hand](https://huggingface.co/deepghs/anime_hand_detection) models. They run locally with ONNX Runtime.

The Windows ZIP includes the software and model notices in `THIRD-PARTY-NOTICES.txt`.

[Developer guide](DEVELOPMENT.md) · [Benchmarks](benchmarks/README.md)
