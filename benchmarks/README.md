# How much time did Vinyl Shop save?

In a single 2,500-layer comparison on an RTX 4070 Ti, Vinyl Shop finished in **1 minute 34 seconds**. Forza Painter took **10 minutes 47 seconds**. The difference was 9 minutes 13 seconds for that image.

Both runs used the same 1,716 × 800 transparent illustration, seed 1 and a budget of 2,500 rotated ellipses. The clock ran from process launch through file export. It excludes editing, importing, and time in the game. The runs were sequential, with one measurement per preset.

| Desktop generator | Preset and backend | Time | Semitransparent layers |
| --- | --- | ---: | ---: |
| [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7) | Slow, conserve shapes, OpenCL | 647.403 s | 2,494 |
| VHO Vinyl Shop 0.1.0-local.2 | Balanced, edge priority, CUDA | 94.171 s | 0 |

That works out to **85.45% less elapsed time**. The two presets do different amounts of work. Forza Painter starts with 220,000 samples. Vinyl Shop starts with 1,536 candidates, keeps 20 and refines them in rounds. The latter also uses opaque strokes. Those differences prevent attributing the speedup to CUDA alone. The CPU tool in this repository has its own search budget and was outside this comparison.

## Where the extra time helped

Each renderer started on a blank transparent canvas. A second renderer independently reproduced both native previews with zero differing pixels. RGB root-mean-square error measures color differences on a 0–255 scale. Lower values are better. Luma structural similarity measures local structure, with 1 indicating an exact match.

| At each renderer's native sample positions | Forza Painter | Vinyl Shop |
| --- | ---: | ---: |
| Visible artwork, RGB error on gray | **15.665** | 15.972 |
| Two faces, RGB error | 19.210 | **18.766** |
| Strongest edges, RGB error | 30.703 | **29.601** |
| Luma structural similarity | 0.7475 | **0.7573** |
| Layers extending outside the source frame | 120 | **0** |
| Clear background pixels painted above 10% opacity | 1,277 | **0** |
| Visible source pixels left entirely unpainted | **474** | 1,691 |

Vinyl Shop preserved the outer silhouette and scored better on faces and high-contrast edges. It left more small gaps inside the art. On white, its visible-art RGB error was 7.26% higher. At quarter size, full-frame RGB error was 0.46% higher. That makes light paint a useful next test.

## Sampling changes the result

Forza Painter samples at half pixels and this Vinyl Shop version samples at integers. To compare them at the same positions, we redrew both saved stacks on each grid. The numbers below are visible-art RGB error on gray, on the same 0–255 scale as above.

| Sample positions | Forza Painter | Vinyl Shop |
| --- | ---: | ---: |
| Integer | 16.653 | **15.972** |
| Half pixel | **15.665** | 17.531 |
| Integer with 4 × 4 smoothing | 15.859 | **14.814** |
| Half pixel with 4 × 4 smoothing | **14.918** | 16.298 |

Moving the grid by half a pixel flipped the result even with smoothing. Vinyl Shop had 4.09% lower error at integer positions and 11.91% higher error at half pixels before smoothing. To check which result better predicts the game, compare the same two designs at equal size on the same panel, especially around lettering and narrow gaps.

## Where to spend the next layer

Of 2,500 Vinyl Shop ellipses, eleven were completely hidden at native resolution. Removing those eleven in memory changed four pixels on the half-pixel grid and 26 under 4 × 4 smoothing. Only three were hidden on every tested grid. Pruning from one preview can damage a design at another scale.

A better experiment is to spend less search time where flat colors already match, then direct new candidates to visible errors around eyes, edges and lettering. Transparent holes need explicit protection. A small number of base fills may help simple regions. This remains a hypothesis.

[Machine-readable results](results.json) · [Run the CPU painter](../README.md)
