"""
環境変数から設定を読み込むモジュール

環境変数の設定方法:
1. シェルで直接設定:
   export API_BASE_URL=http://localhost:8000
   export API_USERNAME=admin
   export API_PASSWORD=password

2. または、起動時に指定:
   API_BASE_URL=http://localhost:8000 python -m src.main
"""

import os


class Config:
    """アプリケーション設定"""

    # API設定
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    API_USERNAME: str = os.getenv("API_USERNAME", "")
    API_PASSWORD: str = os.getenv("API_PASSWORD", "")

    # 郵便番号データURL
    POSTAL_CODE_URL: str = os.getenv(
        "POSTAL_CODE_URL",
        "https://www.post.japanpost.jp/zipcode/dl/kogaki/zip/ken_all.zip",
    )

    # CSVダウンロード先ディレクトリ
    CSV_DATA_DIR: str = os.getenv("CSV_DATA_DIR", "csv_data")

    @classmethod
    def validate(cls) -> None:
        """必須設定が設定されているか検証"""
        if not cls.API_BASE_URL:
            raise ValueError("API_BASE_URL が設定されていません")


# 設定インスタンス
config = Config()
