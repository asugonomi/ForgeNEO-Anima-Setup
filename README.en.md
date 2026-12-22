# ForgeNEO Anima Setup

[日本語の導入ガイド](README.md) · English

Generate illustrations from text on your Windows PC. This installer sets up Forge Neo, a browser-based image generator, and **Anima Base v1.0**, its default image model. Your PC generates and saves the images locally.

**[Download Install-ForgeNEO.bat](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/latest/download/Install-ForgeNEO.bat)**

This batch file is all you need to download yourself. Setup handles Python and Git. You can start with a clean PC and generate your first image without an API key. **Ignavia** and LoRAs are optional.

## 1. Install Forge Neo

Use a Windows x64 PC with an internet connection and, for the default setup, a supported GPU with its driver installed. Choose a local NTFS drive with **at least 35 GiB free** if possible. Setup stops if less than 24 GiB is available at the start. Allow extra space for your images and optional models.

1. Create an empty folder on the drive where you want to install Forge Neo, such as `D:\AI`. Save the batch file there.
2. Double-click `Install-ForgeNEO.bat`. A console window shows the destination and download progress. The installer fetches the ZIP archive and launchers automatically.
3. Keep the window open until you see **Setup complete**. In this example, the installation folder is `D:\AI\ForgeNEO-Anima`. All paths below are relative to that folder.

## 2. Generate your first image

1. Open the `ForgeNEO-Anima` folder and double-click **`ForgeNEO.exe`**. Wait for the browser to open. Keep the console window open while you use Forge.
2. At the top of the page, check that the preset is **Anima** and the checkpoint (image model) is **`anima-base-v1.0.safetensors`**.
3. In the **txt2img** tab, enter a description in the prompt box. Try `a small orange cat sitting on a windowsill, morning sunlight, anime illustration`.
4. Set width and height to `512` each and batch size to `1`. Click **Generate (生成)**. The image should appear in the browser. Forge also saves it under `forge\outputs\txt2img-images` by default.

Close the console window to stop Forge. For future sessions, just open `ForgeNEO.exe`.

## Wide screens and collapsible settings

With a browser viewport at least **1,500 px wide and 620 px high**, txt2img and img2img show prompts and settings on the left. The Generate controls and preview stay in view on the right as you scroll. Drag the divider to change the column widths or double-click to reset them. The image and generation details share the available height in an approximately 3 to 2 ratio. Scroll inside the details pane to read long prompts.

Narrowing the window restores the standard layout. To keep the standard layout at all sizes, disable `forge-uwqhd-layout` in Extensions and restart the UI.

Use the ADetailer and Hires.fix checkboxes to turn processing on or off. Click the triangle on the right to expand or collapse their settings. Closing the panel preserves the checkbox state.

## 3. Add optional models

### Ignavia

Ignavia is another checkpoint for the Anima preset. Both the initial installation and standard model sync skip it.

1. Close Forge and run **`ForgeNEO-Update.exe`**.
2. Enter `6` and press Enter. Type `y` and press Enter to confirm. A fresh download needs about 6 GiB of free space during installation. The installed model occupies about 2.9 GiB.
3. Once installation finishes, enter `0` to exit. Start Forge and select **`Ignavia_int8ConvRot.safetensors`** from the Anima checkpoint list. Select Anima Base to switch back.

The installer reuses matching weights from an earlier installation when available. Otherwise, it fetches them from [Hugging Face](https://huggingface.co/kurousagi132/FnMoChIrMrgBl5_int8ConvRot), where the file still uses its former name. It adds the Ignavia model metadata and checks the SHA-256 hash of the finished file.

### LoRAs

LoRAs are small add-on models for characters, styles and other concepts. Open **`ForgeNEO-LoRA.exe`**, enter your Civitai API key and click **投稿一覧を取得** (Load uploads). The app keeps the key in memory only for the current session.

The downloader lists LoRAs published by `asugonomi`. Choose **Anima** for Anima Base or Ignavia. Illustrious LoRAs require a separate compatible checkpoint. Each family has three categories: **ウマ娘** (Uma Musume), **キャラクター** (characters) and **コンセプト** (concepts).

Review the total size, then click **選んだ分類をダウンロード** (Download selected categories). The default is the latest version per model and family. Check **旧バージョンも含める** to include earlier versions. The app saves files under `forge\models\Lora` and skips verified files already in place. In the [standalone downloader](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/latest/download/ForgeNEO-LoRA.exe), click **参照** (Browse) to choose the destination.

Files go directly into one of three folders under each family, for example `Anima\ウマ娘\example.safetensors`. A name conflict adds model and version IDs to the filename.

**Organizing older downloads** — Close Forge, select the same destination and categories and run the download again. Check **旧バージョンも含める** to include older versions. The downloader moves selected LoRAs from their old per-version folders only when their SHA-256 matches the listing. Recognized sidecar files move with them. Only empty per-version folders are removed. Unlisted and mismatched files stay in place. Update any references that use the old paths.

After processing the weights, the downloader adds Civitai Helper metadata (`.civitai.info`), WebUI descriptions and trigger words (`.json`) and one PG still preview when available (`.preview.*`). Existing previews and notes are preserved. Repeat the same selection to retry missing files.

**HTTP 429**　Starting with v1.4.2, the downloader honors the server’s retry delay. Without a usable delay it waits 30, 60 and 120 seconds. Click **中止** to cancel while waiting. It stops if the server asks for more than an hour or if all three retries fail. Later, select the same categories and destination to skip files that already match their checksums.

## Updates and troubleshooting

| Situation | What to do |
| --- | --- |
| Setup stopped partway through | Check your free space and internet connection. Run the same batch file again in the same folder. Setup verifies and reuses completed downloads. |
| The browser did not open | Copy the address shown after `Running on local URL` into your browser. Check the console or the latest file in `logs` for errors. |
| GPU detection or the compute test failed | Setup stops without switching to CPU. Check the GPU driver. During initial setup, rerun the batch file. After installation, use option `4` in the updater to detect the GPU again. |
| You want to use the CPU | Open Command Prompt in the folder containing the batch file and run `Install-ForgeNEO.bat --cpu`. This choice persists across launches. CPU generation can be slow. |
| You want to update Forge or extensions | Close Forge and open `ForgeNEO-Update.exe`. Both `1` and `2` apply the complete stable distribution. Use `3` to sync standard models or `5` to undo the last software update. |
| You already have an older release | Close Forge and its tools. Place the latest batch file **next to** the existing `ForgeNEO-Anima` folder and run it. Your settings and selected checkpoint are preserved. To change drives, install again in the new location. |

## What setup includes

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/tree/7b82b7955968e60957781a61c138b012052d7f26) is included. Enable it in txt2img to set tags and LoRAs for each person.

Setup installs [Anima Base v1.0, the text encoder and VAE](https://huggingface.co/circlestone-labs/Anima), Japanese and English interface labels, prompt dictionaries and wildcards, generation presets, face and hand detection tools, and image upscalers. It includes 32 external extensions, some disabled by default. Supply your own prompt style CSV and any individual LoRAs referenced by wildcards. [View the file and extension list](inventory.json)

Each distribution pins Forge Neo, the bundled extensions and the local modifications together. Our changes to Forge Neo and its extensions improve readiness after launch and responsiveness in the Gradio-based UI, including prompt editing, All-in-One tag updates, Tag Autocomplete dictionary loading and the LoRA list.

## GPU selection and testing

The same BAT detects devices and tests computation on the selected GPU. Updates prefer a working saved backend. CPU mode requires explicit selection.

- **NVIDIA** on Windows x64. Use a driver compatible with CUDA 13.0. Anima Base generation was tested on an RTX 4070 Ti SUPER with driver 621.40. The CUDA 12.6 compatibility path remains untested on hardware.
- **AMD** on Windows 11 25H2 or later, x64. The revised ROCm detection and installation path targets the [listed Radeon candidates](BASELINE.md). Adrenalin 26.8.1 is the reference driver. **GPU computation, Forge startup and Anima generation remain unverified on AMD hardware.**
- Intel XPU and explicit CPU mode remain available. Generation on those paths has not been tested for this release.

## After an update

Close Forge and its tools before running the latest BAT next to the existing folder. Setup preserves models, LoRAs, outputs, history, favorites, settings, custom dictionaries and added extensions. After restarting, reload any existing browser tab with **Ctrl+R**. If the old UI persists, try **Ctrl+F5**.

Rerun the same BAT after an interruption. If a conflict prevents the update, check `logs` and save your edits separately before retrying. To undo a completed update, close Forge and select `5` in `ForgeNEO-Update.exe`. Keep the `backups` directory for this purpose. [Changes](CHANGELOG.md) · [Build and verification notes](BASELINE.md)

Check the terms of each project and model before use.
