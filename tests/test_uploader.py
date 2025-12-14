"""PostalCodeUploaderのテスト"""

from unittest.mock import MagicMock, patch

import pytest

from src.parser import PostalCodeData
from src.uploader import PostalCodeUploader


class TestPostalCodeUploader:
    """PostalCodeUploaderのテストクラス"""

    @pytest.fixture
    def sample_data(self):
        """テスト用郵便番号データ"""
        return [
            PostalCodeData(
                postal_code="1000001",
                prefecture="東京都",
                city="千代田区",
                town="千代田",
                prefecture_kana="トウキョウト",
                city_kana="チヨダク",
                town_kana="チヨダ",
            ),
            PostalCodeData(
                postal_code="1000002",
                prefecture="東京都",
                city="千代田区",
                town="皇居外苑",
                prefecture_kana="トウキョウト",
                city_kana="チヨダク",
                town_kana="コウキョガイエン",
            ),
        ]

    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_init(self, mock_api_client, mock_default_api):
        """初期化テスト"""
        uploader = PostalCodeUploader(
            api_base_url="http://test.example.com",
            username="testuser",
            password="testpass",
        )

        assert uploader.api_base_url == "http://test.example.com"
        assert uploader.username == "testuser"
        assert uploader.password == "testpass"

    @patch.dict("os.environ", {"API_BASE_URL": "http://env.example.com"})
    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_init_from_env(self, mock_api_client, mock_default_api):
        """環境変数からの初期化テスト"""
        uploader = PostalCodeUploader()
        assert uploader.api_base_url == "http://env.example.com"

    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_upload_bulk(self, mock_api_client, mock_default_api, sample_data):
        """一括アップロードのテスト"""
        # モックAPIレスポンス
        mock_api = MagicMock()
        mock_response = MagicMock()
        mock_response.message = "成功"
        mock_response.count = 2
        mock_api.postal_codes_bulk_create.return_value = mock_response
        mock_default_api.return_value = mock_api

        uploader = PostalCodeUploader()
        result = uploader.upload_bulk(sample_data, batch_size=10)

        assert result["total_count"] == 2
        assert result["uploaded_count"] == 2
        assert result["failed_count"] == 0
        assert result["batches"] == 1

        # APIが1回呼ばれたことを確認
        assert mock_api.postal_codes_bulk_create.call_count == 1

    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_upload_bulk_multiple_batches(
        self, mock_api_client, mock_default_api, sample_data
    ):
        """複数バッチでのアップロードテスト"""
        # 4件のデータを作成
        data = sample_data * 2

        mock_api = MagicMock()
        mock_response = MagicMock()
        mock_response.message = "成功"
        mock_response.count = 2
        mock_api.postal_codes_bulk_create.return_value = mock_response
        mock_default_api.return_value = mock_api

        uploader = PostalCodeUploader()
        result = uploader.upload_bulk(data, batch_size=2)

        assert result["total_count"] == 4
        assert result["uploaded_count"] == 4
        assert result["failed_count"] == 0
        assert result["batches"] == 2

        # APIが2回呼ばれたことを確認
        assert mock_api.postal_codes_bulk_create.call_count == 2

    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_upload_bulk_with_error(
        self, mock_api_client, mock_default_api, sample_data
    ):
        """アップロード失敗のテスト"""
        mock_api = MagicMock()
        mock_api.postal_codes_bulk_create.side_effect = Exception("API Error")
        mock_default_api.return_value = mock_api

        uploader = PostalCodeUploader()
        result = uploader.upload_bulk(sample_data, batch_size=10)

        assert result["total_count"] == 2
        assert result["uploaded_count"] == 0
        assert result["failed_count"] == 2
        assert result["batches"] == 1

    @patch("src.uploader.DefaultApi")
    @patch("src.uploader.ApiClient")
    def test_context_manager(self, mock_api_client_class, mock_default_api):
        """コンテキストマネージャーのテスト"""
        mock_client_instance = MagicMock()
        mock_api_client_class.return_value = mock_client_instance

        with PostalCodeUploader() as uploader:
            assert isinstance(uploader, PostalCodeUploader)

        # closeが呼ばれたことを確認
        mock_client_instance.close.assert_called_once()
