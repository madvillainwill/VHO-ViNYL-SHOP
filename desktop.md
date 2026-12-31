# VHO - ViNYL SHOP for Windows

1. [Download v1.0 build25](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip). Right-click the ZIP and choose **Extract All** into a new folder.
2. Open **VHOVS.exe** and check the publisher is **vibecheck, LLC**. The app sets itself up on first launch. CPU mode works without extra software.
3. Choose **Sample** or **Open artwork** and select a transparent PNG. Try **Quick** with **100 layers**, then **Generate vinyl**.

Check **Side by side** and **Edges**. Switch to **Balanced** for finer detail. Use **Save JSON** for the editable layers and **Save PNG** for a preview. You can do all of this with FH6 closed.

## Save and recover

Keep your original artwork and the entire project folder. **Save & Exit** keeps a recovery copy. **Resume** opens a paused project. **File → Previous recovery** opens older sessions. **Generate vinyl** starts a new project.

## Prepare artwork

Skip this step if your PNG is already transparent. Otherwise choose **Prepare**. **Remove edge background** clears a plain background, starting from the edges of the picture. Raise **Tolerance** if some is left, and use **Erase** or **Restore** for small fixes. You can also crop, resize, flip or make it black and white. Choose **Use for render** when you are done. After rendering, **Finish** can add an outline and a drop shadow. Both start black and use a few extra layers. Edits are saved as separate versions. For HEIC or HEIF files, Windows needs compatible HEIF and HEVC codecs.

## Layer heat map

Skip this for a simple logo. For faces, hands or lettering, give the most important areas more layers. Warmer colors show more layers per visible pixel. The overlay stays out of your export.

1. Open a transparent PNG, set the total number of layers and choose **Layer heat map**. Suggestions for anime faces and hands run locally. Check them, especially on photos or logos.
2. Select any row to rename it or type a new count. Use **Redraw selected** to correct its outline. **Remove** returns those layers to the remaining artwork.
3. Drag a **Box** for a simple area or trace an outline with **Lasso**. A new area gets up to 10% of the total from the remaining budget. Change it as needed.
4. Check **Rest of artwork**. Lower a count if the total is too high. Choose **Apply areas**, then **Generate vinyl**. Use **Show project files** to compare planned and actual counts in `areas.json`.

![Example of the layer density heat map with the full budget breakdown](docs/examples/jojo-heatmap.png)

If outlines overlap, the last area takes priority. Automatic detection may require Microsoft Visual C++ v14 x64. You can always draw boxes or outlines manually.

## Optional FH6 import

**The importer changes the group open in the editor.** It cannot roll back a transfer. Keep your original saved separately.

1. Close any other vinyl importers. In Create Vinyl Group, load a disposable copy of a saved sphere template. Ungroup it fully and check the displayed count.
2. In VHOVS, choose **Output → Import to FH6** or press **Ctrl+I**. Refresh the session if you opened the dialog before the editor.
3. Match the design preview and enter the template's actual slot count. Four slots are reserved for boundaries. A 2,500-layer design needs at least 2,504 slots. The maximum design size is 2,996 layers in a 3,000-slot template.
4. Wait for a confirmed result. Inspect the design, save under a new name and reopen it. Check dark and light paint, unused slots and the thumbnail.
5. If the transfer is interrupted or unconfirmed, discard the edit without saving. Reload the clean template before another attempt.

The Windows package includes the standard import workflow and unmodified backend from [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). See `THIRD-PARTY-NOTICES.txt` in the ZIP for credits and license texts.

## Performance

<details>
<summary>Optional CUDA setup and measured render times</summary>

The optional CUDA path targets an RTX 4070 Ti with a compatible local CUDA-enabled PyTorch installation for Python 3.14. If you use a nonstandard installation, `VHO_TORCH_PATH` can point to the trusted site-packages folder. This download includes no GPU drivers or PyTorch package.

**Leave the selected processor alone for your first run.** For more definition on a supported CUDA system, try Balanced with areas and 12 passes. Increase to 60 only if actual-size details need it. CPU mode has no CUDA refinement passes.

![Real-time view of a CUDA render with the elapsed timer and layer counter](docs/examples/jojo-live.gif)

| Measured run | Time | Visible pixels covered | Pixels beyond silhouette |
| --- | ---: | ---: | ---: |
| Recorded CUDA run | 20.76 s | 99.83% | 0 |
| Signed CUDA build with pause and resume | 19.52 s | 99.83% | 0 |
| Signed CPU build with pause and resume | 45.99 s | 99.79% | 0 |

One 1,716 × 800 transparent illustration, 2,500 opaque ellipses, Balanced, Windows 11, Ryzen 7 5800X, RTX 4070 Ti 12 GB and 32 GB RAM. The recorded render starts with the area plan already set. The GIF samples the live preview at its measured intervals and holds the last frame for 2.4 seconds. Both signed checks pause after layer 501 and reload the checkpoint. The signed CUDA build reproduced the recording’s JSON byte for byte. The times exclude preparation of the artwork, detection, manual adjustments and FH6 import.

Coverage counts painted source pixels, not color accuracy. Small features can still soften. The app redraws the exported layers for comparison. Inspect both **Edges** and **Side by side**. A single desktop does not predict laptop performance.

</details>

## Verify the download

Check **Properties → Digital Signatures** on **VHOVS.exe**. Look for **vibecheck, LLC** and a valid signature. If it differs, leave the file closed and get a fresh copy from [Releases](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/latest).

<details>
<summary>Optional PowerShell checks for build25</summary>

Open PowerShell in the folder containing the ZIP. For **v1.0 build25**, the following check should return `True`.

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

</details>

[Report a VHOVS bug](https://github.com/madvillainwill/VHO-Vinyl-Shop/issues/new?template=bug-report.yml) · [Join the Discord](https://discord.gg/JWDcbVCrRS)

Keep account details, game saves and other players’ names out of public reports.
