# Changelog

## 1.0 Build 25

- Prepare artwork with crop, resize, flips, grayscale, brush cleanup and background cutout. Save a new PNG before rendering.
- Resume a paused design and adjust Finish effects on a separate version. The library checks that each preview matches its layers.
- Recovery remembers confirmed imports. Check the actual in-game group before confirming any uncertain transfer.
- Diagnostics use shorter temporary paths to prevent a startup failure during checks.

Windows needs compatible HEIF and HEVC codecs for HEIC files. CPU diagnostics, recovery after interruption and simulated import tracking passed. Live import, in-game save and GPU behavior on this revision still need testing.

## 0.4.0-experimental.1

The previous preview introduced areas and the layer heat map. [Earlier notes](https://github.com/madvillainwill/VHO-Vinyl-Shop/blob/73cae47b53138632aee9afde5b8ef51315a7eb41/CHANGELOG.md)
