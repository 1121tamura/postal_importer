"""郵便番号データをAPIにアップロードする機能"""

import os
from typing import Optional

from dotenv import load_dotenv

# 生成されたAPIクライアントをインポート
try:
    from postal_api_client import ApiClient, Configuration, DefaultApi
    from postal_api_client.models import BulkPostalCode, PostalCode
except ImportError:
    raise ImportError(
        "APIクライアントがインストールされていません。\n"
        "generate_client.sh を実行してクライアントを生成してください。"
    )

from src.parser import PostalCodeData

# 環境変数を読み込み
load_dotenv()


class PostalCodeUploader:
    """郵便番号データをAPIにアップロードするクラス"""

    def __init__(
        self,
        api_base_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ):
        """
        Args:
            api_base_url: APIのベースURL (デフォルト: 環境変数 API_BASE_URL)
            username: Basic認証のユーザー名 (デフォルト: 環境変数 API_USERNAME)
            password: Basic認証のパスワード (デフォルト: 環境変数 API_PASSWORD)
        """
        self.api_base_url = api_base_url or os.getenv(
            "API_BASE_URL", "http://localhost:8000"
        )
        self.username = username or os.getenv("API_USERNAME")
        self.password = password or os.getenv("API_PASSWORD")

        # API設定
        self.configuration = Configuration(host=self.api_base_url)

        # Basic認証を設定
        if self.username and self.password:
            self.configuration.username = self.username
            self.configuration.password = self.password

        # APIクライアント初期化
        self.api_client = ApiClient(self.configuration)
        self.api = DefaultApi(self.api_client)

    def upload_bulk(
        self, postal_data_list: list[PostalCodeData], batch_size: int = 1000
    ) -> dict:
        """
        郵便番号データを一括でアップロード

        Args:
            postal_data_list: 郵便番号データのリスト
            batch_size: バッチサイズ (一度にアップロードする件数)

        Returns:
            アップロード結果の辞書
                - total_count: 総件数
                - uploaded_count: アップロード成功件数
                - failed_count: 失敗件数
                - batches: バッチ数
        """
        total_count = len(postal_data_list)
        uploaded_count = 0
        failed_count = 0
        batch_count = 0

        print(f"一括アップロード開始: 総件数={total_count}, バッチサイズ={batch_size}")

        # バッチ単位でアップロード
        for i in range(0, total_count, batch_size):
            batch = postal_data_list[i : i + batch_size]
            batch_count += 1

            try:
                result = self._upload_batch(batch, batch_count)
                uploaded_count += result["count"]
                print(
                    f"バッチ {batch_count} アップロード成功: "
                    f"{result['count']}件 ({i + 1}-{i + len(batch)}/{total_count})"
                )
            except Exception as e:
                failed_count += len(batch)
                print(f"バッチ {batch_count} アップロード失敗: {e}")

        print(
            f"一括アップロード完了: "
            f"成功={uploaded_count}件, 失敗={failed_count}件, バッチ数={batch_count}"
        )

        return {
            "total_count": total_count,
            "uploaded_count": uploaded_count,
            "failed_count": failed_count,
            "batches": batch_count,
        }

    def _upload_batch(self, batch: list[PostalCodeData], batch_number: int) -> dict:
        """
        1バッチ分のデータをアップロード

        Args:
            batch: 郵便番号データのバッチ
            batch_number: バッチ番号

        Returns:
            アップロード結果
        """
        # PostalCodeDataをPostalCodeモデルに変換
        records = []
        for data in batch:
            postal_code = PostalCode(
                postal_code=data.postal_code,
                prefecture=data.prefecture,
                city=data.city,
                town=data.town or "",  # townが空の場合は空文字列
                prefecture_kana=data.prefecture_kana,
                city_kana=data.city_kana,
                town_kana=data.town_kana or "",  # town_kanaが空の場合は空文字列
            )
            records.append(postal_code)

        # BulkPostalCodeリクエストを作成
        bulk_request = BulkPostalCode(records=records)

        # APIリクエスト送信
        response = self.api.postal_codes_bulk_create(bulk_request)

        return {"message": response.message, "count": response.count}

    def close(self):
        """APIクライアントをクローズ"""
        if self.api_client:
            self.api_client.close()

    def __enter__(self):
        """コンテキストマネージャー: 開始"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """コンテキストマネージャー: 終了"""
        self.close()
