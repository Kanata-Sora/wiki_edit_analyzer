"""
分析モジュール

編集履歴を分析してランキングや統計情報を生成する
"""

from datetime import datetime
from pathlib import Path

import pandas as pd


def _プロジェクトルート():
    return Path(__file__).resolve().parent.parent


def ランキングを作成(全データ: dict) -> list:
    """
    編集回数でランキングを作成する

    引数:
        全データ: {記事タイトル: 編集履歴リスト} の辞書

    戻り値:
        [(記事タイトル, 編集回数), ...] のリスト（編集回数降順）
    """
    ランキング = []

    for 記事タイトル, 編集履歴 in 全データ.items():
        編集回数 = len(編集履歴)
        ランキング.append((記事タイトル, 編集回数))

    # 編集回数で降順ソート
    ランキング.sort(key=lambda x: x[1], reverse=True)

    return ランキング


def ランキングを表示(ランキング: list):
    """ランキングをコンソールに表示"""
    print()
    print("=" * 60)
    print("📊 編集頻度ランキング（過去30日間）")
    print("=" * 60)
    print()
    print(f"{'順位':<4} {'記事タイトル':<25} {'編集回数':>10}")
    print("-" * 50)

    for i, (記事タイトル, 編集回数) in enumerate(ランキング, 1):
        # タイトルが長い場合は省略
        表示タイトル = 記事タイトル[:22] + "..." if len(記事タイトル) > 25 else 記事タイトル
        print(f"{i:<4} {表示タイトル:<25} {編集回数:>8}回")

    print()


def ランキングをMarkdownで保存(ランキング: list, 設定: dict, パス: str = None):
    """ランキングをMarkdownファイルとして保存"""
    if パス is None:
        パス = str(_プロジェクトルート() / "output" / "ranking.md")
    Path(パス).parent.mkdir(parents=True, exist_ok=True)

    今日 = datetime.now()
    開始日 = 今日 - pd.Timedelta(days=設定["分析期間_日数"])

    lines = [
        "# 📊 Wikipedia編集頻度ランキング",
        "",
        f"**分析期間**: {開始日.strftime('%Y-%m-%d')} ～ {今日.strftime('%Y-%m-%d')}",
        f"**対象記事数**: {len(ランキング)}記事",
        f"**生成日時**: {今日.strftime('%Y年%m月%d日 %H:%M:%S')}",
        "",
        "---",
        "",
        "| 順位 | 記事タイトル | 編集回数 |",
        "|-----:|:------------|--------:|",
    ]

    for i, (記事タイトル, 編集回数) in enumerate(ランキング, 1):
        # 1位にはメダル絵文字
        if i == 1:
            lines.append(f"| 🥇 {i} | **{記事タイトル}** | **{編集回数}回** |")
        elif i == 2:
            lines.append(f"| 🥈 {i} | {記事タイトル} | {編集回数}回 |")
        elif i == 3:
            lines.append(f"| 🥉 {i} | {記事タイトル} | {編集回数}回 |")
        else:
            lines.append(f"| {i} | {記事タイトル} | {編集回数}回 |")

    lines.append("")
    lines.append("---")
    lines.append("*WikiEditAnalyzer によって自動生成*")

    with open(パス, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"📝 ランキング保存: {パス}")


def 記事の詳細を分析(記事タイトル: str, 編集履歴: list) -> dict:
    """
    記事の詳細統計を分析する

    戻り値:
        統計情報の辞書
    """
    if not 編集履歴:
        return None

    # DataFrameに変換
    df = pd.DataFrame(編集履歴)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp', ascending=True).reset_index(drop=True)

    # サイズ差分を計算
    df['size_diff'] = df['size'].diff().fillna(0).astype(int)

    # 日別集計
    df['date'] = df['timestamp'].dt.date
    日別編集数 = df.groupby('date').size()

    # ユーザー別集計
    ユーザー別編集数 = df['user'].value_counts()

    # 統計情報を作成
    統計 = {
        "記事タイトル": 記事タイトル,
        "総編集回数": len(編集履歴),
        "参加ユーザー数": df['user'].nunique(),
        "分析期間_開始": df['timestamp'].min().strftime('%Y-%m-%d'),
        "分析期間_終了": df['timestamp'].max().strftime('%Y-%m-%d'),
        "平均編集頻度": len(編集履歴) / max(日別編集数.count(), 1),
        "最も活発な日": 日別編集数.idxmax().strftime('%Y-%m-%d') if len(日別編集数) > 0 else None,
        "最も活発な日の編集数": int(日別編集数.max()) if len(日別編集数) > 0 else 0,
        "最多編集者": ユーザー別編集数.index[0] if len(ユーザー別編集数) > 0 else None,
        "最多編集者の編集数": int(ユーザー別編集数.iloc[0]) if len(ユーザー別編集数) > 0 else 0,
        "最多編集者の割合": ユーザー別編集数.iloc[0] / len(編集履歴) * 100 if len(ユーザー別編集数) > 0 else 0,
        "日別編集データ": 日別編集数.to_dict(),
        "ユーザー別編集データ": ユーザー別編集数.head(10).to_dict(),
        "編集履歴DataFrame": df,
    }

    return 統計


def サマリーを表示(統計: dict):
    """統計情報をコンソールに表示"""
    print()
    print("=" * 60)
    print(f"📈 最多編集記事の詳細分析: {統計['記事タイトル']}")
    print("=" * 60)
    print()
    print(f"📅 分析期間: {統計['分析期間_開始']} ～ {統計['分析期間_終了']}")
    print(f"✏️ 総編集回数: {統計['総編集回数']}回")
    print(f"👥 参加ユーザー数: {統計['参加ユーザー数']}人")
    print(f"📊 平均編集頻度: {統計['平均編集頻度']:.1f}回/日")
    print(f"🔥 最も活発な日: {統計['最も活発な日']} ({統計['最も活発な日の編集数']}回)")
    print(f"👤 最多編集者: {統計['最多編集者']} ({統計['最多編集者の編集数']}回, {統計['最多編集者の割合']:.1f}%)")
    print()
