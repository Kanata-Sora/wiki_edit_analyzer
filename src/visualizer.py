"""
可視化モジュール

見やすいグラフを生成する
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd


def _プロジェクトルート():
    return Path(__file__).resolve().parent.parent

# 日本語フォント設定
plt.rcParams['font.family'] = ['MS Gothic', 'Hiragino Sans', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def 時系列グラフを作成(統計: dict, 設定: dict, 保存先: str = None):
    """
    日別編集回数の時系列グラフを作成

    大きくて見やすい棒グラフ
    """
    if 保存先 is None:
        保存先 = str(_プロジェクトルート() / "output" / "graphs" / "timeline.png")
    Path(保存先).parent.mkdir(parents=True, exist_ok=True)

    グラフ設定 = 設定["グラフ設定"]
    日別データ = 統計["日別編集データ"]

    # データを準備
    日付リスト = sorted(日別データ.keys())
    編集数リスト = [日別データ[日付] for 日付 in 日付リスト]

    # グラフを作成
    fig, ax = plt.subplots(figsize=(グラフ設定["横幅"], グラフ設定["縦幅"]))

    # 棒グラフ
    bars = ax.bar(日付リスト, 編集数リスト, color='steelblue', alpha=0.8, edgecolor='navy')

    # 最大値の日をハイライト
    最大インデックス = 編集数リスト.index(max(編集数リスト))
    bars[最大インデックス].set_color('crimson')
    bars[最大インデックス].set_alpha(1.0)

    # タイトルとラベル（大きめのフォント）
    ax.set_title(f"📊 日別編集回数の推移: {統計['記事タイトル']}", fontsize=18, fontweight='bold', pad=20)
    ax.set_xlabel('日付', fontsize=14)
    ax.set_ylabel('編集回数', fontsize=14)

    # グリッド
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    # X軸の設定
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(日付リスト) // 10)))
    plt.xticks(rotation=45, ha='right', fontsize=11)
    plt.yticks(fontsize=11)

    # 統計情報をグラフ内に表示
    統計テキスト = f"総編集回数: {統計['総編集回数']}回\n平均: {統計['平均編集頻度']:.1f}回/日"
    ax.text(0.02, 0.98, 統計テキスト, transform=ax.transAxes, fontsize=12,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.savefig(保存先, dpi=グラフ設定["解像度"], bbox_inches='tight', facecolor='white')
    plt.close()

    print(f"📈 時系列グラフ保存: {保存先}")


def サイズ変動グラフを作成(統計: dict, 設定: dict, 保存先: str = None):
    """
    記事サイズの変動グラフを作成

    増加=緑、減少=赤 で色分け
    """
    if 保存先 is None:
        保存先 = str(_プロジェクトルート() / "output" / "graphs" / "size_change.png")
    Path(保存先).parent.mkdir(parents=True, exist_ok=True)

    グラフ設定 = 設定["グラフ設定"]
    df = 統計["編集履歴DataFrame"]

    # グラフを作成（2段構成）
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(グラフ設定["横幅"], グラフ設定["縦幅"] * 1.5))

    # === 上段: 記事サイズの推移 ===
    ax1.plot(df['timestamp'], df['size'], color='steelblue', linewidth=2, marker='o', markersize=3)
    ax1.fill_between(df['timestamp'], df['size'], alpha=0.3, color='steelblue')

    ax1.set_title(f"📏 記事サイズの推移: {統計['記事タイトル']}", fontsize=16, fontweight='bold', pad=15)
    ax1.set_xlabel('日付', fontsize=12)
    ax1.set_ylabel('記事サイズ (バイト)', fontsize=12)
    ax1.grid(axis='both', alpha=0.3, linestyle='--')
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))

    # サイズ情報を表示
    開始サイズ = df['size'].iloc[0]
    終了サイズ = df['size'].iloc[-1]
    変化量 = 終了サイズ - 開始サイズ
    サイズ情報 = f"開始: {開始サイズ:,}B → 終了: {終了サイズ:,}B\n変化: {変化量:+,}B"
    ax1.text(0.02, 0.98, サイズ情報, transform=ax1.transAxes, fontsize=11,
             verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    # === 下段: 編集ごとのサイズ変動 ===
    colors = ['green' if x >= 0 else 'red' for x in df['size_diff']]
    ax2.bar(range(len(df)), df['size_diff'], color=colors, alpha=0.7, width=0.8)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)

    ax2.set_title('📊 各編集でのサイズ変動', fontsize=14, fontweight='bold', pad=10)
    ax2.set_xlabel('編集番号（古い → 新しい）', fontsize=12)
    ax2.set_ylabel('サイズ変動 (バイト)', fontsize=12)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')

    # 凡例
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='green', alpha=0.7, label='追加'),
                       Patch(facecolor='red', alpha=0.7, label='削除')]
    ax2.legend(handles=legend_elements, loc='upper right', fontsize=10)

    plt.tight_layout()
    plt.savefig(保存先, dpi=グラフ設定["解像度"], bbox_inches='tight', facecolor='white')
    plt.close()

    print(f"📉 サイズ変動グラフ保存: {保存先}")


def 貢献者グラフを作成(統計: dict, 設定: dict, 保存先: str = None):
    """
    編集者の貢献度グラフを作成

    円グラフ + 棒グラフ の2つ
    """
    if 保存先 is None:
        保存先 = str(_プロジェクトルート() / "output" / "graphs" / "contributors.png")
    Path(保存先).parent.mkdir(parents=True, exist_ok=True)

    グラフ設定 = 設定["グラフ設定"]
    ユーザー別データ = 統計["ユーザー別編集データ"]

    # 上位10人を取得
    ユーザーリスト = list(ユーザー別データ.keys())[:10]
    編集数リスト = list(ユーザー別データ.values())[:10]

    # その他を計算
    総編集数 = 統計["総編集回数"]
    上位合計 = sum(編集数リスト)
    その他 = 総編集数 - 上位合計

    # グラフを作成（横並び2つ）
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(グラフ設定["横幅"], グラフ設定["縦幅"]))

    # === 左: 円グラフ ===
    円グラフ用ラベル = [f"{u[:10]}..." if len(u) > 10 else u for u in ユーザーリスト]
    円グラフ用値 = 編集数リスト.copy()

    if その他 > 0:
        円グラフ用ラベル.append("その他")
        円グラフ用値.append(その他)

    colors = plt.cm.Set3(range(len(円グラフ用値)))
    explode = [0.05 if i == 0 else 0 for i in range(len(円グラフ用値))]

    wedges, texts, autotexts = ax1.pie(
        円グラフ用値,
        labels=円グラフ用ラベル,
        autopct=lambda p: f'{p:.1f}%' if p > 5 else '',
        colors=colors,
        explode=explode,
        startangle=90,
        textprops={'fontsize': 9}
    )

    ax1.set_title('👥 編集者の貢献割合', fontsize=14, fontweight='bold', pad=15)

    # === 右: 横棒グラフ ===
    y_pos = range(len(ユーザーリスト))
    colors_bar = plt.cm.Blues([(i + 3) / (len(ユーザーリスト) + 3) for i in range(len(ユーザーリスト))])

    bars = ax2.barh(y_pos, 編集数リスト, color=colors_bar, edgecolor='navy', alpha=0.8)

    # ラベル（ユーザー名を短縮）
    短縮ラベル = [f"{u[:15]}..." if len(u) > 15 else u for u in ユーザーリスト]
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(短縮ラベル, fontsize=10)
    ax2.invert_yaxis()  # 上位を上に

    ax2.set_title('📊 上位10編集者の編集回数', fontsize=14, fontweight='bold', pad=15)
    ax2.set_xlabel('編集回数', fontsize=12)
    ax2.grid(axis='x', alpha=0.3, linestyle='--')

    # 値をバーの右に表示
    for bar, count in zip(bars, 編集数リスト):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                 f'{count}回', va='center', fontsize=10)

    plt.tight_layout()
    plt.savefig(保存先, dpi=グラフ設定["解像度"], bbox_inches='tight', facecolor='white')
    plt.close()

    print(f"👥 貢献者グラフ保存: {保存先}")


def 全グラフを作成(統計: dict, 設定: dict):
    """全てのグラフを作成"""
    print()
    print("📊 グラフを生成中...")
    print()

    時系列グラフを作成(統計, 設定)
    サイズ変動グラフを作成(統計, 設定)
    貢献者グラフを作成(統計, 設定)

    print()
    print("✅ 全グラフ生成完了！")
