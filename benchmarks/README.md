# VHO - ViNYL SHOP and Forza Painter at 2,500 layers

I ran the same picture through both on an RTX 4070 Ti. ViNYL SHOP took **1 minute 34 seconds** and Forza Painter took **10 minutes 47 seconds**. That was an early build, 0.1.0. For current times, see the [front page](../README.md#how-long-it-takes).

Both used the same 1,716 × 800 transparent illustration, seed 1 and 2,500 rotated ellipses. I timed from launch to the saved file, so editing and importing aren’t counted. It’s one run each, one after the other.

| Desktop generator | Preset and backend | Time | Semitransparent layers |
| --- | --- | ---: | ---: |
| [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7) | Slow, conserve shapes, OpenCL | 647.403 s | 2,494 |
| VHO - ViNYL SHOP 0.1.0-local.2 | Balanced, edge priority, CUDA | 94.171 s | 0 |

That’s **85.45% less time**, but it isn’t a straight race. Forza Painter starts with 220,000 samples. VHOVS starts with 1,536, keeps the best 20 and refines those, and its layers are all solid. So the GPU code alone doesn’t explain the gap. The CPU tool in this repo wasn’t part of the comparison.

## Where the extra time helped

I redrew both results with a separate renderer and they matched the original previews pixel for pixel. RGB error is root-mean-square on a 0–255 scale, and lower is better. For structural similarity, 1 is a perfect match.

| At each renderer's native sample positions | Forza Painter | VHOVS |
| --- | ---: | ---: |
| Visible artwork, RGB error on gray | **15.665** | 15.972 |
| Two faces, RGB error | 19.210 | **18.766** |
| Strongest edges, RGB error | 30.703 | **29.601** |
| Luma structural similarity | 0.7475 | **0.7573** |
| Layers extending outside the source frame | 120 | **0** |
| Clear background pixels painted above 10% opacity | 1,277 | **0** |
| Visible source pixels left entirely unpainted | **474** | 1,691 |

VHOVS kept the outline clean and did better on faces and strong edges. Forza Painter left fewer small gaps inside the art. On a white background, VHOVS had 7.26% more visible-art RGB error. At quarter size, its full-frame error was 0.46% higher. If your car is a light color, check the gaps before you commit.

## Sampling changes the result

Forza Painter samples at half pixels and this VHOVS version samples at integers. So I redrew both on each grid. These numbers are visible-art RGB error on gray, same scale as above.

| Sample positions | Forza Painter | VHOVS |
| --- | ---: | ---: |
| Integer | 16.653 | **15.972** |
| Half pixel | **15.665** | 17.531 |
| Integer with 4 × 4 smoothing | 15.859 | **14.814** |
| Half pixel with 4 × 4 smoothing | **14.918** | 16.298 |

Half a pixel was enough to flip the winner, even with smoothing. Before smoothing, VHOVS had 4.09% less error on whole pixels and 11.91% more on half pixels. I haven’t compared the two inside the game, so don’t read this as proof of which looks better on a car.

## Where to spend the next layer

Eleven of the 2,500 VHOVS layers were completely hidden at full size. Deleting them sounds free, but it changed four pixels on the half-pixel grid and 26 with smoothing. Only three were hidden on every grid, so cutting layers based on one preview can hurt the design at another size.

The better idea is to spend less time where flat colors already match and more around eyes, edges and lettering.

[Raw numbers](results.json) · [Run it from source](../DEVELOPMENT.md)
