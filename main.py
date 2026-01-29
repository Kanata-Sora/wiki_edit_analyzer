"""
Wikipedia編集頻度分析システム - メインスクリプト


使い方:
    python main.py          # 全記事を分析
    python main.py --cache  # キャッシュを使用（API呼び出しをスキップ）
"""

import sys
import io
from datetime import datetime
from pathlib import Path

# Windows環境でのUTF-8出力対応
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# srcディレクトリをパスに追加
sys.path.insert(0, str(Path(__file__).parent))

from src.fetcher import (
    設定を読み込む,
    全記事の編集履歴を取得,
    データをキャッシュに保存,
    キャッシュからデータを読み込む
)
from src.analyzer import (
    ランキングを作成,
    ランキングを表示,
    ランキングをMarkdownで保存,
    記事の詳細を分析,
    サマリーを表示
)
from src.visualizer import 全グラフを作成


def 詳細レポートを作成(統計: dict, 設定: dict, パス: str = None):
    """詳細レポートをMarkdownで保存"""
    if パス is None:
        プロジェクトルート = Path(__file__).resolve().parent
        パス = str(プロジェクトルート / "output" / "detail_report.md")
    Path(パス).parent.mkdir(parents=True, exist_ok=True)

    今日 = datetime.now()

    lines = [
        f"# 📈 最多編集記事の詳細分析",
        "",
        f"**対象記事**: {統計['記事タイトル']}",
        f"**生成日時**: {今日.strftime('%Y年%m月%d日 %H:%M:%S')}",
        "",
        "---",
        "",
        "## 📊 基本情報",
        "",
        "| 項目 | 値 |",
        "|:-----|:-----|",
        f"| 📅 分析期間 | {統計['分析期間_開始']} ～ {統計['分析期間_終了']} |",
        f"| ✏️ 総編集回数 | **{統計['総編集回数']}回** |",
        f"| 👥 参加ユーザー数 | **{統計['参加ユーザー数']}人** |",
        f"| 📊 平均編集頻度 | {統計['平均編集頻度']:.1f}回/日 |",
        f"| 🔥 最も活発な日 | {統計['最も活発な日']} ({統計['最も活発な日の編集数']}回) |",
        f"| 👤 最多編集者 | {統計['最多編集者']} ({統計['最多編集者の編集数']}回, {統計['最多編集者の割合']:.1f}%) |",
        "",
        "---",
        "",
        "## 📈 グラフ",
        "",
        "### 日別編集回数の推移",
        "![時系列グラフ](graphs/timeline.png)",
        "",
        "### 記事サイズの変動",
        "![サイズ変動](graphs/size_change.png)",
        "",
        "### 編集者の貢献度",
        "![貢献者グラフ](graphs/contributors.png)",
        "",
        "---",
        "",
        "## 👥 上位編集者一覧",
        "",
        "| 順位 | ユーザー名 | 編集回数 |",
        "|-----:|:-----------|--------:|",
    ]

    for i, (ユーザー, 編集数) in enumerate(統計["ユーザー別編集データ"].items(), 1):
        lines.append(f"| {i} | {ユーザー} | {編集数}回 |")

    lines.extend([
        "",
        "---",
        "*WikiEditAnalyzer によって自動生成*"
    ])

    with open(パス, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"📝 詳細レポート保存: {パス}")


def main():
    """メイン処理"""
    print()
    print("🌐" + "=" * 58)
    print("   Wikipedia編集頻度分析システム")
    print("=" * 60)
    print()

    # 設定を読み込む
    設定 = 設定を読み込む()

    # キャッシュを使うかどうか
    キャッシュ使用 = "--cache" in sys.argv

    if キャッシュ使用:
        全データ = キャッシュからデータを読み込む()
        if 全データ is None:
            print("⚠️ キャッシュが見つかりません。データを取得します。")
            キャッシュ使用 = False

    if not キャッシュ使用:
        # データを取得
        全データ = 全記事の編集履歴を取得(設定)

        # キャッシュに保存
        データをキャッシュに保存(全データ)

    if not 全データ:
        print("❌ データがありません。終了します。")
        return

    # ランキングを作成
    ランキング = ランキングを作成(全データ)
    ランキングを表示(ランキング)
    ランキングをMarkdownで保存(ランキング, 設定)

    # 1位の記事を詳細分析
    top_記事タイトル = ランキング[0][0]
    top_編集履歴 = 全データ[top_記事タイトル]

    統計 = 記事の詳細を分析(top_記事タイトル, top_編集履歴)
    サマリーを表示(統計)

    # グラフを作成
    全グラフを作成(統計, 設定)

    # 詳細レポートを作成
    詳細レポートを作成(統計, 設定)

    # 完了メッセージ
    print()
    print("=" * 60)
    print("✅ 分析完了！")
    print("=" * 60)
    print()
    print("📁 出力ファイル:")
    print(f"   - output/ranking.md        : ランキング")
    print(f"   - output/detail_report.md  : 詳細レポート")
    print(f"   - output/graphs/           : グラフ画像")
    print()


if __name__ == "__main__":
    main()
