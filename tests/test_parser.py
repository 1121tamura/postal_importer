"""PostalCodeParserのテスト"""

from pathlib import Path

import pytest

from src.parser import PostalCodeData, PostalCodeParser


class TestPostalCodeData:
    """PostalCodeDataのテストクラス"""

    def test_to_dict(self):
        """to_dict()のテスト"""
        data = PostalCodeData(
            postal_code="1000001",
            prefecture="東京都",
            city="千代田区",
            town="千代田",
            prefecture_kana="トウキョウト",
            city_kana="チヨダク",
            town_kana="チヨダ",
        )

        expected = {
            "postal_code": "1000001",
            "prefecture": "東京都",
            "city": "千代田区",
            "town": "千代田",
            "prefecture_kana": "トウキョウト",
            "city_kana": "チヨダク",
            "town_kana": "チヨダ",
        }

        assert data.to_dict() == expected


class TestPostalCodeParser:
    """PostalCodeParserのテストクラス"""

    @pytest.fixture
    def sample_csv(self, tmp_path):
        """テスト用CSVファイルを作成"""
        csv_content = (
            "01101,060  ,0600000,ホッカイドウ,サッポロシチュウオウク,"
            "イカニケイサイガナイバアイ,北海道,札幌市中央区,以下に掲載がない場合,"
            "0,0,0,0,0,0\n"
            "01101,064  ,0640941,ホッカイドウ,サッポロシチュウオウク,"
            "アサヒガオカ,北海道,札幌市中央区,旭ケ丘,0,0,1,0,0,0\n"
            "13101,100  ,1000001,トウキョウト,チヨダク,チヨダ,"
            "東京都,千代田区,千代田,0,0,0,0,0,0\n"
        )

        csv_path = tmp_path / "test.csv"
        with open(csv_path, "w", encoding="shift_jis") as f:
            f.write(csv_content)

        return csv_path

    def test_parse(self, sample_csv):
        """parse()のテスト"""
        parser = PostalCodeParser(sample_csv)
        results = list(parser.parse())

        assert len(results) == 3

        # 1件目のデータ確認
        assert results[0].postal_code == "0600000"
        assert results[0].prefecture == "北海道"
        assert results[0].city == "札幌市中央区"
        assert results[0].town == "以下に掲載がない場合"
        assert results[0].prefecture_kana == "ホッカイドウ"
        assert results[0].city_kana == "サッポロシチュウオウク"
        assert results[0].town_kana == "イカニケイサイガナイバアイ"

        # 3件目のデータ確認
        assert results[2].postal_code == "1000001"
        assert results[2].prefecture == "東京都"
        assert results[2].city == "千代田区"
        assert results[2].town == "千代田"

    def test_parse_with_limit(self, sample_csv):
        """parse(limit)のテスト"""
        parser = PostalCodeParser(sample_csv)
        results = list(parser.parse(limit=2))

        assert len(results) == 2

    def test_parse_to_list(self, sample_csv):
        """parse_to_list()のテスト"""
        parser = PostalCodeParser(sample_csv)
        results = parser.parse_to_list()

        assert isinstance(results, list)
        assert len(results) == 3
        assert all(isinstance(r, PostalCodeData) for r in results)

    def test_parse_to_dict_list(self, sample_csv):
        """parse_to_dict_list()のテスト"""
        parser = PostalCodeParser(sample_csv)
        results = parser.parse_to_dict_list()

        assert isinstance(results, list)
        assert len(results) == 3
        assert all(isinstance(r, dict) for r in results)

        # 辞書の構造を確認
        assert "postal_code" in results[0]
        assert "prefecture" in results[0]
        assert "city" in results[0]

    def test_parse_incomplete_row(self, tmp_path):
        """不完全な行をスキップすることを確認"""
        csv_content = (
            "01101,060  ,0600000,ホッカイドウ,サッポロシチュウオウク,"
            "イカニケイサイガナイバアイ,北海道,札幌市中央区,以下に掲載がない場合,"
            "0,0,0,0,0,0\n"
            "incomplete,row\n"  # 不完全な行
            "13101,100  ,1000001,トウキョウト,チヨダク,チヨダ,"
            "東京都,千代田区,千代田,0,0,0,0,0,0\n"
        )

        csv_path = tmp_path / "incomplete.csv"
        with open(csv_path, "w", encoding="shift_jis") as f:
            f.write(csv_content)

        parser = PostalCodeParser(csv_path)
        results = list(parser.parse())

        # 不完全な行はスキップされ、2件のみ取得される
        assert len(results) == 2
