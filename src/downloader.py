"""日本郵便の郵便番号CSVダウンロード機能"""

import os
import zipfile
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()


class PostalCodeDownloader:
    """日本郵便の郵便番号CSVをダウンロードするクラス"""

    def __init__(
        self, download_dir: str = "csv_data", postal_code_url: Optional[str] = None
    ):
        """
        Args:
            download_dir: ダウンロード先ディレクトリ
            postal_code_url: 郵便番号データURL (デフォルト: 環境変数 POSTAL_CODE_URL)
        """
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.postal_code_url = postal_code_url or os.getenv(
            "POSTAL_CODE_URL",
            "https://www.post.japanpost.jp/zipcode/dl/kogaki/zip/ken_all.zip",
        )

    def download(self, url: Optional[str] = None) -> Path:
        """
        郵便番号ZIPファイルをダウンロード

        Args:
            url: ダウンロードURL (指定しない場合はデフォルトURL)

        Returns:
            ダウンロードしたZIPファイルのパス

        Raises:
            requests.RequestException: ダウンロード失敗時
        """
        url = url or self.postal_code_url
        zip_path = self.download_dir / "ken_all.zip"

        print(f"郵便番号データをダウンロード中: {url}")

        response = requests.get(url, timeout=60)
        response.raise_for_status()

        with open(zip_path, "wb") as f:
            f.write(response.content)

        print(f"ダウンロード完了: {zip_path}")
        return zip_path

    def extract(self, zip_path: Path) -> Path:
        """
        ZIPファイルを展開

        Args:
            zip_path: ZIPファイルのパス

        Returns:
            展開されたCSVファイルのパス

        Raises:
            zipfile.BadZipFile: ZIPファイルが不正な場合
        """
        print(f"ZIPファイルを展開中: {zip_path}")

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            # ZIPファイル内のファイル一覧を取得
            file_list = zip_ref.namelist()
            if not file_list:
                raise ValueError("ZIPファイル内にファイルが存在しません")

            # 最初のCSVファイルを展開
            csv_filename = file_list[0]
            zip_ref.extract(csv_filename, self.download_dir)

            csv_path = self.download_dir / csv_filename
            print(f"展開完了: {csv_path}")
            return csv_path

    def download_and_extract(self) -> Path:
        """
        郵便番号CSVをダウンロードして展開

        Returns:
            展開されたCSVファイルのパス
        """
        zip_path = self.download()
        csv_path = self.extract(zip_path)

        # ZIPファイルを削除
        if zip_path.exists():
            os.remove(zip_path)
            print(f"ZIPファイルを削除: {zip_path}")

        return csv_path
