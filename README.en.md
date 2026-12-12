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

## 3. Add optional models

### Ignavia

Ignavia is another checkpoint for the Anima preset. Both the initial installation and standard model sync skip it.

1. Close Forge and run **`ForgeNEO-Update.exe`**.
2. Enter `6` and press Enter. Type `y` and press Enter to confirm. A fresh download needs about 6 GiB of free space during installation. The installed model occupies about 2.9 GiB.
3. Once installation finishes, enter `0` to exit. Start Forge and select **`Ignavia_int8ConvRot.safetensors`** from the Anima checkpoint list. Select Anima Base to switch back.

The installer reuses matching weights from an earlier installation when available. Otherwise, it fetches them from [Hugging Face](https://huggingface.co/kurousagi132/FnMoChIrMrgBl5_int8ConvRot), where the file still uses its former name. It adds the Ignavia model metadata and checks the SHA-256 hash of the finished file.

### LoRAs

LoRAs are small add-on models for characters, styles and other concepts. Open **`ForgeNEO-LoRA.exe`**, enter your Civitai API key and click **投稿一覧を取得** (Load uploads). The app keeps the key in memory only for the current session.

The downloader lists LoRAs published by `asugonomi`. Choose **Anima** for Anima Base or Ignavia. Illustrious LoRAs require a separate compatible checkpoint. Each family has three categories: **ウマ娘** (Uma Musume), **その他キャラ** (other characters) and **コンセプト** (concepts).

Review the total size, then click **選んだ分類をダウンロード** (Download selected categories). The default is the latest version per model and family. Check **旧バージョンも含める** to include earlier versions. The app saves files under `forge\models\Lora` and skips verified files already in place. In the [standalone downloader](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/latest/download/ForgeNEO-LoRA.exe), click **参照** (Browse) to choose the destination.

## Updates and troubleshooting

| Situation | What to do |
| --- | --- |
| Setup stopped partway through | Check your free space and internet connection. Run the same batch file again in the same folder. Setup verifies and reuses completed downloads. |
| The browser did not open | Copy the address shown after `Running on local URL` into your browser. Check the console or the latest file in `logs` for errors. |
| GPU detection or the compute test failed | Setup stops without switching to CPU. Check the GPU driver. During initial setup, rerun the batch file. After installation, use option `4` in the updater to detect the GPU again. |
| You want to use the CPU | Open Command Prompt in the folder containing the batch file and run `Install-ForgeNEO.bat --cpu`. This choice persists across launches. CPU generation can be slow. |
| You want to update Forge or extensions | Close Forge and open `ForgeNEO-Update.exe`. Enter `1` for Forge, `2` for extensions, `3` to sync standard models or `5` to undo the last software update. |
| You already have an older release | Close Forge and its tools. Place the latest batch file **next to** the existing `ForgeNEO-Anima` folder and run it. Your settings and selected checkpoint are preserved. To change drives, install again in the new location. |

## What setup includes

Setup installs [Anima Base v1.0, the text encoder and VAE](https://huggingface.co/circlestone-labs/Anima), Japanese and English interface labels, prompt dictionaries and wildcards, generation presets, face and hand detection tools, and image upscalers. It includes 30 external extensions, some disabled by default. Supply your own prompt style CSV and any individual LoRAs referenced by wildcards. [View the file and extension list](inventory.json)

Anima Base image generation has been tested on an RTX 4070 Ti SUPER and in manually selected CPU mode. AMD ROCm and Intel XPU detection are available. Image generation on those GPUs is unverified. Refer to each project's and model's distribution page for its terms of use.
