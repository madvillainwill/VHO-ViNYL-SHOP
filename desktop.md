# First Windows test

[Download the signed Windows preview](https://github.com/madvillainwill/VHO-Vinyl-Shop/releases/download/v0.3.0-experimental.1/VHO-Vinyl-Shop-0.3.0-experimental.1-win-x64.zip) and extract the entire archive. The first launch prepares a local runtime. You can generate and export artwork with the game closed.

## Verify the download

Open PowerShell in the folder containing the ZIP. For **0.3.0 Experimental 1**, the following check should return `True`.

```powershell
$zip = '.\VHO-Vinyl-Shop-0.3.0-experimental.1-win-x64.zip'
(Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -eq 'ae5d93dfc562410e308a1f5f9043d4f543d8bac405bab171905daba45a815515'
```

Open PowerShell in the extracted folder that contains **ViBECHECK Painter.exe**. Check the publisher before you start the app.

```powershell
$signature = Get-AuthenticodeSignature -LiteralPath '.\ViBECHECK Painter.exe'
$signature.Status
$signature.SignerCertificate.Subject
```

Look for **Valid** and **vibecheck, LLC**. If the hash or signature differs, leave the file closed and check which release you downloaded.

## Make a design

1. Choose **Sample** or **Open artwork**. Start with opaque artwork on a transparent background.
2. Choose **Quick**, set a budget of 100 layers and select **Generate vinyl**.
3. Inspect the **Vinyl** and **Edges** views, including thin details and clear holes. Try **Balanced** at a higher budget if needed.
4. Save both the JSON and the preview PNG. **Pause and save** records progress. **Resume** continues a saved project. The timer includes automatic saving and measures the current segment after a resume.

CPU generation is available out of the box. The optional CUDA path targets an RTX 4070 Ti with a compatible local CUDA-enabled PyTorch installation for Python 3.14. If you use a nonstandard installation, `VHO_TORCH_PATH` can point to the trusted site-packages folder. This download includes no GPU drivers or PyTorch package.

## Optional FH6 import

**The importer changes the group open in the editor.** It cannot roll back a transfer. Keep your original saved separately. The offline tests verified checks and simulated responses. A real transfer followed by save and reload still needs a gameplay test.

1. Close other Painter importers. In Create Vinyl Group, load a disposable copy of a saved sphere template. Ungroup it fully and check the displayed count.
2. In Vinyl Shop, choose **Output → Import to FH6** or press **Ctrl+I**. Refresh the session if you opened the dialog before the editor.
3. Match the design preview and enter the template's actual slot count. Four slots are reserved for boundaries. A 2,500-layer design needs at least 2,504 slots. The maximum design size is 2,996 layers in a 3,000-slot template.
4. Wait for a confirmed result. Inspect the design, save under a new name and reopen it. Check dark and light paint, unused slots and the thumbnail.
5. If the transfer is interrupted or unconfirmed, discard the edit without saving. Reload the clean template before another attempt.

The Windows package includes the standard import workflow and unmodified backend from [Forza Painter FH6 v1.9.7](https://github.com/bvzrays/forza-painter-fh6/releases/tag/v1.9.7). See `THIRD-PARTY-NOTICES.txt` in the ZIP for credits and license texts.

[Report an issue](https://github.com/madvillainwill/VHO-Vinyl-Shop/issues/new) with the version, layer budget, processor, steps and observed result. Leave account details, game saves and other players' names out of reports.
