# Rx ワークベンチ（PWA版）

薬剤師向けの業務補助ツール。ホーム画面に追加してアプリとして使えます。

- 添付文書・インタビューフォーム検索（PMDA の PDF へ直接リンク、ひらがな・複数語で絞り込み）
- 小児の用量計算と処方量の判定
- 医療用麻薬：持続注射の組成作成、組成からの量チェック、オピオイドスイッチング換算

## インストール
- iPhone：Safari で開く → 共有 → 「ホーム画面に追加」
- Android：Chrome で開く → 「アプリをインストール」

一度開くと、圏外でも計算と検索候補が使えます（PDF の表示には通信が必要）。

## 構成
| ファイル | 内容 |
|---|---|
| index.html | アプリ本体 |
| pmda.json | 製品ごとの添付文書・IF の PDF リンク（PMDA 医療用医薬品情報検索から収集） |
| sw.js | オフライン対応（Service Worker） |
| manifest.webmanifest, icons/ | ホーム画面用の設定とアイコン |
| tools/ | pmda.json を作り直すためのスクリプト |

## 更新
- 品目は厚生労働省「薬価基準収載品目リスト」（約1.26万品目）、PDF リンクは PMDA の成分別一覧ページ（GeneralList/7桁コード）から取得。
- 薬価改定・新規収載や添付文書の改訂に合わせて、定期的に pmda.json を作り直す。
  1. 厚労省のページから内用薬・注射薬・外用薬・歯科用薬剤の Excel を取得
  2. `python3 tools/mhlw_to_json.py *.xlsx` → mhlw.json と codes.txt
  3. `mkdir gl && xargs -P 3 -n 1 tools/fetch_generallist.sh < codes.txt`（PMDA の一覧ページを取得、約1時間）
  4. `pip install openpyxl pykakasi && python3 tools/build_all.py "薬価 YYYY/MM/DD 適用・PMDA YYYY/MM/DD 取得"` → pmda_all.json を pmda.json として置き換え
- index.html などを変えたときは `sw.js` の `VERSION` を上げると、利用者の端末に新しい版が届く。

## 注意
本ツールは確認作業の補助です。用量は主に先発品の添付文書（作成時点）に基づきます。最終判断は最新の添付文書と処方医への確認で行ってください。
