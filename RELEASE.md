# ForgeNEO Anima Setup

[Install-ForgeNEO.bat](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.2/Install-ForgeNEO.bat) · [日本語](README.md) · [English](README.en.md)

## v1.4.2 · anima-20261220.2 · 2026-12-20

- LoRAの一括取得時に短い間隔でリクエストが続くのを抑えました。投稿一覧やファイル取得時にHTTP 429が返ると、処理ログに待ち時間を表示し、同じページまたはファイルを最大3回再試行します。待機中も「中止」を押せます。
- サーバーの待ち時間指定を優先します。指定がない場合は30秒、60秒、120秒の順に待ちます。指定が1時間を超える場合や制限が続く場合は、時間をおいて同じ保存先と分類で再実行してください。照合済みのファイルは再取得しません。
- ForgeとLoRAダウンローダーを閉じ、`ForgeNEO-Update.exe` の1または2で更新してください。[単体版](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.2/ForgeNEO-LoRA.exe)も同じ内容です。Forge本体、拡張機能、Python・GPU依存構成はv1.4.1から変更していません。

### English

- The LoRA downloader spaces out request starts and retries the affected listing page or file up to three times after HTTP 429. The log shows the wait time. Click **中止** to cancel.
- Server retry instructions take priority. The fallback delays are 30, 60 and 120 seconds. If the delay exceeds an hour or the limit persists, try the same selection and folder later. Verified files are skipped.
- Close Forge and the LoRA downloader and choose option 1 or 2 in `ForgeNEO-Update.exe`. The [standalone EXE](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.2/ForgeNEO-LoRA.exe) is identical. Forge, extensions, Python and GPU dependencies are unchanged from v1.4.1.
