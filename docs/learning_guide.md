# Wikipedia クローラー技術解説

## はじめに

このドキュメントでは、Wikipedia編集頻度分析システムで使用されている技術を初学者向けに解説します。実際のコードを参照しながら、各技術の基本を学んでいきましょう。

---

## 目次

1. [Web APIとは](#1-web-apiとは)
2. [HTTPリクエスト（requestsライブラリ）](#2-httpリクエストrequestsライブラリ)
3. [JSONデータの扱い方](#3-jsonデータの扱い方)
4. [データ分析（pandasライブラリ）](#4-データ分析pandasライブラリ)
5. [データ可視化（matplotlibライブラリ）](#5-データ可視化matplotlibライブラリ)
6. [ファイル操作](#6-ファイル操作)
7. [エラーハンドリング](#7-エラーハンドリング)
8. [レート制限とAPI利用マナー](#8-レート制限とapi利用マナー)

---

## 1. Web APIとは

### 1.1 APIの基本概念

**API（Application Programming Interface）** とは、あるソフトウェアが別のソフトウェアと通信するための「窓口」です。

例えるなら、レストランのウェイターのようなものです：
- あなた（プログラム）が注文（リクエスト）を出す
- ウェイター（API）が厨房（サーバー）に伝える
- 料理（データ）があなたに届けられる

### 1.2 Wikipedia APIの仕組み

WikipediaはMediaWiki APIを公開しており、誰でもプログラムからWikipediaのデータを取得できます。

```
【APIのURL】
https://ja.wikipedia.org/w/api.php
```

このURLに「パラメータ」を付けてアクセスすると、データが返ってきます。

### 1.3 実際のAPI呼び出し例

ブラウザで以下のURLにアクセスしてみてください：

```
https://ja.wikipedia.org/w/api.php?action=query&titles=東京都&prop=revisions&rvlimit=5&format=json
```

これは「東京都」の記事の最新5件の編集履歴を取得するリクエストです。

**パラメータの意味：**
| パラメータ | 値 | 意味 |
|-----------|-----|------|
| action | query | データを取得する |
| titles | 東京都 | 対象の記事タイトル |
| prop | revisions | 編集履歴を取得 |
| rvlimit | 5 | 最大5件まで |
| format | json | JSON形式で返す |

---

## 2. HTTPリクエスト（requestsライブラリ）

### 2.1 requestsとは

`requests` は、PythonでHTTP通信を行うための最も人気のあるライブラリです。Web APIとの通信に使います。

### 2.2 インストール方法

```bash
pip install requests
```

### 2.3 基本的な使い方

```python
import requests

# GETリクエストを送信
response = requests.get("https://ja.wikipedia.org/w/api.php")

# レスポンスの確認
print(response.status_code)  # 200 = 成功
print(response.text)         # 取得したデータ（テキスト形式）
print(response.json())       # 取得したデータ（辞書形式）
```

### 2.4 パラメータ付きリクエスト

実際のコード（`src/fetcher.py`）では、パラメータを辞書で渡しています：

```python
import requests

# パラメータを辞書で定義
params = {
    'action': 'query',
    'prop': 'revisions',
    'titles': '東京都',
    'rvprop': 'timestamp|user|comment|size|ids',
    'rvlimit': 500,
    'format': 'json'
}

# リクエスト送信
response = requests.get(
    'https://ja.wikipedia.org/w/api.php',
    params=params
)

# JSONとして取得
data = response.json()
```

**ポイント：**
- `params` に辞書を渡すと、自動的にURLエンコードしてくれる
- `response.json()` でPythonの辞書に変換できる

### 2.5 セッションの活用

複数のリクエストを送る場合は、`Session` を使うと効率的です：

```python
import requests

# セッションを作成
session = requests.Session()

# ヘッダーを設定（User-Agentなど）
session.headers.update({
    'User-Agent': 'WikiEditAnalyzer/1.0 (Educational)'
})

# セッションを使ってリクエスト（ヘッダーが自動適用される）
response = session.get(url, params=params)
```

**セッションを使うメリット：**
- 同じ設定（ヘッダーなど）を使い回せる
- 接続を再利用するため高速化される

### 2.6 タイムアウトの設定

ネットワークが遅い場合に無限に待たないよう、タイムアウトを設定します：

```python
response = session.get(
    url,
    params=params,
    timeout=30  # 30秒でタイムアウト
)
```

---

## 3. JSONデータの扱い方

### 3.1 JSONとは

**JSON（JavaScript Object Notation）** は、データを表現するための軽量なフォーマットです。Web APIの多くがJSONでデータを返します。

```json
{
    "name": "東京都",
    "population": 14000000,
    "wards": ["千代田区", "中央区", "港区"]
}
```

Pythonの辞書（dict）とリスト（list）に非常に似ています。

### 3.2 JSONの読み書き

```python
import json

# === JSONファイルを読み込む ===
with open('data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)  # 辞書として読み込み

# === JSONファイルに書き込む ===
data = {'name': '東京', 'value': 100}
with open('output.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

**重要なオプション：**
| オプション | 意味 |
|-----------|------|
| `ensure_ascii=False` | 日本語をそのまま保存（\uXXXXにしない） |
| `indent=2` | 見やすくインデントする |

### 3.3 実際のコード例

`src/fetcher.py` より：

```python
def データをキャッシュに保存(データ: dict, パス: str = "data/cache.json"):
    """取得したデータをJSONファイルに保存"""

    保存データ = {
        "取得日時": datetime.now().isoformat(),
        "データ": データ
    }

    with open(パス, 'w', encoding='utf-8') as f:
        json.dump(保存データ, f, ensure_ascii=False, indent=2)
```

---

## 4. データ分析（pandasライブラリ）

### 4.1 pandasとは

`pandas` は、データ分析のための強力なライブラリです。表形式のデータ（Excel的なもの）を効率的に扱えます。

### 4.2 インストール方法

```bash
pip install pandas
```

### 4.3 DataFrameの基本

**DataFrame** は、pandasの中心的なデータ構造で、2次元の表です。

```python
import pandas as pd

# リストからDataFrameを作成
data = [
    {'name': '田中', 'age': 20, 'score': 85},
    {'name': '鈴木', 'age': 22, 'score': 90},
    {'name': '佐藤', 'age': 21, 'score': 78},
]
df = pd.DataFrame(data)

print(df)
```

出力：
```
   name  age  score
0  田中   20     85
1  鈴木   22     90
2  佐藤   21     78
```

### 4.4 よく使う操作

```python
# 列を取得
df['name']          # 1列だけ
df[['name', 'age']] # 複数列

# 行を取得
df.iloc[0]          # インデックス番号で
df[df['age'] > 20]  # 条件でフィルタ

# ソート
df.sort_values('score', ascending=False)  # scoreで降順ソート

# 集計
df['score'].mean()  # 平均
df['score'].sum()   # 合計
df['score'].max()   # 最大値

# グループ化
df.groupby('age').size()  # 年齢ごとの人数
```

### 4.5 実際のコード例

`src/analyzer.py` より、編集履歴を分析する部分：

```python
def 記事の詳細を分析(記事タイトル: str, 編集履歴: list) -> dict:
    # リストをDataFrameに変換
    df = pd.DataFrame(編集履歴)

    # タイムスタンプを日時型に変換
    df['timestamp'] = pd.to_datetime(df['timestamp'])

    # 日付でソート
    df = df.sort_values('timestamp', ascending=True)

    # サイズの差分を計算（前の編集との差）
    df['size_diff'] = df['size'].diff().fillna(0).astype(int)

    # 日別の編集回数を集計
    df['date'] = df['timestamp'].dt.date
    日別編集数 = df.groupby('date').size()

    # ユーザー別の編集回数
    ユーザー別編集数 = df['user'].value_counts()

    return {
        "総編集回数": len(編集履歴),
        "参加ユーザー数": df['user'].nunique(),  # ユニークなユーザー数
        "最も活発な日": 日別編集数.idxmax(),
        "最多編集者": ユーザー別編集数.index[0],
    }
```

**主要なメソッド解説：**

| メソッド | 説明 |
|---------|------|
| `pd.to_datetime()` | 文字列を日時型に変換 |
| `df.sort_values()` | 値でソート |
| `df['col'].diff()` | 前の行との差分を計算 |
| `df.groupby().size()` | グループごとの件数 |
| `df['col'].value_counts()` | 値の出現回数を集計 |
| `df['col'].nunique()` | ユニークな値の数 |

---

## 5. データ可視化（matplotlibライブラリ）

### 5.1 matplotlibとは

`matplotlib` は、Pythonで最も広く使われているグラフ描画ライブラリです。

### 5.2 インストール方法

```bash
pip install matplotlib
```

### 5.3 基本的なグラフ作成

```python
import matplotlib.pyplot as plt

# データ
x = [1, 2, 3, 4, 5]
y = [10, 25, 15, 30, 20]

# グラフを作成
plt.figure(figsize=(10, 6))  # サイズ指定（横10インチ×縦6インチ）
plt.bar(x, y)                # 棒グラフ
plt.title('サンプルグラフ')    # タイトル
plt.xlabel('X軸ラベル')       # X軸ラベル
plt.ylabel('Y軸ラベル')       # Y軸ラベル
plt.savefig('graph.png')     # 画像として保存
plt.close()                  # グラフを閉じる（メモリ解放）
```

### 5.4 よく使うグラフの種類

```python
# 折れ線グラフ
plt.plot(x, y)

# 棒グラフ
plt.bar(x, y)

# 横棒グラフ
plt.barh(x, y)

# 円グラフ
plt.pie(values, labels=labels)

# 散布図
plt.scatter(x, y)
```

### 5.5 グラフの装飾

```python
plt.figure(figsize=(14, 6))

# 棒グラフ（色、透明度、枠線を指定）
plt.bar(x, y, color='steelblue', alpha=0.8, edgecolor='navy')

# タイトル（フォントサイズ、太字）
plt.title('グラフタイトル', fontsize=18, fontweight='bold')

# 軸ラベル
plt.xlabel('日付', fontsize=14)
plt.ylabel('編集回数', fontsize=14)

# グリッド線
plt.grid(axis='y', alpha=0.3, linestyle='--')

# X軸の目盛りを回転
plt.xticks(rotation=45, ha='right')

# レイアウトを自動調整
plt.tight_layout()

# 保存（解像度指定）
plt.savefig('output.png', dpi=150, bbox_inches='tight')
```

### 5.6 実際のコード例

`src/visualizer.py` より、時系列グラフを作成する部分：

```python
def 時系列グラフを作成(統計: dict, 設定: dict, 保存先: str):
    """日別編集回数の棒グラフを作成"""

    日別データ = 統計["日別編集データ"]

    # データを準備
    日付リスト = sorted(日別データ.keys())
    編集数リスト = [日別データ[日付] for 日付 in 日付リスト]

    # グラフを作成
    fig, ax = plt.subplots(figsize=(14, 6))

    # 棒グラフを描画
    bars = ax.bar(日付リスト, 編集数リスト, color='steelblue', alpha=0.8)

    # 最大値の日を赤色でハイライト
    最大インデックス = 編集数リスト.index(max(編集数リスト))
    bars[最大インデックス].set_color('crimson')

    # タイトルとラベル
    ax.set_title(f'日別編集回数の推移', fontsize=18, fontweight='bold')
    ax.set_xlabel('日付', fontsize=14)
    ax.set_ylabel('編集回数', fontsize=14)

    # グリッドを追加
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    # 保存
    plt.tight_layout()
    plt.savefig(保存先, dpi=150)
    plt.close()
```

### 5.7 複数のグラフを並べる（サブプロット）

```python
# 2行1列のサブプロット
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))

# 上段のグラフ
ax1.plot(x, y1)
ax1.set_title('グラフ1')

# 下段のグラフ
ax2.bar(x, y2)
ax2.set_title('グラフ2')

plt.tight_layout()
plt.savefig('subplots.png')
```

---

## 6. ファイル操作

### 6.1 パス操作（pathlibモジュール）

`pathlib` は、ファイルパスを扱うための標準ライブラリです。

```python
from pathlib import Path

# パスオブジェクトを作成
path = Path("output/graphs/timeline.png")

# パスの情報を取得
print(path.name)      # timeline.png（ファイル名）
print(path.stem)      # timeline（拡張子なしの名前）
print(path.suffix)    # .png（拡張子）
print(path.parent)    # output/graphs（親ディレクトリ）

# パスの結合
new_path = Path("output") / "graphs" / "test.png"
# → output/graphs/test.png

# ディレクトリを作成（親ディレクトリも含めて）
Path("output/graphs").mkdir(parents=True, exist_ok=True)
```

### 6.2 ファイルの読み書き

```python
# テキストファイルを読み込む
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()       # 全体を読み込み
    # または
    lines = f.readlines()    # 行ごとにリストで読み込み

# テキストファイルに書き込む
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write('Hello, World!\n')
    f.write('2行目です。\n')
```

**with文のメリット：**
- ファイルを自動的に閉じてくれる
- エラーが起きても安全に閉じる

### 6.3 実際のコード例

`main.py` より、Markdownレポートを作成する部分：

```python
def 詳細レポートを作成(統計: dict, 設定: dict, パス: str = "output/detail_report.md"):
    # 親ディレクトリを作成
    Path(パス).parent.mkdir(parents=True, exist_ok=True)

    # Markdownの内容をリストで構築
    lines = [
        f"# 📈 最多編集記事の詳細分析",
        "",
        f"**対象記事**: {統計['記事タイトル']}",
        "",
        "## 📊 基本情報",
        "",
        "| 項目 | 値 |",
        "|:-----|:-----|",
        f"| 総編集回数 | {統計['総編集回数']}回 |",
    ]

    # ファイルに書き込み
    with open(パス, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))  # リストを改行で結合
```

---

## 7. エラーハンドリング

### 7.1 try-except文

プログラムが予期しないエラーで停止しないよう、エラーを「捕捉」して処理します。

```python
try:
    # エラーが起きるかもしれない処理
    result = 10 / 0
except ZeroDivisionError:
    # ゼロ除算エラーの場合
    print("ゼロで割ることはできません")
except Exception as e:
    # その他のエラー
    print(f"エラーが発生しました: {e}")
```

### 7.2 よくあるエラーの種類

| エラー | 原因 |
|--------|------|
| `requests.exceptions.Timeout` | 通信がタイムアウトした |
| `requests.exceptions.RequestException` | 通信エラー全般 |
| `json.JSONDecodeError` | JSONのパースに失敗 |
| `KeyError` | 辞書に存在しないキー |
| `FileNotFoundError` | ファイルが見つからない |

### 7.3 リトライ処理

ネットワークエラーは一時的なことが多いので、数回リトライするのが定石です。

```python
import time

リトライ回数 = 3

for 試行 in range(リトライ回数):
    try:
        response = session.get(url, params=params, timeout=30)
        response.raise_for_status()  # ステータスコードがエラーなら例外発生
        data = response.json()
        break  # 成功したらループを抜ける

    except Exception as e:
        print(f"エラー（{試行 + 1}/{リトライ回数}）: {e}")

        if 試行 < リトライ回数 - 1:
            # 指数バックオフ（徐々に待ち時間を増やす）
            待ち時間 = 2 ** 試行  # 1秒、2秒、4秒...
            time.sleep(待ち時間)
        else:
            print("最大リトライ回数に達しました")
            return None
```

**指数バックオフとは：**
リトライするたびに待ち時間を倍々に増やす手法。サーバーに負荷をかけすぎないための配慮です。

---

## 8. レート制限とAPI利用マナー

### 8.1 レート制限とは

多くのAPIは「1秒間に〇回まで」というリクエスト制限を設けています。これを守らないと：
- アクセスがブロックされる
- サーバーに過大な負荷をかける
- 利用規約違反になる

### 8.2 レート制限の実装

```python
import time

レート制限_秒 = 1.0  # 1秒に1回まで

for 記事 in 対象記事リスト:
    # データを取得
    データ = 編集履歴を取得(記事)

    # 次のリクエストまで待機
    time.sleep(レート制限_秒)
```

### 8.3 User-Agentの設定

APIを利用する際は、自分が何者かを名乗るのがマナーです。

```python
session.headers.update({
    'User-Agent': 'WikiEditAnalyzer/1.0 (Educational Project; contact@example.com)'
})
```

**User-Agentに含めるべき情報：**
- アプリケーション名とバージョン
- 目的（Educational, Research など）
- 連絡先（任意だが推奨）

### 8.4 Wikipedia APIの利用規約

Wikipedia APIを使う際の主なルール：

1. **レート制限を守る**：1秒に1リクエスト程度が推奨
2. **User-Agentを設定する**：空のUser-Agentはブロックされる可能性
3. **過度な負荷をかけない**：短時間に大量のリクエストを送らない
4. **データの利用目的を明確に**：研究・教育目的であることを示す

---

## まとめ

このクローラーシステムでは、以下の技術を組み合わせて使っています：

| 技術 | 用途 | ライブラリ |
|------|------|-----------|
| Web API | データ取得 | Wikipedia MediaWiki API |
| HTTP通信 | APIとの通信 | requests |
| データ形式 | データの保存・読込 | json（標準） |
| データ分析 | 集計・加工 | pandas |
| 可視化 | グラフ作成 | matplotlib |
| ファイル操作 | パス・ファイル管理 | pathlib（標準） |

これらの技術は、Web開発、データサイエンス、自動化など様々な分野で応用できます。

---

## 演習問題

### 問題1: 基本的なAPI呼び出し

Wikipedia APIを使って「Python」の記事情報を取得してください。

```python
import requests

# ここにコードを書いてください
params = {
    'action': 'query',
    'titles': 'Python',
    'prop': 'info',
    'format': 'json'
}

# ヒント: requests.get() を使う
```

### 問題2: DataFrameの操作

以下のデータから、編集回数が5回以上のユーザーだけを抽出してください。

```python
import pandas as pd

data = [
    {'user': 'A', 'edits': 10},
    {'user': 'B', 'edits': 3},
    {'user': 'C', 'edits': 7},
    {'user': 'D', 'edits': 2},
]

df = pd.DataFrame(data)

# ここにコードを書いてください
# ヒント: df[df['列名'] >= 値] でフィルタリング
```

### 問題3: グラフ作成

以下のデータから棒グラフを作成し、`output.png` として保存してください。

```python
import matplotlib.pyplot as plt

days = ['月', '火', '水', '木', '金']
sales = [100, 150, 80, 200, 120]

# ここにコードを書いてください
# ヒント: plt.bar(), plt.savefig() を使う
```

---

## 参考リンク

- [requests公式ドキュメント](https://requests.readthedocs.io/)
- [pandas公式ドキュメント](https://pandas.pydata.org/docs/)
- [matplotlib公式ドキュメント](https://matplotlib.org/stable/contents.html)
- [Wikipedia API ドキュメント](https://www.mediawiki.org/wiki/API:Main_page/ja)

---

*この教材は WikiEditAnalyzer プロジェクトの学習用に作成されました*
