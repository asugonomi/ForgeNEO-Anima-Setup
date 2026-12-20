# ForgeNEO Anima Setup

[Install-ForgeNEO.bat](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.3/Install-ForgeNEO.bat) · [日本語](README.md) · [English](README.en.md)

## v1.4.3 · anima-20261221.1 · 2026-12-21

- LoRAをAnima／Illustrious別の「ウマ娘」「キャラクター」「コンセプト」に直接保存します。モデルごとのフォルダは作りません。
- 旧版と同じ保存先・分類で再実行すると、選択したLoRAのうちSHA-256が一致するものを付属ファイルと一緒に移動します。必要に応じて「旧バージョンも含める」を選んでください。以前のパスを直接参照する設定は移動後に見直してください。
- Civitai Helper用の情報、WebUIの説明・トリガーワード、取得可能なPGプレビュー1枚を補います。既存の画像やメモを保持し、HTTP 429時は待機して再試行します。
- Forgeとダウンローダーを閉じて `ForgeNEO-Update.exe` の1または2で更新できます。[単体版](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.3/ForgeNEO-LoRA.exe)も同じ内容です。更新だけではファイルを移動しません。

### English

- LoRAs now go directly into the Uma Musume, character and concept folders under Anima or Illustrious.
- Repeat the same destination and selection to move matching SHA-256 verified downloads and their sidecar files. Include earlier versions if needed. Update references to moved files.
- The tool adds Civitai Helper metadata, WebUI descriptions and triggers, and one PG preview when available. It preserves existing notes, images and HTTP 429 retries.
- Close Forge and the downloader. Choose option 1 or 2 in `ForgeNEO-Update.exe` or use the identical [standalone EXE](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.3/ForgeNEO-LoRA.exe). Updating alone does not move files.
