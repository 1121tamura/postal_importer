"""PostalCodeDownloaderのテスト"""

import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.downloader import PostalCodeDownloader


class TestPostalCodeDownloader:
    """PostalCodeDownloaderのテストクラス"""

    def test_init(self, tmp_path):
        """初期化テスト"""
        downloader = PostalCodeDownloader(download_dir=str(tmp_path))
        assert downloader.download_dir == tmp_path
        assert tmp_path.exists()

    def test_init_creates_directory(self, tmp_path):
        """ディレクトリが存在しない場合、自動作成されることを確認"""
        new_dir = tmp_path / "new_download_dir"
        downloader = PostalCodeDownloader(download_dir=str(new_dir))
        assert new_dir.exists()

    @patch("src.downloader.requests.get")
    def test_download_success(self, mock_get, tmp_path):
        """ダウンロード成功のテスト"""
        # モックレスポンス
        mock_response = MagicMock()
        mock_response.content = b"test zip content"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        downloader = PostalCodeDownloader(download_dir=str(tmp_path))
        zip_path = downloader.download()

        assert zip_path.exists()
        assert zip_path == tmp_path / "ken_all.zip"
        with open(zip_path, "rb") as f:
            assert f.read() == b"test zip content"

    @patch("src.downloader.requests.get")
    def test_download_custom_url(self, mock_get, tmp_path):
        """カスタムURLでのダウンロードテスト"""
        mock_response = MagicMock()
        mock_response.content = b"test content"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        downloader = PostalCodeDownloader(download_dir=str(tmp_path))
        custom_url = "https://example.com/custom.zip"
        downloader.download(url=custom_url)

        mock_get.assert_called_once_with(custom_url, timeout=60)

    @patch("src.downloader.zipfile.ZipFile")
    def test_extract_success(self, mock_zipfile, tmp_path):
        """ZIP展開成功のテスト"""
        # テスト用ZIPファイルを作成
        zip_path = tmp_path / "test.zip"
        zip_path.write_bytes(b"dummy zip")

        # モックZipFile
        mock_zip = MagicMock()
        mock_zip.namelist.return_value = ["KEN_ALL.CSV"]
        mock_zipfile.return_value.__enter__.return_value = mock_zip

        downloader = PostalCodeDownloader(download_dir=str(tmp_path))
        csv_path = downloader.extract(zip_path)

        assert csv_path == tmp_path / "KEN_ALL.CSV"
        mock_zip.extract.assert_called_once_with("KEN_ALL.CSV", tmp_path)

    @patch("src.downloader.zipfile.ZipFile")
    def test_extract_empty_zip(self, mock_zipfile, tmp_path):
        """空のZIPファイルのテスト"""
        zip_path = tmp_path / "empty.zip"
        zip_path.write_bytes(b"dummy")

        mock_zip = MagicMock()
        mock_zip.namelist.return_value = []
        mock_zipfile.return_value.__enter__.return_value = mock_zip

        downloader = PostalCodeDownloader(download_dir=str(tmp_path))

        with pytest.raises(ValueError, match="ZIPファイル内にファイルが存在しません"):
            downloader.extract(zip_path)
