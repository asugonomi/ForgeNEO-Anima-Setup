# ForgeNEO Anima Setup

[Install-ForgeNEO.bat](https://github.com/asugonomi/ForgeNEO-Anima-Setup/releases/download/v1.4.1/Install-ForgeNEO.bat) · [日本語](README.md) · [English](README.en.md)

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
