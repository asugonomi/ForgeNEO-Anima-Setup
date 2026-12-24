# 更新履歴 / Changelog

## v1.4.10 · anima-20261225.2 · 2026-12-25

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/cbd339cd61780f32fe614f0e24fce1aca37c237a...8a466d5ede9a215ee7c332b0add3e8c8a15efc83) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.9 · anima-20261225.1 · 2026-12-25

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/26ef35a7d2300abe639b61c85de1592e7b2d4796...cbd339cd61780f32fe614f0e24fce1aca37c237a) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.8 · anima-20261224.1 · 2026-12-24

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/a328c5ee0f36cb5e8b1da689cbf07691168f40ec...26ef35a7d2300abe639b61c85de1592e7b2d4796) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.7 · anima-20261223.2 · 2026-12-23

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/a47c8583a9a36c989d16c592b51201b2a4308412...a328c5ee0f36cb5e8b1da689cbf07691168f40ec) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.6 · anima-20261223.1 · 2026-12-23

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/6057fa8efb89b7a2c4baa2028520614d399660ab...a47c8583a9a36c989d16c592b51201b2a4308412) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.5 · anima-20261222.2 · 2026-12-22

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/compare/7b82b7955968e60957781a61c138b012052d7f26...6057fa8efb89b7a2c4baa2028520614d399660ab) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.

## v1.4.4 · anima-20261222.1 · 2026-12-22

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/blob/7b82b7955968e60957781a61c138b012052d7f26/README.ja.md) を同梱しました。txt2imgで「Forge AutoCast」を有効にすると、人物ごとにタグやLoRAを指定できます。

更新はForgeを終了し、`ForgeNEO-Update.exe` で 1 または 2 を選びます。すでに手動導入した場合は、設定をバックアップし、重複や競合を避けるため手動版を `extensions` の外へ移してください。キャラクターLoRAは別途用意してください。

### English

[Forge AutoCast](https://github.com/asugonomi/forge-autocast/tree/7b82b7955968e60957781a61c138b012052d7f26) is included. Enable it in txt2img to set tags and LoRAs for each person.

Close Forge and select 1 or 2 in `ForgeNEO-Update.exe`. If you installed AutoCast manually, back up its settings and move that copy outside `extensions` first to avoid duplicates or conflicts. Character LoRAs are separate.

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

## v1.4.2 · anima-20261220.2 · 2026-12-20

- LoRAの一括取得時に短い間隔でリクエストが続くのを抑えました。投稿一覧やファイル取得時にHTTP 429が返ると、処理ログに待ち時間を表示し、同じページまたはファイルを最大3回再試行します。待機中も「中止」を押せます。
- サーバーの待ち時間指定を優先します。指定がない場合は30秒、60秒、120秒の順に待ちます。指定が1時間を超える場合や制限が続く場合は、時間をおいて同じ保存先と分類で再実行してください。照合済みのファイルは再取得しません。
- ForgeとLoRAダウンローダーを閉じ、`ForgeNEO-Update.exe` の1または2で更新してください。[単体版](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.2/ForgeNEO-LoRA.exe)も同じ内容です。Forge本体、拡張機能、Python・GPU依存構成はv1.4.1から変更していません。

### English

- The LoRA downloader spaces out request starts and retries the affected listing page or file up to three times after HTTP 429. The log shows the wait time. Click **中止** to cancel.
- Server retry instructions take priority. The fallback delays are 30, 60 and 120 seconds. If the delay exceeds an hour or the limit persists, try the same selection and folder later. Verified files are skipped.
- Close Forge and the LoRA downloader and choose option 1 or 2 in `ForgeNEO-Update.exe`. The [standalone EXE](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.2/ForgeNEO-LoRA.exe) is identical. Forge, extensions, Python and GPU dependencies are unchanged from v1.4.1.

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
