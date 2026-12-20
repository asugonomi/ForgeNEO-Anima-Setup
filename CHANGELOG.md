# 更新履歴 / Changelog

## v1.4.1 · anima-20261220.1 · 2026-12-20

- ADetailerとHires.fixはチェックで有効・無効、三角で開閉します。開閉だけで処理が有効になることはありません。
- 上部タブやGenerationとLoRAの切り替え、ADetailerの操作時に不要な画面更新を減らしました。Ar PlusPlusの固定解像度をブラウザーで反映し、Forge Coupleの重複プレビュー要求を減らしました。
- 表示領域が幅1,500px以上かつ高さ620px以上のとき、設定を左、生成ボタン・画像・生成情報を右に配置します。プレビューはスクロールに追従し、Stylesの候補は画像の手前に表示されます。標準配置に固定するには拡張機能一覧で `forge-uwqhd-layout` を無効にしてください。
- 更新はForgeを終了し、`ForgeNEO-Update.exe` の1または2を実行するか、既存の `ForgeNEO-Anima` の隣で新版BATを実行してください。起動後にブラウザーで Ctrl+F5 を押してください。
- Python・GPU別の依存構成と既定テーマはv1.4.0と同じです。AMD実機での起動・生成は未検証です。

### English

- Checkboxes toggle ADetailer and Hires.fix processing. The arrow opens or closes settings without changing the enabled state.
- Reduced redraws when using ADetailer, switching top-level tabs or switching between Generation and LoRA. Ar PlusPlus applies fixed sizes locally and Forge Couple avoids redundant preview requests.
- At viewport sizes of at least 1,500 × 620 px, prompts and settings appear on the left. Generate controls, the sticky preview and scrollable details appear on the right. Styles options open above the preview. Disable `forge-uwqhd-layout` in Extensions to keep the standard layout.
- Close Forge and choose option 1 or 2 in `ForgeNEO-Update.exe`, or run the new installer beside the existing `ForgeNEO-Anima` folder. Reopen Forge and press Ctrl+F5.
- Python, GPU dependencies and the default theme are unchanged from v1.4.0. Startup and generation on AMD hardware remain untested.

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
