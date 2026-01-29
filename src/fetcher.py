"""
データ取得モジュール

Wikipedia APIから編集履歴を取得するシンプルな関数群
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests


def 設定を読み込む(設定ファイルパス: str = None) -> dict:
    """設定ファイルを読み込む"""
    if 設定ファイルパス is None:
        設定ファイルパス = str(Path(__file__).resolve().parent.parent / "config.json")
    with open(設定ファイルパス, 'r', encoding='utf-8') as f:
        return json.load(f)


def 編集履歴を取得(記事タイトル: str, 設定: dict) -> list:
    """
    指定した記事の編集履歴を取得する

    引数:
        記事タイトル: Wikipedia記事のタイトル
        設定: 設定辞書

    戻り値:
        編集履歴のリスト
    """
    API設定 = 設定["API設定"]
    分析期間 = 設定["分析期間_日数"]

    # セッションを作成
    session = requests.Session()
    session.headers.update({
        'User-Agent': API設定["ユーザーエージェント"]
    })

    # 期間を計算
    終了日 = datetime.utcnow()
    開始日 = 終了日 - timedelta(days=分析期間)

    # APIパラメータ
    params = {
        'action': 'query',
        'prop': 'revisions',
        'titles': 記事タイトル,
        'rvprop': 'timestamp|user|comment|size|ids',
        'rvlimit': 500,
        'rvstart': 終了日.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'rvend': 開始日.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'rvdir': 'older',
        'format': 'json'
    }

    全編集履歴 = []
    リトライ回数 = API設定["リトライ回数"]

    # ページネーション対応
    rvcontinue = None

    while True:
        if rvcontinue:
            params['rvcontinue'] = rvcontinue

        # リトライ処理
        for 試行 in range(リトライ回数):
            try:
                response = session.get(
                    API設定["エンドポイント"],
                    params=params,
                    timeout=API設定["タイムアウト"]
                )
                response.raise_for_status()
                data = response.json()
                break
            except Exception as e:
                print(f"  ⚠️ エラー発生（{試行 + 1}/{リトライ回数}）: {e}")
                if 試行 < リトライ回数 - 1:
                    time.sleep(2 ** 試行)
                else:
                    print(f"  ❌ 取得失敗: {記事タイトル}")
                    return []

        # 編集履歴を抽出
        pages = data.get('query', {}).get('pages', {})
        for page_id, page_data in pages.items():
            if page_id == '-1':
                print(f"  ⚠️ 記事が見つかりません: {記事タイトル}")
                return []

            revisions = page_data.get('revisions', [])
            全編集履歴.extend(revisions)

        # 次ページがあるか確認
        if 'continue' in data:
            rvcontinue = data['continue'].get('rvcontinue')
            time.sleep(設定["レート制限_秒"])
        else:
            break

    return 全編集履歴


def 全記事の編集履歴を取得(設定: dict) -> dict:
    """
    設定ファイルの全記事の編集履歴を取得する

    戻り値:
        {記事タイトル: 編集履歴リスト} の辞書
    """
    対象記事 = 設定["対象記事"]
    全データ = {}

    print("=" * 60)
    print("📚 Wikipedia編集履歴を取得中...")
    print("=" * 60)
    print(f"対象記事数: {len(対象記事)}記事")
    print(f"分析期間: 過去{設定['分析期間_日数']}日間")
    print()

    for i, 記事タイトル in enumerate(対象記事, 1):
        print(f"[{i}/{len(対象記事)}] 取得中: {記事タイトル}...", end=" ")

        編集履歴 = 編集履歴を取得(記事タイトル, 設定)

        if 編集履歴:
            全データ[記事タイトル] = 編集履歴
            print(f"✅ {len(編集履歴)}件")
        else:
            print("❌ 失敗")

        # レート制限
        time.sleep(設定["レート制限_秒"])

    print()
    print(f"✅ 取得完了: {len(全データ)}/{len(対象記事)}記事")

    return 全データ


def _プロジェクトルート():
    return Path(__file__).resolve().parent.parent


def データをキャッシュに保存(データ: dict, パス: str = None):
    """取得したデータをJSONファイルに保存"""
    if パス is None:
        パス = str(_プロジェクトルート() / "data" / "cache.json")
    Path(パス).parent.mkdir(parents=True, exist_ok=True)

    保存データ = {
        "取得日時": datetime.now().isoformat(),
        "データ": データ
    }

    with open(パス, 'w', encoding='utf-8') as f:
        json.dump(保存データ, f, ensure_ascii=False, indent=2)

    print(f"💾 キャッシュ保存: {パス}")


def キャッシュからデータを読み込む(パス: str = None) -> dict:
    """キャッシュからデータを読み込む（存在すれば）"""
    if パス is None:
        パス = str(_プロジェクトルート() / "data" / "cache.json")
    try:
        with open(パス, 'r', encoding='utf-8') as f:
            保存データ = json.load(f)
            print(f"📂 キャッシュ読み込み: {保存データ['取得日時']}")
            return 保存データ["データ"]
    except FileNotFoundError:
        return None
