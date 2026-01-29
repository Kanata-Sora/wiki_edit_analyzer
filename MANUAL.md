# Wikipedia編集頻度分析システム - 起動マニュアル

## 概要

Wikipedia記事の編集履歴を取得し、編集頻度のランキング・詳細統計・グラフを自動生成するツールです。

## 動作環境

- Python 3.9 以上
- Windows / macOS / Linux
- インターネット接続（Wikipedia APIへのアクセス）

## セットアップ

### 1. 依存パッケージのインストール

```bash
cd wiki_edit_analyzer
pip install -r requirements.txt
```

インストールされるパッケージ:

| パッケージ | 用途 |
|-----------|------|
| requests | Wikipedia APIとの通信 |
| pandas | 編集データの集計・分析 |
| matplotlib | グラフ画像の生成 |

### 2. 設定ファイルの確認

`config.json` で分析対象や動作を設定できます。

```json
{
    "分析期間_日数": 30,
    "対象記事": ["東京都", "人工知能", ...],
    "レート制限_秒": 1.0,
    "グラフ設定": { "横幅": 14, "縦幅": 6, "解像度": 150 },
    "API設定": { ... }
}
```

| 項目 | 説明 | 既定値 |
|------|------|--------|
| 分析期間_日数 | 過去何日間の編集を取得するか | 30 |
| 対象記事 | 分析するWikipedia記事タイトルのリスト | 15記事 |
| レート制限_秒 | APIリクエスト間の待機秒数 | 1.0 |
| グラフ設定 | グラフの横幅・縦幅（インチ）、解像度（DPI） | 14x6, 150dpi |

記事を追加・削除したい場合は `対象記事` のリストを編集してください。

## 起動方法

### 通常実行（APIからデータ取得）

```bash
python main.py
```

全対象記事の編集履歴をWikipedia APIから取得し、分析・グラフ生成を行います。
取得したデータは `data/cache.json` に自動保存されます。

### キャッシュ使用（API呼び出しをスキップ）

```bash
python main.py --cache
```

前回取得済みのキャッシュデータを使って分析します。
API通信を行わないため高速に実行できます。キャッシュが存在しない場合は自動的にAPIから取得します。

## 出力ファイル

実行完了後、以下のファイルが `output/` ディレクトリに生成されます。

```
output/
├── ranking.md           # 編集頻度ランキング（Markdown）
├── detail_report.md     # 最多編集記事の詳細レポート（Markdown）
└── graphs/
    ├── timeline.png     # 日別編集回数の推移グラフ
    ├── size_change.png  # 記事サイズの変動グラフ
    └── contributors.png # 編集者の貢献度グラフ
```

## ディレクトリ構成

```
wiki_edit_analyzer/
├── main.py              # メインスクリプト（エントリーポイント）
├── config.json          # 設定ファイル
├── requirements.txt     # 依存パッケージ一覧
├── MANUAL.md            # このマニュアル
├── src/
│   ├── __init__.py
│   ├── fetcher.py       # データ取得（Wikipedia API通信）
│   ├── analyzer.py      # データ分析（ランキング・統計）
│   └── visualizer.py    # グラフ生成（matplotlib）
├── data/
│   └── cache.json       # キャッシュデータ（自動生成）
└── output/              # 出力先（自動生成）
```

## トラブルシューティング

| 症状 | 原因と対処 |
|------|-----------|
| `ModuleNotFoundError` | `pip install -r requirements.txt` を実行してください |
| `FileNotFoundError: config.json` | プロジェクトのルートディレクトリで実行してください |
| `記事が見つかりません` と表示される | `config.json` の記事タイトルがWikipediaに存在するか確認してください |
| グラフの日本語が文字化けする | `MS Gothic` フォントが必要です。macOSの場合は `Hiragino Sans` が使われます |
| API取得が遅い | `レート制限_秒` を小さくすると高速化できますが、1.0秒以上を推奨します |
