# v1.4.10 · anima-20261225.2

## Source and release pins

同梱する [Forge AutoCast](https://github.com/asugonomi/forge-autocast/tree/8a466d5ede9a215ee7c332b0add3e8c8a15efc83) の実行ファイル一式と LICENSE、PROVENANCE.md を収録しています（AGPL-3.0-or-later）。起動時の描き分けは無効です。

v1.4.2とv1.4.3ではLoRAダウンローダーのみ変更しました。Forgeと拡張機能のZIP、共通Pythonパッケージはv1.4.1と同じSHA-256です。

2026-12-12採取。2026-12-20に [v1.4.0](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/tag/v1.4.0) のUI 6ファイルを更新し、横長画面用の拡張を追加しました。実稼働版を基準とし、旧配布の[Setup v1.3.0](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/tag/v1.3.0)を比較元としました。共通する22リポジトリでoriginの実質変更はなく、7件のcommitが変わりました。追加の2件は `extensions-disabled` に保管します。Git外の10件は現物のローカルソースを正本とし、記録にない上流は推定していません。ビルトイン22件は本体内で管理します。

[manifest.json](manifest.json) に取得元、commit、ブランチ、有効状態、ソース全体と独自差分のIDを収録。[files.json](files.json) は4,264ファイルのSHA-256です。[provenance.json](provenance.json) の `patches` は上流blobと配布後のSHA-256の組です。先頭のnullはHEADにないファイルまたはGit外のデータです。改行のみの差は変更数に含めません。`portable` はパスや個人固有のメタデータを置換した5件、`assets` はJS/CSS等のハッシュです。実ソースは `forge-ui.zip` と `extensions-ui.zip` に含まれます。

| フォルダー | v1.3.0 | 現物 | 変更 / 追加等 | 有効 |
|---|---|---|---:|---|
| `.` | 7d6fd36c | [22505e9e](https://github.com/Haoming02/sd-webui-forge-classic/tree/22505e9e8aa30c5a0433ebab5d95d41daedc08fd) | 13 / 21 | ○ |
| `extensions/--sd-webui-ar-plusplus` | 8b900cd2 | [8b900cd2](https://github.com/altoiddealer/--sd-webui-ar-plusplus/tree/8b900cd2748f95bce455db62ba0cb08093a3ca59) | 2 / 3 | ○ |
| `extensions/aadetailer-neoforge` | c4c036d3 | [e3451e22](https://github.com/abzaloff/aadetailer-neoforge/tree/e3451e2207ac873b71af53fa1b861fd723cf6120) | 2 / 0 | ○ |
| `extensions/anima-model-tools` | f1aab379 | [4d479d3a](https://github.com/asugonomi/anima-model-tools/tree/4d479d3aea21dc26e60a6e571ca94dc40131e573) | 0 / 0 | ○ |
| `extensions/anima-native-tools` | — | local 860b7a9f17 | 0 / 1 | ○ |
| `extensions/fine-film-grain` | — | local c0cee12b46 | 0 / 1 | ○ |
| `extensions/forge-autocast` | — | [8a466d5e](https://github.com/asugonomi/forge-autocast/tree/8a466d5ede9a215ee7c332b0add3e8c8a15efc83) | 0 / 0 | ○ |
| `extensions/forge-neo-Anima-HareSkip` | 73c18f89 | [73c18f89](https://github.com/Rootport-AI/forge-neo-Anima-HareSkip/tree/73c18f89c9ae55221b45baf35232a6f18d2e2067) | 0 / 0 | — |
| `extensions/forge-prompt-enhancer` | — | local 56d7149e59 | 0 / 3 | — |
| `extensions/forge-remote-e-connect` | — | local ad85d01800 | 0 / 15 | ○ |
| `extensions/forge-remote-job-control` | — | local 5dee3721e0 | 0 / 1 | ○ |
| `extensions/forge-remote-private-connect` | — | local 898d3a00cf | 0 / 10 | ○ |
| `extensions/forge-uwqhd-layout` | — | local 69563955d0 | 0 / 2 | ○ |
| `extensions/forge-video-studio` | — | local 7654d628af | 0 / 51 | — |
| `extensions/model-keyword` | 37f3667d | [3e841dfa](https://github.com/mix1009/model-keyword/tree/3e841dfa2a9c958a195a6d4fc1a1e1d2fc0d8d0b) | 1 / 2 | ○ |
| `extensions/NeoMerger` | fc116dc4 | [fc116dc4](https://github.com/AkiumAI/NeoMerger/tree/fc116dc4f34812a439d232cc96491867f8bcc4e7) | 1 / 4 | ○ |
| `extensions/repeat-generate-4NEO` | d15479ff | [d15479ff](https://github.com/hirorohi03/repeat-generate-4NEO/tree/d15479ff3b4f5dee7a0e2bbe2d8bbd5b87a575bf) | 0 / 0 | ○ |
| `extensions/ScribeNEO` | e9a9deac | [e9a9deac](https://github.com/hirorohi03/ScribeNEO/tree/e9a9deaced174c040f4ddff0540432d761c7c650) | 0 / 0 | ○ |
| `extensions/sd-dynamic-prompts` | 3e624527 | [3e624527](https://github.com/abzaloff/sd-dynamic-prompts/tree/3e62452776f52e2c641c2c52d3cd908140c3743e) | 1 / 43 | ○ |
| `extensions/sd-forge-couple` | c7884e81 | [c7884e81](https://github.com/Haoming02/sd-forge-couple/tree/c7884e81623d7fcbf4c92e3aea14ced8b5b6aa74) | 1 / 1 | ○ |
| `extensions/sd-webui-bilingual-localization` | 533b7757 | [533b7757](https://github.com/journey-ad/sd-webui-bilingual-localization/tree/533b7757182ab45ea58e69c7799aa0082b7ba471) | 0 / 0 | ○ |
| `extensions/sd-webui-er-sde-comfy` | — | local 29067dd89a | 0 / 9 | ○ |
| `extensions/sd-webui-forge-spectrum` | 61296649 | [61296649](https://github.com/hirorohi03/sd-webui-forge-spectrum/tree/61296649ce09cb30b9bdd43f65e0ef9eabc62d26) | 0 / 0 | — |
| `extensions/sd-webui-negpip` | 97140e4d | [97140e4d](https://github.com/hako-mikan/sd-webui-negpip/tree/97140e4d6e3b5d6eb318337d246a96283ca3f218) | 0 / 0 | — |
| `extensions/sd-webui-ph3-image` | — | local c5c14ae3c2 | 0 / 104 | ○ |
| `extensions/sd-webui-pnginfo-beautify` | 8acb72bd | [8acb72bd](https://github.com/bluelovers/sd-webui-pnginfo-beautify/tree/8acb72bd44188b68bab71f466ba5660dfd1fdfcf) | 0 / 0 | ○ |
| `extensions/sd-webui-prompt-all-in-one-neo` | cecd70ed | [ee8f3ec1](https://github.com/eduardoabreu81/sd-webui-prompt-all-in-one-neo/tree/ee8f3ec12f5143531c8ce2b1215fb13c3a664324) | 13 / 23 | ○ |
| `extensions/sd-webui-RandomResolution` | dd48ee08 | [dd48ee08](https://github.com/IkariOkuto/sd-webui-RandomResolution/tree/dd48ee0869540147383e092975bfab8ec7e0a921) | 0 / 0 | — |
| `extensions/sd-webui-tagcomplete-neo` | 781a0b12 | [4ca861ba](https://github.com/eduardoabreu81/sd-webui-tagcomplete-neo/tree/4ca861ba9c35c0bfcd7f9743590365d4a21ba546) | 2 / 18 | ○ |
| `extensions/Stable-Diffusion-Webui-Civitai-Helper-RED-UPDATE` | 2556ffd6 | [2556ffd6](https://github.com/Replactionap/Stable-Diffusion-Webui-Civitai-Helper-RED-UPDATE/tree/2556ffd6b9032e66669e31433bd74090e7f5d1b4) | 1 / 0 | ○ |
| `extensions/stable-diffusion-webui-localization-ja_JP` | d639f8ca | [d639f8ca](https://github.com/L4Ph/stable-diffusion-webui-localization-ja_JP/tree/d639f8ca6d635686806bebfc8fb6efbe9a71e636) | 0 / 0 | ○ |
| `extensions/TagComplete-Neo-Multi-CSV` | 4d6d95cf | [e8a15875](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV/tree/e8a158755245e4662a15c0f08286b71fca1432f7) | 0 / 15 | — |
| `extensions/z-tipo-extension` | 549a4336 | [549a4336](https://github.com/KohakuBlueleaf/z-tipo-extension/tree/549a43365a1fb5e1c545f8a253562627f782caaa) | 0 / 1 | ○ |
| `extensions-disabled/Forge-Neo-Generation-Queue` | — | [28f26fc6](https://github.com/ukr8b3g-cmyk/Forge-Neo-Generation-Queue/tree/28f26fc67d9cb974efd063e712b84e4a9b5dbcc4) | 2 / 0 | — |
| `extensions-disabled/sd-amateur-filter` | — | [a7a0c745](https://github.com/ZyloO-ai/sd-amateur-filter/tree/a7a0c745a6e4a079f27b27966672677f5e5514d1) | 0 / 0 | — |

## UIとデータ

- [UIの差し替えファイル](ui-overrides) はForgeの script.js、inputAccordion.js、Ar PlusPlus のPythonとJS、Forge Couple のJSです。Gradio 4.40.0で対応するイベント構成を確認した箇所に限り、不要な全体更新を減らします。ADetailerの各タブの有効状態は同じセッションで保存します。Ar PlusPlus の固定サイズ表は起動時に設定ファイルから再生成します。
- [横長画面用拡張](local-extensions/forge-uwqhd-layout) は幅1,500px以上かつ高さ620px以上の表示領域で有効です。ブラウザーのズームやウィンドウサイズで自動的に切り替わります。
- Prompt All-in-OneはタグIDと行の保持、Tooltip等の解放、高さ計測の集約、一覧データの展開とVue反映の調整を含みます。`javascript/main.entry.js` のSHA-256は `a3f5f5928f95e59b34e0958a9238751761e09fe9aed1b2cf88c1becaa1a4ed66` です。
- Tag Autocompleteは日本語辞書、関連語データ、Worker・キャッシュ・初回要求経路を含めて固定。LoRAは共有情報と `javascript/extraNetworks.js` の並べ替え省略を採用。画面全体やGradio本体の改変は行いません。
- Forge標準の `webpath` がファイルの更新時刻をURLに付けます。セットアップは中身が一致するJSを書き直しません。既存のAll-in-Oneが一部のCSSへ独自に付ける時刻は従来どおりです。
- 旧配布で公開済みの辞書・ワイルドカード名を許可リストとし、内容は現物を使用。テーマ、公開可能な表示設定、タグ設定と拡張の有効状態を反映。履歴、お気に入り、個人のスタイル、アクセストークン、キャッシュ、モデル選択は引き継いで配布しません。配布先のモデル参照は導入時に解決します。
- `manifest.hf` は[Anima Base・Qwen・VAE](https://huggingface.co/circlestone-labs/Anima)をそれぞれ `models/Stable-diffusion/U-net`、`models/text_encoder`、`models/VAE` に、`tipo` は `extensions/z-tipo-extension/models` に配置します。`tag=v1.0.0` はハッシュ不変の検出器、SAM、拡大用、プレビュー用資材の参照先です。[Ignavia](ignavia.json) は任意で `models/Stable-diffusion/U-net/AnimaTools` 配下へ導入します。ユーザーのモデルやLoRAは配布ZIPに含めません。

## Runtime and GPU candidates

[固定構成](runtime.json) はCPython 3.13.15 x64、実際に有効な183パッケージの版、共通179件とプラットフォーム差分の取得元・チェックサムを記録しています。出所を記録していない既存パッケージはinstalled RECORDを出所とし、過去のダウンロードURLは推定しません。重複する古いpipメタデータは除外し、実際に読み込む26.1.1を採用。新しいvenvに共通部分35,588ファイルを展開し、専用依存を導入します。Gradio 4.40.0、FastAPI 0.127.1、transformers 4.57.6。追加のxformersやSageAttentionは固定環境にありません。

- NVIDIAの基準はtorch 2.11.0+cu130、torchvision 0.26.0+cu130、llama-cpp-python 0.3.34 CUDA版、nvidia-ml-py 13.610.43。CUDA 12.6は別候補です。
- AMDは同じPython、torch 2.11.0、torchvision 0.26.0の[ROCm 10.0.0ビルド](https://stable.repo.amd.com/rocm/whl-next/torch/)です。ROCm SDKとデバイス別のライブラリを使用し、NVMLを外し、llama-cpp-pythonは同版のCPU用です。これはTIPO等の補助推論用です。Forgeの生成デバイスはHIP演算が通ったGPUです。[AMDの互換表](https://rocm.docs.amd.com/en/docs-10.0.0/compatibility/compatibility-matrix.html?fam=radeon&gfx=gfx1201&gpu=amd-radeon-rx-9070-xt&os=windows)を参照し、Windowsビルド26200以降とAdrenalin 26.8.1を基準にします。WMIではドライバー状態と数値版を確認します。マーケティング版との厳密な対応判定は行いません。
- 自動検出では保存済みの使用可能な構成を優先し、初回はCUDA 13、対応Radeon、CUDA 12.6、Intel Arc、他のIntel Graphicsの順。実デバイス名、番号、CUDAまたはHIP、AMDアーキテクチャ、行列演算とNMSを検査します。動作しない候補は切り替えず、全候補失敗時は終了。手動CPUは `--cpu` 指定でのみ有効化します。

### AMD candidates / 自動判定対象

機種名に加えて実行時の検査が必要です。`experimental` は自動選択しません。**No AMD hardware verification.** gfx1201の依存導入とimportのみ実施。Intel、CPU、CUDA 12.6も実生成は未検証です。

- `gfx1100`　Radeon RX 7900 XTX, Radeon RX 7900 XT, Radeon RX 7900 GRE, Radeon PRO W7900 Dual Slot, Radeon PRO W7900, Radeon PRO W7800 48GB, Radeon PRO W7800
- `gfx1101`　Radeon RX 7800 XT, Radeon RX 7800, Radeon RX 7700 XT, Radeon RX 7700, Radeon PRO W7700, Radeon PRO V710
- `gfx1102`　Radeon RX 7700S, Radeon RX 7650 GRE, Radeon RX 7600 XT, Radeon RX 7600, Radeon RX 7400
- `gfx1201`　Radeon RX 9070 XT, Radeon RX 9070 GRE, Radeon RX 9070, Radeon AI PRO R9700
- `gfx1200`　Radeon RX 9060 XT, Radeon RX 9060 XT 8GB, Radeon RX 9060

## 更新と復旧

- 旧版の所有判定には [legacy.json](legacy.json) を使います。新しい状態は `state/deployment.json` と実行環境のポインターに記録します。別forkの旧commitを取り直す必要はありません。旧アップデーターで個別更新された未知のコードは保留します。
- 変更前のハッシュと取得物を確認し、新しい実行環境を別の場所で検査します。コード・管理ファイル・状態の差分は `backups/release-*` にまとめます。中断時は同じBATで復旧・再試行。更新後の手動変更がある場合は、復元も競合を表示して保留します。オプション5でソフトウェアを戻しても、モデル、追加データ、取得済みキャッシュ、新規作成した非アクティブの実行環境は残します。
- 通常更新はこのリポジトリの安定版Releaseの `setup.zip` とGitHubが返すSHA-256を使用。各拡張の上流先端へは更新しません。ソフトウェア更新の前にForgeと付属ツールを終了してください。

## Rebuild on Windows x64

一般利用時はビルド不要です。リリース再構築では配布物と同じバイト列を保ちます。

v1.4.4を再構築する場合は、v1.4.3の `forge-ui.zip` と `extensions-ui.zip` を `previous` に置きます。Forge AutoCast の 8a466d5ede9a215ee7c332b0add3e8c8a15efc83 を改行変換なしで `forge-autocast` に展開し、Windowsで `python tools/repack_ui.py previous dist forge-autocast` を実行します。同版から変更のない `python-common.zip` を `dist` へコピーし、手順3に進みます。再構築する場合はCPython 3.13と同じ圧縮ライブラリを使用してください。

1. ソースの再採取が必要なときは、採取時のForgeツリーと作業用Python 3.13.15を使います。旧Releaseの `v1.0.0-forge.zip`、`v1.0.0-extensions.zip`、各版の `vX.Y.Z-setup.zip` を `legacy` に置きます。`python tools/capture.py <実環境> legacy dist` と実環境の `python tools/runtime.py dist` を実行します。実環境が改変された場合は差分と依存を再審査してください。
2. All-in-Oneの再ビルドは `extensions/sd-webui-prompt-all-in-one-neo/src` 配下でNode 22.16.0、npm 10.9.2、Vite 4.5.14を使用。配布する `package-lock.json` は作業時のnode_modules内の固定情報から復元した [lockfile](tools/aio-package-lock.json) です。`npm ci --ignore-scripts --no-audit --no-fund`、`npm run build` を実行し、JS、CSS、ソースマップの一致を確認します。
3. 既存の3つの配布ZIPがあれば再採取不要です。`dist` に置き、`python tools/build.py legacy/v1.3.0-setup.zip dist` を実行します。CPythonと起動・更新用ランチャーはハッシュ確認済みの旧版から再利用します。LoRAダウンローダーはWindowsの.NET Framework 4.xの `csc.exe` でビルドし、同じバイナリを単体版とsetup.zipに収録します。Windowsで `python tests/test_release.py`、`python tools/verify_release.py dist [導入先]` で検査します。
4. 新しい `v1.4.10` のReleaseにBAT、setup.zip、forge-ui.zip、extensions-ui.zip、python-common.zip、ForgeNEO-LoRA.exe、SHA256SUMS.txtをまとめて付けます。公開前はBATと4つのZIPを同じ場所に置きます。モデル、GPU用パッケージ等はネット接続が必要です。各プロジェクトの帰属表示とライセンスを保ってください。


## Forge AutoCast の自動更新

[Sync Forge AutoCast](.github/workflows/autocast.yml) が毎時17分・47分（UTC）に公開版の main を確認します。Actions から手動実行もできます。実行用ファイルとライセンス・出典の内容が同じ場合、再配布は行いません。

変更があれば前版の7ファイルを照合し、固定したコミットから対象ファイルを取得します。Python・JavaScriptの構文と配布内容のSHA-256を確認し、パッチ版を上げて公開します。WindowsのEXEとPython環境は前版を引き継ぎます。公開時の正本は該当タグのソースとRelease添付ファイルです。

ライセンス変更や手動リリースとの競合時は停止します。通信中断後は同じワークフローを再実行できます。利用者の環境へは ForgeNEO-Update.exe の1または2で反映します。
