# Vinyl Shop for Windows

[Download the signed Windows preview](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip) and extract the entire archive. The first launch prepares a local runtime. You can generate and export artwork with the game closed.

Use **Prepare** to crop or clean the source. Save a new PNG and choose **Use for render**. Save & Exit keeps a paused copy. After a transfer, verify the in-game group before confirming an uncertain result.

## Verify the download

**Before your first launch**, check the ZIP and publisher. If either differs, download a fresh copy from Releases.

Open PowerShell in the folder containing the ZIP. For **1.0 Build 25**, the following check should return `True`.

```powershell
$zip = '.\VHOVS-1.0-Build-25.zip'
(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -eq '71ee005105f298f9e4aa4a9c92543951ff9c9886db76c28d1ba274f4712f2c66'
```

Open PowerShell in the extracted folder that contains **VHOVS.exe**. Check the publisher before you start the app.

```powershell
$signature = Get-AuthenticodeSignature -LiteralPath '.\VHOVS.exe'
$signature.Status
$signature.SignerCertificate.Subject
```

Look for **Valid** and **vibecheck, LLC**. If the hash or signature differs, leave the file closed and check which release you downloaded.

## Make a design

**Try Quick at 100 layers first.** Use Balanced for a finished design. The in-app Quick start opens the offline guide included with your exact build. GitHub guide opens the latest instructions here.

1. Choose **Sample** or **Open artwork**. Start with opaque artwork on a transparent background.
2. Choose **Quick**, set a budget of 100 layers and select **Generate vinyl**.
3. Inspect the **Vinyl** and **Edges** views, including thin details and clear holes. Try **Balanced** at a higher budget if needed.
4. Save both the JSON and the preview PNG. **Pause and save** records progress. **Resume** continues a saved project. The timer includes automatic saving and measures the current segment after a resume.

CPU generation is available out of the box. The optional CUDA path targets an RTX 4070 Ti with a compatible local CUDA-enabled PyTorch installation for Python 3.14. If you use a nonstandard installation, `VHO_TORCH_PATH` can point to the trusted site-packages folder. This download includes no GPU drivers or PyTorch package.

## Layer heat map

**Use this for faces, hands, lettering or any detail you want to protect.** If the artwork is simple, skip it and generate normally.

1. Open a transparent PNG, set the total number of layers and choose **Layer heat map**. Suggestions for anime faces and hands run locally. Check them, especially on photos or logos.
2. Select any row to rename it or type a new count. Use **Redraw selected** to correct its outline. **Remove** returns those layers to the remaining artwork.
3. Drag a **Box** for a simple area or trace an outline with **Lasso**. A new area gets up to 10% of the total from the remaining budget. Change it as needed.
4. Check **Rest of artwork**. Lower a count if the total is too high. Choose **Apply areas**, then **Generate vinyl**. Use **Show project files** to compare planned and actual counts in `areas.json`.

![Example of the layer density heat map with the full budget breakdown](docs/examples/jojo-heatmap.png)

The first suggestions divide 40% between detected faces and 30% between detected hands, weighted by their size. Unused shares return to the rest. In the example, the three hands got 358, 288 and 104 layers. The upper body got another 250 by hand. Both faces got 500 each. That leaves exactly 500 for everything else.

**How to read it** — A hot area has more layers per visible pixel. Both faces have the same count, but the smaller one is hotter. The overlay stays out of the export. Each shape counts where its center lands and can extend across area boundaries. A later area wins an overlap. Transparent pixels are excluded. An area can finish short if the renderer cannot find a useful stroke.

## Performance

**Leave the selected processor alone for your first run.** For more definition on a supported CUDA system, try Balanced with areas and 12 passes. Increase to 60 only if actual-size details need it. CPU mode has no CUDA refinement passes.

![Real-time view of a CUDA render with the elapsed timer and layer counter](docs/examples/jojo-live.gif)

| Measured run | Time | Visible pixels covered | Pixels beyond silhouette |
| --- | ---: | ---: | ---: |
| Recorded CUDA run | 20.76 s | 99.83% | 0 |
| Signed CUDA build with pause and resume | 19.52 s | 99.83% | 0 |
| Signed CPU build with pause and resume | 45.99 s | 99.79% | 0 |

One 1,716 × 800 transparent illustration, 2,500 opaque ellipses, Balanced, Windows 11, Ryzen 7 5800X, RTX 4070 Ti 12 GB and 32 GB RAM. The recorded render starts with the area plan already set. The GIF samples the live preview at its measured intervals and holds the last frame for 2.4 seconds. Both signed checks pause after layer 501 and reload the checkpoint. The signed CUDA build reproduced the recording’s JSON byte for byte. The times exclude preparation of the artwork, detection, manual adjustments and FH6 import.

Coverage counts painted source pixels, not color accuracy. Small features can still soften. The app redraws the exported layers for comparison. Inspect both **Edges** and **Side by side**. A single desktop does not predict laptop performance.

## Optional FH6 import

**The importer changes the group open in the editor.** It cannot roll back a transfer. Keep your original saved separately. The offline tests verified checks and simulated responses. A real transfer followed by save and reload still needs a gameplay test.

1. Close other Painter importers. In Create Vinyl Group, load a disposable copy of a saved sphere template. Ungroup it fully and check the displayed count.
2. In Vinyl Shop, choose **Output → Import to FH6** or press **Ctrl+I**. Refresh the session if you opened the dialog before the editor.
3. Match the design preview and enter the template's actual slot count. Four slots are reserved for boundaries. A 2,500-layer design needs at least 2,504 slots. The maximum design size is 2,996 layers in a 3,000-slot template.
4. Wait for a confirmed result. Inspect the design, save under a new name and reopen it. Check dark and light paint, unused slots and the thumbnail.
5. If the transfer is interrupted or unconfirmed, discard the edit without saving. Reload the clean template before another attempt.

The Windows package includes the standard import workflow and unmodified backend from [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). See `THIRD-PARTY-NOTICES.txt` in the ZIP for credits and license texts.

## Help test ViBECHECK Painter before launch

Vinyl Shop’s ViBECHECK Painter is designed for low-end, midrange and high-end PCs. **If you help test before the full release, you’ll get a credit in the Painter launcher.** Tell us the name you’d like us to use, or let us know if you’d prefer to stay anonymous.

Every bug report helps, even if it only happened once. Tell us which version, layer budget and CPU or GPU mode you used. PC specs and screenshots are welcome.

**[Report a Painter bug](https://github.com/madvillainwill/VHO-Vinyl-Shop/issues/new?template=bug-report.yml)** · [Join the Discord](https://discord.gg/JWDcbVCrRS)

Leave account details, game saves and other players’ names out of public reports.
