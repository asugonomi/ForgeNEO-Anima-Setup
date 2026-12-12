# ForgeNEO Anima Setup

日本語 · [English installation guide](README.en.md)

Windows PCで、文章からイラストを生成するためのインストーラーです。画像生成ソフトのForge Neoと標準モデルの **Anima Base v1.0** を自動で導入します。ブラウザーで操作し、画像は自分のPCで生成・保存します。

**[Install-ForgeNEO.bat をダウンロード](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/latest/download/Install-ForgeNEO.bat)**

初回に保存するのはこのBATファイル1つです。Python、Git、既存のForge環境、APIキーの準備は不要です。追加モデルの **Ignavia** とLoRAは希望する場合だけ後から導入できます。

## 1. インストールする

用意するものは、Windows x64のPC、インターネット接続、通常は対応GPUとそのドライバーです。インストール先はローカルのNTFSドライブを推奨します。初回は空き容量が24 GiB未満だと停止するため、**35 GiB以上** 空けておくと安心です。生成画像や追加モデルには別途容量が必要です。

1. インストール先に空のフォルダーを作ります。たとえばDドライブを使う場合は `D:\AI` を作り、そこに上のBATを保存します。
2. `Install-ForgeNEO.bat` をダブルクリックします。黒い画面に保存先と進行状況が表示されます。セットアップ用のZIPやEXEは自動で取得します。
3. **「セットアップ完了」** と表示されるまで画面を開いておきます。例の場合、`D:\AI\ForgeNEO-Anima` が作成されます。以降のパスはこのフォルダーを基準にしています。

## 2. 最初の1枚を作る

1. `ForgeNEO-Anima` の中の **`ForgeNEO.exe`** をダブルクリックします。ブラウザーが開くまで待ち、黒い画面は使用中も開いたままにします。
2. 画面上部でプリセットが **Anima**、チェックポイント（画像生成モデル）が **`anima-base-v1.0.safetensors`** になっていることを確認します。
3. **txt2img** タブのプロンプト欄に、たとえば `a small orange cat sitting on a windowsill, morning sunlight, anime illustration` と入力します。
4. 最初は幅と高さをそれぞれ `512`、バッチサイズを `1` にして **生成（Generate）** を押します。画像が表示されたら成功です。初期設定では `forge\outputs\txt2img-images` の中に保存されます。

終了するときは起動した黒い画面を閉じます。次回からは `ForgeNEO.exe` だけで起動できます。

## 3. 必要なモデルを追加する

### Ignavia（任意）

IgnaviaはAnima用の別の画像生成モデルです。初回セットアップと標準モデルの同期ではダウンロードしません。

1. Forgeを終了し、**`ForgeNEO-Update.exe`** を開きます。
2. `6` を入力してEnterを押し、確認画面で `y` と入力してEnterを押します。新規取得には作業用を含めて約6 GiBの空きが必要です。完了後に残るモデルは約2.9 GiBです。
3. 追加完了後に `0` で更新画面を閉じ、Forgeを起動します。Animaのチェックポイント一覧から **`Ignavia_int8ConvRot.safetensors`** を選びます。元に戻すときはAnima Baseを選びます。

旧版の同一データがあれば再利用し、必要な場合だけ[Hugging Faceの配布元](https://huggingface.co/kurousagi132/FnMoChIrMrgBl5_int8ConvRot)から取得します。配布元では旧名が使われています。ツールがIgnaviaのモデル情報を付け、完成ファイルのSHA-256を照合します。

### LoRA（任意）

LoRAはキャラクターや画風などを追加する小型モデルです。**`ForgeNEO-LoRA.exe`** を開き、CivitaiのAPIキーを入力して「投稿一覧を取得」を押します。キーはアプリの終了時に破棄されます。

投稿者 `asugonomi` の作品から、AnimaまたはIllustriousの「ウマ娘」「その他キャラ」「コンセプト」を選べます。標準のAnima BaseやIgnaviaで使う場合は **Anima** 側を選んでください。Illustrious用には対応するチェックポイントを別途用意します。

合計容量を確認し、「選んだ分類をダウンロード」を押します。通常は各モデル・系統の最新版を取得します。「旧バージョンも含める」で過去版も選べます。保存先は `forge\models\Lora` 配下です。同じ場所にある検証済みファイルは再利用します。[単体版のEXE](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/latest/download/ForgeNEO-LoRA.exe) では「参照」から保存先を選べます。

## 更新・トラブル対処

| やりたいこと・症状 | 操作 |
| --- | --- |
| セットアップが途中で止まった | 空き容量と接続を確認し、同じ場所でBATを再実行します。取得済みのファイルは照合して再利用します。 |
| ブラウザーが開かない | 起動画面の `Running on local URL` に続くアドレスをコピーし、ブラウザーで開きます。エラーは黒い画面か `logs` 内の最新ログで確認できます。 |
| GPUが見つからない・演算に失敗する | CPUへの自動切り替えはありません。ドライバーを確認し、初回導入中ならBATを再実行、導入済みなら更新メニューの `4` でGPUを再検出します。 |
| CPUを明示的に使いたい | BATを置いたフォルダーでコマンドプロンプトを開き、`Install-ForgeNEO.bat --cpu` を実行します。次回もCPUが選ばれます。処理には時間がかかります。 |
| 本体や拡張機能を更新したい | Forgeを終了して `ForgeNEO-Update.exe` を開きます。`1` は本体、`2` は拡張機能、`3` は標準モデルの同期、`5` は直前のソフトウェア更新の取り消しです。 |
| 旧版から移行したい | Forgeと付属ツールを閉じ、`ForgeNEO-Anima` フォルダーの**隣**に最新版BATを置いて実行します。既存のモデル選択と設定は維持されます。別のドライブに移す場合は新しい場所で再インストールします。 |

## 標準で入るもの

[Anima Base v1.0、テキストエンコーダー、VAE](https://huggingface.co/circlestone-labs/Anima)、日本語と英語の併記表示、プロンプトの入力を補助する辞書・ワイルドカード、生成設定、顔や手の検出・補正用ツール、画像拡大用モデルなどを導入します。外部拡張は30件で、一部は初期状態で無効です。プロンプトスタイルのCSVやワイルドカードが参照する個別LoRAは別途用意してください。[同梱内容の一覧](inventory.json)

Anima Baseでの生成はRTX 4070 Ti SUPERと手動CPUモードで確認済みです。AMD ROCmとIntel XPUは自動検出に対応していますが、実機での生成は未検証です。各ソフトウェアとモデルの利用条件は配布元で確認してください。
