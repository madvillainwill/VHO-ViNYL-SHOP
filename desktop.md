# How to use VHO - ViNYL SHOP

This covers everything from your first render to getting the design into FH6. Just want to try it? The first three steps are enough.

1. [Download v1.0 build25](https://github.com/madvillainwill/VHO-ViNYL-SHOP/releases/download/v1.0.25/VHOVS-1.0-Build-25.zip). Right-click the ZIP and choose **Extract All** into a new folder.
2. Open **VHOVS.exe** and check the publisher is **vibecheck, LLC**. The app sets itself up on first launch. CPU mode works without extra software.
3. Choose **Sample** or **Open artwork** and select a transparent PNG. Try **Quick** with **100 layers**, then **Generate vinyl**.

Look it over in **Side by side** and **Edges**. If you want finer detail, switch to **Balanced** and run it again. **Save JSON** keeps the editable layers and **Save PNG** gives you a picture. FH6 can stay closed for all of this.

## Save and recover

Hang on to your original artwork and the whole project folder. **Save & Exit** keeps a recovery copy. **Resume** opens a paused project. **File → Previous recovery** opens older sessions. **Generate vinyl** starts a new project.

## Prepare artwork

Skip this step if your PNG is already transparent. Otherwise choose **Prepare**. **Remove edge background** clears a plain background, starting from the edges of the picture. Raise **Tolerance** if some is left, and use **Erase** or **Restore** for small fixes. You can also crop, resize, flip or make it black and white. Choose **Use for render** when you are done. After rendering, **Finish** can add an outline and a drop shadow. Both start black and use a few extra layers. Edits are saved as separate versions. For HEIC or HEIF files, Windows needs compatible HEIF and HEVC codecs.

## Layer heat map

Skip this for a simple logo. It’s for faces, hands and lettering, so those areas get more of your layers. Warmer colors mean more layers per visible pixel. The colors are only a guide and never end up in your export.

1. Open a transparent PNG, set the total number of layers and choose **Layer heat map**. It looks for anime faces and hands on your own PC. Give its picks a quick check, especially on photos or logos.
2. Select any row to rename it or type a new count. Use **Redraw selected** to fix its outline. **Remove** returns those layers to the remaining artwork.
3. Drag a **Box** for a simple area or trace an outline with **Lasso**. A new area gets up to 10% of the total from the remaining budget. Change it as needed.
4. Check **Rest of artwork**. Lower a count if the total is too high. Choose **Apply areas**, then **Generate vinyl**. Use **Show project files** to compare planned and actual counts in `areas.json`.

![Example of the layer density heat map with the full budget breakdown](docs/examples/jojo-heatmap.png)

If outlines overlap, the last area takes priority. Automatic detection may require Microsoft Visual C++ v14 x64. You can always draw boxes or outlines manually.

## Optional FH6 import

**Importing replaces the group you have open, and there is no undo.** Save your original separately first.

1. Close any other vinyl importers. In Create Vinyl Group, load a disposable copy of a saved sphere template. Ungroup it fully and check the displayed count.
2. In VHOVS, choose **Output → Import to FH6** or press **Ctrl+I**. Refresh the session if you opened the dialog before the editor.
3. Match the design preview and enter the template's actual slot count. Four slots are reserved for boundaries. A 2,500-layer design needs at least 2,504 slots. The maximum design size is 2,996 layers in a 3,000-slot template.
4. Wait for a confirmed result. Inspect the design, save under a new name and reopen it. Check dark and light paint, unused slots and the thumbnail.
5. If the transfer is interrupted or unconfirmed, discard the edit without saving. Reload the clean template before another attempt.

The Windows package includes the standard import workflow and unmodified backend from [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). See `THIRD-PARTY-NOTICES.txt` in the ZIP for credits and license texts.

## Performance

<details>
<summary>GPU setup and my render times</summary>

GPU mode uses CUDA and is built around the RTX 4070 Ti. You need Python 3.14 with a CUDA version of PyTorch, and neither that nor the GPU drivers come with the download. If PyTorch lives somewhere unusual, point `VHO_TORCH_PATH` at its site-packages folder. Only use a folder you trust.

**Leave the selected processor alone for your first run.** After that, if you have a supported GPU and want more definition, try Balanced with areas and 12 passes. Go up to 60 only if the details still look soft at actual size. CPU mode does not have these passes.

![Real-time view of a CUDA render with the elapsed timer and layer counter](docs/examples/jojo-live.gif)

| Measured run | Time | Visible pixels covered | Pixels beyond silhouette |
| --- | ---: | ---: | ---: |
| Recorded CUDA run | 20.76 s | 99.83% | 0 |
| Signed CUDA build with pause and resume | 19.52 s | 99.83% | 0 |
| Signed CPU build with pause and resume | 45.99 s | 99.79% | 0 |

I ran these on Windows 11 with a Ryzen 7 5800X, an RTX 4070 Ti 12 GB and 32 GB of RAM. Each one is the same 1,716 × 800 illustration on Balanced with 2,500 layers. The areas were already set before the recording. Both signed runs were paused after layer 501 and reloaded, and the signed GPU run saved exactly the same layers as the recording. The times cover the render only, so add your own time for prepping artwork, setting areas and importing.

Coverage only tells you how much of the picture got painted, not how close the colors are. Small features can still go soft, so check **Edges** and **Side by side**. This is one desktop, and a laptop will be different.

</details>

## Verify the download

Check **Properties → Digital Signatures** on **VHOVS.exe**. Look for **vibecheck, LLC** and a valid signature. If it says anything else, don’t open it. Get a fresh copy from [Releases](https://github.com/madvillainwill/VHO-ViNYL-SHOP/releases/latest).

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

[Report a VHOVS bug](https://github.com/madvillainwill/VHO-ViNYL-SHOP/issues/new?template=bug-report.yml) · [Join the Discord](https://discord.gg/JWDcbVCrRS)

Keep account details, game saves and other players’ names out of public reports.
