# ForgeNEO Anima Setup

[Install-ForgeNEO.bat](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.0/Install-ForgeNEO.bat) · [日本語](README.md) · [English](README.en.md)

## v1.4.0 · anima-20261212.1 · 2026-12-12

- 実環境からForge Neo `22505e9e`、全拡張と独自差分、ビルド済みJS/CSS、辞書、Python 3.13.15と依存を固定しました。
- Forgeと同梱拡張の独自改変により、GradioベースUIの初期準備、プロンプト編集、All-in-One、Tag Autocomplete、LoRA一覧の応答を改善しました。Gradio 4.40.0を使用します。
- 同一BATからのNVIDIA / 対応AMD自動判定、導入、更新を整備。Windows x64のRTX 4070 Ti SUPER、621.40、CUDA 13.0でAnima Base生成を確認しました。AMDはWindows 11 25H2以降、[対象候補](BASELINE.md)とAdrenalin 26.8.1を基準にしたROCm 10.0.0経路です。AMD実機での演算・起動・生成は未検証です。
- Forgeとツールを終了し、既存の `ForgeNEO-Anima` の隣で新BATを実行します。モデル、画像、設定、独自データは保持します。起動後は既存タブをCtrl+Rで再読み込みしてください。
- 更新メニュー1・2は同じ安定版の本体・拡張・管理プログラムを適用します。競合時は `logs` を確認し、中断時はBATを再実行します。適用済みの更新は `ForgeNEO-Update.exe` の5で取り消せます。

### English

- Pinned the live Forge Neo build, extension revisions, local changes, browser assets, dictionaries and Python environment together. Custom Forge and extension changes improve startup readiness, prompt editing, All-in-One, Tag Autocomplete and LoRA interaction in the Gradio-based UI.
- One BAT detects NVIDIA and eligible AMD devices. Tested Anima Base on Windows x64 with an RTX 4070 Ti SUPER and driver 621.40. The revised ROCm path targets [selected Radeon GPUs](BASELINE.md) on Windows 11 25H2 or newer with Adrenalin 26.8.1 as reference. AMD hardware tests remain outstanding.
- Close Forge and its tools, run the new BAT beside the installation and reload old tabs with Ctrl+R. Models, images, settings and custom content are retained. Check `logs` for conflicts, rerun after interruption or use updater option 5 to undo the last update. Both update options 1 and 2 apply a complete stable release.
